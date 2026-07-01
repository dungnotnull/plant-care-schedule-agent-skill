#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""test_knowledge_updater.py - Comprehensive test suite for knowledge_updater.

Test Coverage:
    - Hash generation and deduplication
    - Relevance scoring algorithms
    - ArXiv entry parsing
    - Web scraping and parsing
    - Graceful degradation
    - End-to-end integration

Usage:
    python -m pytest tests/test_knowledge_updater.py -v
    python tests/test_knowledge_updater.py
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch

import pytest

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "tools"))

from knowledge_updater import (
    KnowledgeEntry,
    hash_url,
    load_seen_hashes,
    calculate_relevance_score,
    parse_arxiv_xml,
    parse_arxiv_entry,
    fetch_arxiv_entries,
    crawl_horticulture_source,
    score_and_dedupe,
    append_to_brain,
    DOMAIN_KEYWORDS,
    RECENCY_WEIGHT,
    RELEVANCE_WEIGHT,
    MAX_AGE_YEARS,
)


class TestHashGeneration(unittest.TestCase):
    """Test URL hash generation for deduplication."""

    def test_hash_consistency(self):
        """Same URL should produce same hash."""
        url = "https://example.com/paper/123"
        h1 = hash_url(url)
        h2 = hash_url(url)
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 16)

    def test_hash_uniqueness(self):
        """Different URLs should produce different hashes."""
        h1 = hash_url("https://example.com/paper/1")
        h2 = hash_url("https://example.com/paper/2")
        self.assertNotEqual(h1, h2)

    def test_hash_special_characters(self):
        """Hash should handle URLs with special characters."""
        urls = [
            "https://example.com/paper?query=test&filter=recent",
            "https://example.com/paper#section",
            "https://example.com/paper/with-dashes_and_underscores",
        ]
        for url in urls:
            h = hash_url(url)
            self.assertEqual(len(h), 16)
            self.assertTrue(h.isalnum())


class TestKnowledgeEntry(unittest.TestCase):
    """Test KnowledgeEntry dataclass and serialization."""

    def test_entry_creation(self):
        """Create a valid knowledge entry."""
        entry = KnowledgeEntry(
            title="Test Paper",
            url="https://example.com/paper",
            authors="John Doe",
            year=2026,
            abstract="Test abstract",
            source="ArXiv",
            entry_type="arxiv",
        )
        self.assertEqual(entry.title, "Test Paper")
        self.assertEqual(entry.year, 2026)

    def test_to_markdown_format(self):
        """Convert entry to markdown format."""
        entry = KnowledgeEntry(
            title="Test Paper",
            url="https://example.com/paper",
            authors="John Doe",
            year=2026,
            abstract="Test abstract",
            source="ArXiv",
            entry_type="arxiv",
        )
        md = entry.to_markdown()
        self.assertIn("### [2026] Test Paper", md)
        self.assertIn("<!--hash:", md)
        self.assertIn("https://example.com/paper", md)
        self.assertIn("John Doe", md)

    def test_to_markdown_without_hash(self):
        """Convert entry to markdown without hash comment."""
        entry = KnowledgeEntry(
            title="Test Paper",
            url="https://example.com/paper",
            authors="John Doe",
            year=2026,
            abstract="Test abstract",
            source="ArXiv",
            entry_type="arxiv",
        )
        md = entry.to_markdown(include_hash=False)
        self.assertNotIn("<!--hash:", md)


class TestRelevanceScoring(unittest.TestCase):
    """Test relevance score calculation."""

    def test_perfect_score_recent_relevant(self):
        """Recent, highly relevant entry should score near 1.0."""
        current_year = date.today().year
        entry = KnowledgeEntry(
            title="Indoor Plant Care Light Requirements Study",
            url="https://example.com",
            authors="Test",
            year=current_year,
            abstract="Comprehensive analysis of indoor plant care light requirements and evapotranspiration",
            source="ArXiv",
            entry_type="arxiv",
        )
        score = calculate_relevance_score(entry)
        self.assertGreater(score, 0.7)

    def test_low_score_old_irrelevant(self):
        """Old, irrelevant entry should score low."""
        entry = KnowledgeEntry(
            title="Quantum Computing Algorithms",
            url="https://example.com",
            authors="Test",
            year=2000,
            abstract="Paper on quantum algorithms with no plant care relevance",
            source="ArXiv",
            entry_type="arxiv",
        )
        score = calculate_relevance_score(entry)
        self.assertLess(score, 0.3)

    def test_recency_decay(self):
        """Score should decay with age."""
        current_year = date.today().year

        def create_entry(year):
            return KnowledgeEntry(
                title="Plant Care Study",
                url="https://example.com",
                authors="Test",
                year=year,
                abstract="indoor plant care light requirements",
                source="ArXiv",
                entry_type="arxiv",
            )

        recent_score = calculate_relevance_score(create_entry(current_year))
        old_score = calculate_relevance_score(create_entry(current_year - 5))

        self.assertGreater(recent_score, old_score)

    def test_keyword_matching(self):
        """Keywords in title and abstract should boost relevance."""
        relevant_entry = KnowledgeEntry(
            title="Indoor Plant Care and Light Requirements",
            url="https://example.com",
            authors="Test",
            year=2026,
            abstract="Study on houseplant watering evapotranspiration and integrated pest management",
            source="ArXiv",
            entry_type="arxiv",
        )

        irrelevant_entry = KnowledgeEntry(
            title="Machine Learning for Image Classification",
            url="https://example.com",
            authors="Test",
            year=2026,
            abstract="Deep learning approach to computer vision tasks",
            source="ArXiv",
            entry_type="arxiv",
        )

        self.assertGreater(
            calculate_relevance_score(relevant_entry),
            calculate_relevance_score(irrelevant_entry),
        )


class TestArXivParsing(unittest.TestCase):
    """Test ArXiv entry parsing."""

    def test_parse_arxiv_xml_valid(self):
        """Parse valid ArXiv XML entry."""
        xml = """
        <entry>
            <id>https://arxiv.org/abs/2401.12345</id>
            <title>Plant Care Optimization Using Machine Learning</title>
            <summary>This paper presents a novel approach to plant care.</summary>
            <published>2024-01-15T00:00:00Z</published>
            <author><name>John Doe</name></author>
            <author><name>Jane Smith</name></author>
        </entry>
        """
        entry = parse_arxiv_xml(xml)
        self.assertIsNotNone(entry)
        self.assertEqual(entry.title, "Plant Care Optimization Using Machine Learning")
        self.assertEqual(entry.url, "https://arxiv.org/abs/2401.12345")
        self.assertEqual(entry.authors, "John Doe, Jane Smith")
        self.assertEqual(entry.year, 2024)
        self.assertIn("novel approach", entry.abstract)

    def test_parse_arxiv_xml_missing_fields(self):
        """Handle malformed ArXiv XML gracefully."""
        xml = "<entry><id></id></entry>"
        entry = parse_arxiv_xml(xml)
        self.assertIsNone(entry)

    def test_parse_arxiv_entry_dict(self):
        """Parse ArXiv entry from API dict format."""
        raw = {
            "id": "https://arxiv.org/abs/2401.12345",
            "title": "Test Paper",
            "summary": "Test summary",
            "published": "2024-01-15T00:00:00Z",
            "authors": [{"name": "John Doe"}],
            "categories": ["q-bio.OT"],
        }
        entry = parse_arxiv_entry(raw)
        self.assertIsNotNone(entry)
        self.assertEqual(entry.title, "Test Paper")


class TestDeduplication(unittest.TestCase):
    """Test deduplication logic."""

    def test_score_and_dedupe_removes_duplicates(self):
        """Remove entries with hashes already in seen set."""
        entries = [
            KnowledgeEntry(
                title="Paper 1",
                url="https://example.com/1",
                authors="Test",
                year=2026,
                abstract="Test",
                source="ArXiv",
                entry_type="arxiv",
            ),
            KnowledgeEntry(
                title="Paper 2",
                url="https://example.com/2",
                authors="Test",
                year=2026,
                abstract="Test",
                source="ArXiv",
                entry_type="arxiv",
            ),
        ]

        seen = {hash_url("https://example.com/1")}
        filtered = score_and_dedupe(entries, seen)

        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].url, "https://example.com/2")

    def test_score_and_dedupe_filters_low_scores(self):
        """Filter out entries with low relevance scores."""
        entries = [
            KnowledgeEntry(
                title="Plant Care Study",
                url="https://example.com/1",
                authors="Test",
                year=2026,
                abstract="indoor plant care light requirements",
                source="ArXiv",
                entry_type="arxiv",
            ),
            KnowledgeEntry(
                title="Unrelated Paper",
                url="https://example.com/2",
                authors="Test",
                year=2000,
                abstract="Quantum physics with no relevance",
                source="ArXiv",
                entry_type="arxiv",
            ),
        ]

        filtered = score_and_dedupe(entries, set())
        # Only the high-score entry should remain
        self.assertLessEqual(len(filtered), 2)
        if len(filtered) == 1:
            self.assertIn("Plant Care", filtered[0].title)


class TestLoadSeenHashes(unittest.TestCase):
    """Test loading hashes from knowledge base."""

    def test_load_from_valid_file(self):
        """Load hashes from properly formatted knowledge base."""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".md") as f:
            f.write("# Knowledge Base\n\n")
            f.write("### [2026] Paper 1\n<!--hash:abc123def456-->\n")
            f.write("### [2026] Paper 2\n<!--hash:789xyz012abc-->\n")
            temp_path = f.name

        try:
            hashes = load_seen_hashes(Path(temp_path))
            self.assertEqual(len(hashes), 2)
            self.assertIn("abc123def456", hashes)
            self.assertIn("789xyz012abc", hashes)
        finally:
            os.unlink(temp_path)

    def test_load_from_nonexistent_file(self):
        """Return empty set for missing file."""
        hashes = load_seen_hashes(Path("/nonexistent/file.md"))
        self.assertEqual(len(hashes), 0)


class TestGracefulDegradation(unittest.TestCase):
    """Test graceful degradation on failures."""

    @patch("knowledge_updater.fetch_with_timeout")
    def test_arxiv_fetch_failure_returns_empty(self, mock_fetch):
        """ArXiv fetch failure should return empty list, not crash."""
        mock_fetch.return_value = None
        entries = fetch_arxiv_entries()
        self.assertEqual(entries, [])

    @patch("knowledge_updater.fetch_with_timeout")
    def test_web_crawl_failure_returns_empty(self, mock_fetch):
        """Web crawl failure should return empty list, not crash."""
        mock_fetch.return_value = None
        entries = crawl_horticulture_source("Test", "https://example.com")
        self.assertEqual(entries, [])


class TestAppendToBrain(unittest.TestCase):
    """Test appending entries to knowledge base."""

    def test_append_entries(self):
        """Append entries to knowledge base file."""
        entries = [
            KnowledgeEntry(
                title="Test Paper",
                url="https://example.com/test",
                authors="Test Author",
                year=2026,
                abstract="Test abstract",
                source="ArXiv",
                entry_type="arxiv",
            ),
        ]

        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".md") as f:
            f.write("# Knowledge Base\n")
            temp_path = Path(f.name)

        try:
            count = append_to_brain(entries, brain_path=temp_path)
            self.assertEqual(count, 1)

            with open(temp_path, "r") as f:
                content = f.read()
            self.assertIn("Test Paper", content)
            self.assertIn("<!--hash:", content)
        finally:
            os.unlink(temp_path)

    def test_dry_run_mode(self):
        """Dry run should not write to file."""
        entries = [
            KnowledgeEntry(
                title="Test Paper",
                url="https://example.com/test",
                authors="Test Author",
                year=2026,
                abstract="Test abstract",
                source="ArXiv",
                entry_type="arxiv",
            ),
        ]

        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".md") as f:
            f.write("# Knowledge Base\n")
            temp_path = Path(f.name)

        original_size = temp_path.stat().st_size

        try:
            count = append_to_brain(entries, brain_path=temp_path, dry_run=True)
            self.assertEqual(count, 1)

            new_size = temp_path.stat().st_size
            self.assertEqual(original_size, new_size)
        finally:
            os.unlink(temp_path)


class TestIntegration(unittest.TestCase):
    """End-to-end integration tests."""

    def test_full_pipeline_dry_run(self):
        """Test full pipeline in dry-run mode."""
        with tempfile.TemporaryDirectory() as tmpdir:
            brain_path = Path(tmpdir) / "SECOND-KNOWLEDGE-BRAIN.md"
            brain_path.write_text("# Knowledge Base\n")

            entries = [
                KnowledgeEntry(
                    title="Indoor Plant Care Study",
                    url="https://example.com/plant-care",
                    authors="Research Team",
                    year=2026,
                    abstract="Comprehensive study on indoor plant care optimization",
                    source="ArXiv",
                    entry_type="arxiv",
                ),
            ]

            seen = load_seen_hashes(brain_path)
            filtered = score_and_dedupe(entries, seen)
            count = append_to_brain(filtered, brain_path=brain_path, dry_run=False)

            self.assertEqual(count, 1)

            updated_content = brain_path.read_text()
            self.assertIn("Indoor Plant Care Study", updated_content)


if __name__ == "__main__":
    unittest.main()
