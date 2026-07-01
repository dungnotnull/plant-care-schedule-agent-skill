# Changelog

All notable changes to Plant Care Schedule will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Production-grade knowledge updater with ArXiv API integration
- Cron-compatible scheduler for weekly knowledge updates
- Comprehensive test suite with 7 scenarios (including adversarial cases)
- Automated test runner with HTML and JSON reports
- Shared cluster sub-skills for lifestyle-personal cluster
- Cross-skill wiring documentation
- Production README and documentation

### Changed
- Enhanced knowledge_updater.py with full crawl4ai pipeline
- Improved error handling and graceful degradation
- Standardized output schema across all scoring dimensions

### Fixed
- Deduplication logic for knowledge base entries
- Relevance scoring algorithm for better accuracy

## [1.0.0] - 2026-07-01

### Added
- Initial release of Plant Care Schedule skill
- 8-dimension scoring system
- Integration with 5 authoritative horticulture frameworks
- Prioritized improvement roadmap generation
- Self-improving knowledge base
- 4 sub-skills: intake, framework selector, scoring engine, roadmap
- Quality gates for all outputs
- 3 initial test scenarios

### Documentation
- Technical specification (PROJECT-detail.md)
- Development phase tracking (PROJECT-DEVELOPMENT-PHASE-TRACKING.md)
- Knowledge base (SECOND-KNOWLEDGE-BRAIN.md)
- Cluster wiring documentation (CLUSTER-WIRING.md)

## [0.1.0] - 2026-06-18

### Added
- Project scaffolding
- Initial skill architecture
- Framework research and selection
- Knowledge base seeded with 5 frameworks and 4 sources
