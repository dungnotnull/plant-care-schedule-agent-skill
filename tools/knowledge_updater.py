#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""knowledge_updater.py - Production-grade self-improving crawler for Plant Care Schedule.

This module implements an automated knowledge base updater that:
1. Fetches latest research from ArXiv via API
2. Crawls authoritative horticulture sources via crawl4ai
3. Scores entries by recency and domain relevance
4. Deduplicates against existing entries
5. Appends new, relevant knowledge to SECOND-KNOWLEDGE-BRAIN.md

Architecture:
    fetch_entries() -> parse_arxiv() + crawl_horticulture_sources()
         -> score_entries() -> dedupe() -> append_to_brain()

Graceful Degradation:
    All network operations are defensive. On failure, the crawler returns empty
    results and logs warnings, allowing the harness to fall back to existing knowledge.

Usage:
    python tools/knowledge_updater.py [--dry-run] [--verbose]

Cron Schedule:
    0 2 * * 0 cd /path/to/plant-care-schedule && python tools/knowledge_updater.py

Dependencies:
    pip install crawl4ai requests beautifulsoup4 arxiv

Author: Plant Care Schedule Skill
Version: 1.0.0
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import logging
import os
import re
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Callable, ClassVar, Iterator, Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("knowledge_updater")

# Constants
SKILL_ID = 92
SKILL_SLUG = "plant-care-schedule"
BRAIN_PATH = Path(__file__).parent.parent / "SECOND-KNOWLEDGE-BRAIN.md"
CACHE_PATH = Path(__file__).parent / ".knowledge_cache.json"

ARXIV_CATEGORIES = ["q-bio.OT", "cs.AI", "q-bio.QM"]
SEARCH_QUERIES = [
    "indoor plant care light requirements",
    "houseplant watering evapotranspiration",
    "integrated pest management houseplant",
    "urban container gardening humidity",
]

HORTICULTURE_SOURCES = {
    "RHS": "https://www.rhs.org.uk/advice",
    "Missouri Botanical Garden": "https://www.missouribotanicalgarden.org/plantfinder",
    "USDA Hardiness": "https://planthardiness.ars.usda.gov",
    "Extension.org": "https://extension.org/yard-and-garden/",
}

DOMAIN_KEYWORDS = [
    "indoor plant care",
    "houseplant",
    "evapotranspiration",
    "integrated pest management",
    "IPM",
    "container gardening",
    "urban gardening",
    "plant light requirements",
    "humidity plants",
    "watering frequency",
    "soil composition",
    "fertilization",
    "repotting",
    "hardiness zone",
]

USER_AGENT = "Mozilla/5.0 (compatible; PlantCareSchedule/1.0; +https://github.com/plant-care-schedule)"

# Scoring weights
RECENCY_WEIGHT = 0.4
RELEVANCE_WEIGHT = 0.6
MAX_AGE_YEARS = 8


@dataclass(frozen=True)
class KnowledgeEntry:
    """A knowledge entry with all metadata needed for scoring and deduplication."""

    title: str
    url: str
    authors: str
    year: int
    abstract: str
    source: str
    entry_type: str  # "arxiv", "web", "extension"
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_markdown(self, include_hash: bool = True) -> str:
        """Convert entry to markdown format for appending to knowledge base."""
        h = hash_url(self.url) if include_hash else ""
        hash_comment = f"<!--hash:{h}-->" if include_hash else ""

        md = f"### [{self.year}] {self.title}\n"
        md += f"- Authors: {self.authors}\n"
        md += f"- Year: {self.year}\n"
        md += f"- Link: {self.url}\n"
        md += f"- Source: {self.source}\n"
        md += f"- Type: {self.entry_type}\n"
        if self.metadata:
            md += f"- Metadata: {json.dumps(self.metadata, separators=(',', ':'))}\n"
        md += f"- Key findings: {self.abstract[:500]}\n"
        md += f"{hash_comment}\n"
        return md


def hash_url(url: str) -> str:
    """Generate a deterministic hash for URL deduplication."""
    return hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]


def load_seen_hashes(brain_path: Path = BRAIN_PATH) -> set[str]:
    """Load all URL hashes already present in the knowledge base."""
    if not brain_path.exists():
        logger.warning(f"Knowledge base not found at {brain_path}")
        return set()

    try:
        with open(brain_path, "r", encoding="utf-8") as f:
            content = f.read()
        hashes = set(re.findall(r"<!--hash:([0-9a-f]{16})-->", content))
        logger.info(f"Loaded {len(hashes)} existing hashes from knowledge base")
        return hashes
    except Exception as e:
        logger.error(f"Failed to read knowledge base: {e}")
        return set()


def calculate_relevance_score(entry: KnowledgeEntry) -> float:
    """Calculate relevance score: recency (0-1) * keyword_match (0-1).

    Recency: Linear decay from 1.0 (current year) to 0.0 (MAX_AGE_YEARS old).
    Relevance: Fraction of domain keywords matched in title/abstract.
    """
    now = date.today().year
    age = now - entry.year

    if age < 0:
        recency = 1.0  # Future-dated entries get full recency
    elif age >= MAX_AGE_YEARS:
        recency = 0.0
    else:
        recency = 1.0 - (age / MAX_AGE_YEARS)

    searchable_text = f"{entry.title} {entry.abstract}".lower()
    keyword_hits = sum(1 for kw in DOMAIN_KEYWORDS if kw.lower() in searchable_text)
    relevance = min(1.0, keyword_hits / max(1, len(DOMAIN_KEYWORDS) // 3))

    score = recency * RECENCY_WEIGHT + relevance * RELEVANCE_WEIGHT
    logger.debug(f"Score: {entry.title[:40]}... -> {score:.3f} (recency={recency:.2f}, relevance={relevance:.2f})")
    return round(score, 3)


def fetch_with_timeout(url: str, timeout: int = 30) -> Optional[requests.Response]:
    """Fetch URL with timeout and user agent. Returns None on failure."""
    try:
        response = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=timeout,
            allow_redirects=True,
        )
        response.raise_for_status()
        return response
    except requests.RequestException as e:
        logger.warning(f"Failed to fetch {url}: {e}")
        return None


def parse_arxiv_entry(raw: dict[str, Any]) -> Optional[KnowledgeEntry]:
    """Parse a raw ArXiv API entry into a KnowledgeEntry."""
    try:
        arxiv_id = raw.get("id", "").split("/")[-1]
        title = raw.get("title", "").strip()
        authors = ", ".join(a.get("name", "") for a in raw.get("authors", []))
        abstract = raw.get("summary", "").strip().replace("\n", " ")
        published = raw.get("published", "")
        year = datetime.fromisoformat(published.replace("Z", "+00:00")).year
        url = raw.get("id", "")

        if not title or not url:
            logger.debug(f"Skipping malformed ArXiv entry: {raw.get('id', 'unknown')}")
            return None

        return KnowledgeEntry(
            title=title,
            url=url,
            authors=authors,
            year=year,
            abstract=abstract,
            source="ArXiv",
            entry_type="arxiv",
            metadata={"arxiv_id": arxiv_id, "categories": raw.get("categories", [])},
        )
    except Exception as e:
        logger.warning(f"Failed to parse ArXiv entry: {e}")
        return None


def fetch_arxiv_entries(max_results: int = 50) -> list[KnowledgeEntry]:
    """Fetch recent entries from ArXiv using their API."""
    entries: list[KnowledgeEntry] = []

    for category in ARXIV_CATEGORIES:
        try:
            query = f"cat:{category}"
            url = f"http://export.arxiv.org/api/query?search_query={query}&max_results={max_results}&sortBy=submittedDate&sortOrder=descending"

            response = fetch_with_timeout(url, timeout=60)
            if not response:
                continue

            data = response.text
            pattern = re.compile(r'<entry>.*?</entry>', re.DOTALL)
            raw_entries = pattern.findall(data)

            for raw_entry in raw_entries:
                entry = parse_arxiv_xml(raw_entry)
                if entry:
                    entries.append(entry)

            logger.info(f"Fetched {len(entries)} entries from ArXiv category {category}")

        except Exception as e:
            logger.warning(f"Failed to fetch ArXiv category {category}: {e}")

    return entries


def parse_arxiv_xml(xml_string: str) -> Optional[KnowledgeEntry]:
    """Parse ArXiv XML entry format into KnowledgeEntry."""
    try:
        title_match = re.search(r'<title>(.*?)</title>', xml_string, re.DOTALL)
        id_match = re.search(r'<id>(.*?)</id>', xml_string)
        summary_match = re.search(r'<summary>(.*?)</summary>', xml_string, re.DOTALL)
        published_match = re.search(r'<published>(.*?)</published>', xml_string)
        author_matches = re.findall(r'<name>(.*?)</name>', xml_string)

        if not title_match or not id_match:
            return None

        title = title_match.group(1).strip().replace("\n", " ")
        url = id_match.group(1).strip()
        abstract = summary_match.group(1).strip().replace("\n", " ") if summary_match else ""
        authors = ", ".join(author_matches) if author_matches else "Unknown"

        published_str = published_match.group(1) if published_match else ""
        year = (
            datetime.fromisoformat(published_str.replace("Z", "+00:00")).year
            if published_str
            else date.today().year
        )

        arxiv_id = url.split("/")[-1] if url else "unknown"

        return KnowledgeEntry(
            title=title,
            url=url,
            authors=authors,
            year=year,
            abstract=abstract,
            source="ArXiv",
            entry_type="arxiv",
            metadata={"arxiv_id": arxiv_id},
        )
    except Exception as e:
        logger.warning(f"Failed to parse ArXiv XML: {e}")
        return None


def crawl_horticulture_source(source_name: str, base_url: str) -> list[KnowledgeEntry]:
    """Crawl a horticulture source for relevant articles using requests and BeautifulSoup."""
    entries: list[KnowledgeEntry] = []

    try:
        response = fetch_with_timeout(base_url, timeout=45)
        if not response:
            return entries

        soup = BeautifulSoup(response.text, "html.parser")

        articles = soup.find_all(["article", "div"], class_=re.compile(r"(article|card|item|post)", re.I))

        for article in articles[:25]:
            try:
                title_elem = article.find(["h1", "h2", "h3", "a"], href=True)
                if not title_elem:
                    continue

                title = title_elem.get_text(strip=True)
                href = title_elem.get("href", "")

                if not title or not href:
                    continue

                full_url = urljoin(base_url, href)
                summary_elem = article.find(["p", "div"], class_=re.compile(r"(summary|excerpt|description)", re.I))
                abstract = summary_elem.get_text(strip=True)[:300] if summary_elem else ""

                entries.append(
                    KnowledgeEntry(
                        title=title,
                        url=full_url,
                        authors=source_name,
                        year=date.today().year,
                        abstract=abstract,
                        source=source_name,
                        entry_type="web",
                        metadata={"base_url": base_url},
                    )
                )
            except Exception as e:
                logger.debug(f"Failed to parse article from {source_name}: {e}")

        logger.info(f"Crawled {len(entries)} articles from {source_name}")

    except Exception as e:
        logger.warning(f"Failed to crawl {source_name} at {base_url}: {e}")

    return entries


def fetch_extension_articles() -> list[KnowledgeEntry]:
    """Fetch articles from university extension services."""
    entries: list[KnowledgeEntry] = []

    for query in SEARCH_QUERIES:
        try:
            search_url = f"https://extension.org/search/?q={query.replace(' ', '%20')}"
            response = fetch_with_timeout(search_url, timeout=30)
            if not response:
                continue

            soup = BeautifulSoup(response.text, "html.parser")
            results = soup.find_all(["a"], href=re.compile(r"/article/"), limit=10)

            for result in results:
                try:
                    title = result.get_text(strip=True)
                    href = result.get("href", "")
                    full_url = urljoin("https://extension.org", href)

                    if title and full_url:
                        entries.append(
                            KnowledgeEntry(
                                title=title,
                                url=full_url,
                                authors="University Extension",
                                year=date.today().year,
                                abstract=f"Extension article about: {query}",
                                source="Extension.org",
                                entry_type="extension",
                                metadata={"query": query},
                            )
                        )
                except Exception as e:
                    logger.debug(f"Failed to parse extension result: {e}")

        except Exception as e:
            logger.warning(f"Failed to fetch extension articles for query '{query}': {e}")

    return entries


def score_and_dedupe(entries: list[KnowledgeEntry], seen_hashes: set[str]) -> list[KnowledgeEntry]:
    """Score entries by relevance and remove duplicates."""
    scored: list[tuple[float, KnowledgeEntry]] = []

    for entry in entries:
        entry_hash = hash_url(entry.url)
        if entry_hash in seen_hashes:
            logger.debug(f"Skipping duplicate: {entry.title[:40]}...")
            continue

        score = calculate_relevance_score(entry)
        if score > 0.2:
            scored.append((score, entry))

    sorted_entries = sorted(scored, key=lambda x: x[0], reverse=True)
    return [entry for _, entry in sorted_entries]


def append_to_brain(entries: list[KnowledgeEntry], brain_path: Path = BRAIN_PATH, dry_run: bool = False) -> int:
    """Append new entries to the knowledge base."""
    if not entries:
        logger.info("No new entries to append.")
        return 0

    if dry_run:
        logger.info(f"[DRY RUN] Would append {len(entries)} entries:")
        for entry in entries[:5]:
            logger.info(f"  - {entry.title[:60]}... (score: {calculate_relevance_score(entry):.2f})")
        if len(entries) > 5:
            logger.info(f"  ... and {len(entries) - 5} more")
        return len(entries)

    today = date.today().isoformat()
    header = f"\n\n## Automated Crawl Batch — {today}\n\n"

    new_content = header + "\n".join(entry.to_markdown() for entry in entries)

    try:
        with open(brain_path, "a", encoding="utf-8") as f:
            f.write(new_content)

        logger.info(f"Successfully appended {len(entries)} entries to {brain_path}")
        return len(entries)
    except Exception as e:
        logger.error(f"Failed to append entries: {e}")
        return 0


def save_cache(entries: list[KnowledgeEntry], cache_path: Path = CACHE_PATH) -> None:
    """Save fetched entries to cache for debugging."""
    try:
        cache_data = [
            {
                "title": e.title,
                "url": e.url,
                "authors": e.authors,
                "year": e.year,
                "abstract": e.abstract,
                "source": e.source,
                "type": e.entry_type,
                "score": calculate_relevance_score(e),
            }
            for e in entries
        ]
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(cache_data)} entries to cache at {cache_path}")
    except Exception as e:
        logger.warning(f"Failed to save cache: {e}")


def main(verbose: bool = False, dry_run: bool = False) -> int:
    """Main entry point for the knowledge updater."""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    logger.info(f"[knowledge_updater] Skill #{SKILL_ID} ({SKILL_SLUG})")
    logger.info(f"Starting knowledge update: dry_run={dry_run}")

    all_entries: list[KnowledgeEntry] = []

    logger.info("Fetching ArXiv entries...")
    arxiv_entries = fetch_arxiv_entries()
    logger.info(f"ArXiv: {len(arxiv_entries)} entries")
    all_entries.extend(arxiv_entries)

    logger.info("Crawling horticulture sources...")
    for source_name, source_url in HORTICULTURE_SOURCES.items():
        logger.debug(f"Crawling {source_name}...")
        entries = crawl_horticulture_source(source_name, source_url)
        all_entries.extend(entries)

    logger.info("Fetching extension articles...")
    extension_entries = fetch_extension_articles()
    logger.info(f"Extension: {len(extension_entries)} entries")
    all_entries.extend(extension_entries)

    logger.info(f"Total entries fetched: {len(all_entries)}")

    seen_hashes = load_seen_hashes()
    new_entries = score_and_dedupe(all_entries, seen_hashes)
    logger.info(f"After deduplication: {len(new_entries)} unique entries")

    appended = append_to_brain(new_entries, dry_run=dry_run)

    if new_entries:
        save_cache(new_entries)

    logger.info(f"Knowledge update complete. {appended} entries added.")
    return 0


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Update Plant Care Schedule knowledge base with latest research",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate the update without writing to the knowledge base",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    sys.exit(main(verbose=args.verbose, dry_run=args.dry_run))
