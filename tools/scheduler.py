#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""scheduler.py - Cron-based scheduler for automated knowledge updates.

This module provides a robust scheduling system for running the knowledge updater
on a weekly basis with proper error handling, logging, and state management.

Features:
    - Cron-compatible execution (designed for 0 2 * * 0 schedule)
    - State tracking with .last_run file
    - Configurable retry logic with exponential backoff
    - Comprehensive logging to structured log files
    - Health check endpoint for monitoring
    - Graceful shutdown on SIGTERM/SIGINT
    - Dry-run mode for testing

Cron Setup:
    # Weekly run at 2 AM Sunday
    0 2 * * 0 cd /path/to/plant-care-schedule && python tools/scheduler.py >> /var/log/plant-care-schedule.log 2>&1

Usage:
    python tools/scheduler.py [--now] [--dry-run] [--force]

Author: Plant Care Schedule Skill
Version: 1.0.0
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import signal
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Optional

import requests

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
STATE_FILE = PROJECT_ROOT / "tools" / ".scheduler_state.json"
LOG_FILE = PROJECT_ROOT / "logs" / "scheduler.log"
LOG_DIR = LOG_FILE.parent

# State management
MINIMUM_INTERVAL_HOURS = 168  # 1 week in hours
MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 2  # Exponential backoff base

# Configure logging
LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("scheduler")

# Graceful shutdown flag
shutdown_requested = False


class RunStatus(Enum):
    """Status of a scheduler run."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    RETRYING = "retrying"


@dataclass
class SchedulerState:
    """Persistent state for the scheduler."""

    last_run: Optional[str] = None
    last_success: Optional[str] = None
    last_failure: Optional[str] = None
    consecutive_failures: int = 0
    current_retry: int = 0
    status: str = RunStatus.PENDING.value
    metadata: dict = field(default_factory=dict)

    def to_json(self) -> str:
        return json.dumps({
            "last_run": self.last_run,
            "last_success": self.last_success,
            "last_failure": self.last_failure,
            "consecutive_failures": self.consecutive_failures,
            "current_retry": self.current_retry,
            "status": self.status,
            "metadata": self.metadata,
        }, indent=2)

    @classmethod
    def from_json(cls, data: str) -> SchedulerState:
        parsed = json.loads(data)
        return cls(
            last_run=parsed.get("last_run"),
            last_success=parsed.get("last_success"),
            last_failure=parsed.get("last_failure"),
            consecutive_failures=parsed.get("consecutive_failures", 0),
            current_retry=parsed.get("current_retry", 0),
            status=parsed.get("status", RunStatus.PENDING.value),
            metadata=parsed.get("metadata", {}),
        )


def signal_handler(signum: int, frame) -> None:
    """Handle shutdown signals gracefully."""
    global shutdown_requested
    logger.info(f"Received signal {signum}, initiating graceful shutdown...")
    shutdown_requested = True


def load_state() -> SchedulerState:
    """Load scheduler state from disk."""
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return SchedulerState.from_json(f.read())
        except Exception as e:
            logger.warning(f"Failed to load state, using defaults: {e}")
    return SchedulerState()


def save_state(state: SchedulerState) -> None:
    """Persist scheduler state to disk."""
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            f.write(state.to_json())
    except Exception as e:
        logger.error(f"Failed to save state: {e}")


def should_run(state: SchedulerState, force: bool = False) -> bool:
    """Determine if the updater should run based on last execution time."""
    if force:
        logger.info("Force flag set, running regardless of schedule")
        return True

    if not state.last_run:
        logger.info("No previous run recorded, running now")
        return True

    try:
        last_run = datetime.fromisoformat(state.last_run)
        elapsed = datetime.now() - last_run
        hours_since_last_run = elapsed.total_seconds() / 3600

        if hours_since_last_run >= MINIMUM_INTERVAL_HOURS:
            logger.info(f"Interval elapsed ({hours_since_last_run:.1f}h), running now")
            return True
        else:
            remaining = MINIMUM_INTERVAL_HOURS - hours_since_last_run
            logger.info(f"Interval not met ({remaining:.1f}h remaining), skipping")
            return False
    except Exception as e:
        logger.warning(f"Failed to parse last run time, running anyway: {e}")
        return True


def run_updater(dry_run: bool = False) -> bool:
    """Execute the knowledge updater with proper error handling."""
    try:
        # Import and run the updater
        import subprocess

        cmd = [sys.executable, str(PROJECT_ROOT / "tools" / "knowledge_updater.py")]
        if dry_run:
            cmd.append("--dry-run")

        logger.info(f"Running updater: {' '.join(cmd)}")

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 minute timeout
            cwd=str(PROJECT_ROOT),
        )

        if result.stdout:
            logger.info(f"Updater stdout: {result.stdout[-1000:]}")  # Last 1KB

        if result.stderr:
            logger.warning(f"Updater stderr: {result.stderr[-1000:]}")

        if result.returncode == 0:
            logger.info("Updater completed successfully")
            return True
        else:
            logger.error(f"Updater failed with return code {result.returncode}")
            return False

    except subprocess.TimeoutExpired:
        logger.error("Updater timed out after 5 minutes")
        return False
    except Exception as e:
        logger.error(f"Failed to run updater: {e}")
        return False


def run_with_retry(state: SchedulerState, dry_run: bool = False) -> bool:
    """Run the updater with exponential backoff retry logic."""
    state.status = RunStatus.RUNNING.value
    save_state(state)

    for attempt in range(MAX_RETRIES):
        if shutdown_requested:
            logger.info("Shutdown requested, aborting retry loop")
            return False

        state.current_retry = attempt
        save_state(state)

        if attempt > 0:
            backoff = RETRY_BACKOFF_BASE ** attempt
            logger.info(f"Retry attempt {attempt + 1}/{MAX_RETRIES} after {backoff}s backoff")
            time.sleep(backoff)

        success = run_updater(dry_run=dry_run)

        if success:
            state.last_success = datetime.now().isoformat()
            state.consecutive_failures = 0
            state.current_retry = 0
            state.status = RunStatus.SUCCESS.value
            state.metadata["attempt"] = attempt + 1
            save_state(state)
            return True
        else:
            logger.warning(f"Attempt {attempt + 1} failed")

    state.last_failure = datetime.now().isoformat()
    state.consecutive_failures += 1
    state.status = RunStatus.FAILED.value
    save_state(state)
    return False


def send_healthcheck(state: SchedulerState, success: bool) -> None:
    """Send health check notification (placeholder for monitoring integration)."""
    health_data = {
        "timestamp": datetime.now().isoformat(),
        "status": "success" if success else "failure",
        "consecutive_failures": state.consecutive_failures,
        "last_run": state.last_run,
        "last_success": state.last_success,
    }

    logger.info(f"Health check: {json.dumps(health_data)}")

    health_file = PROJECT_ROOT / "logs" / "last_healthcheck.json"
    try:
        health_file.parent.mkdir(exist_ok=True)
        with open(health_file, "w") as f:
            json.dump(health_data, f, indent=2)
    except Exception as e:
        logger.warning(f"Failed to write health check file: {e}")


def main(now: bool = False, dry_run: bool = False, force: bool = False) -> int:
    """Main scheduler entry point."""
    logger.info("=" * 60)
    logger.info("Plant Care Schedule Knowledge Updater Scheduler")
    logger.info(f"Started at: {datetime.now().isoformat()}")
    logger.info(f"Mode: dry_run={dry_run}, force={force}, now={now}")

    state = load_state()

    if not now and not should_run(state, force=force):
        state.status = RunStatus.SKIPPED.value
        save_state(state)
        logger.info("Run skipped (interval not met)")
        return 0

    state.last_run = datetime.now().isoformat()
    state.status = RunStatus.RUNNING.value
    save_state(state)

    success = run_with_retry(state, dry_run=dry_run)
    send_healthcheck(state, success)

    if success:
        logger.info("Scheduler run completed successfully")
        return 0
    else:
        logger.error(f"Scheduler run failed after {state.consecutive_failures} consecutive failures")
        return 1


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Schedule and run the Plant Care Schedule knowledge updater",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--now",
        action="store_true",
        help="Run immediately regardless of schedule (for testing)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate the update without writing to the knowledge base",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force run even if interval not met",
    )
    parser.add_argument(
        "--healthcheck",
        action="store_true",
        help="Show last health check status and exit",
    )
    return parser.parse_args()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)

    args = parse_args()

    if args.healthcheck:
        state = load_state()
        health_file = PROJECT_ROOT / "logs" / "last_healthcheck.json"
        if health_file.exists():
            with open(health_file, "r") as f:
                print(f.read())
        else:
            print(json.dumps({
                "status": "no_healthcheck_data",
                "scheduler_state": state.to_json(),
            }, indent=2))
        sys.exit(0)

    sys.exit(main(now=args.now, dry_run=args.dry_run, force=args.force))
