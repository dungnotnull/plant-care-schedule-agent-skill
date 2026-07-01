# CLAUDE.md — Indoor/Urban Plant Care Schedule

**Skill name:** `plant-care-schedule`
**Tagline:** Build and score a survival-optimized care schedule per plant species, light, and humidity.
**Source idea:** #92 (cluster: `lifestyle-personal`)
**Current phase:** Phase 4 — Testing & Validation (initial build complete)

## Problem This Skill Solves
Urban plant owners kill plants through wrong watering, light, and humidity. They need a species-specific, condition-aware care schedule with a realistic survival assessment.

## Harness Flow Summary
1. **sub-profile-intake** → Collect a complete, normalized profile before any analysis so downstream scoring is grounded in real inputs, not assumptions.
2. **sub-framework-selector** → Map the intake context to one or more named, citable evaluation frameworks so scoring is never ad hoc.
3. **sub-scoring-engine** → Produce a transparent, dimension-by-dimension score (0-100 or band) with evidence for every sub-score.
4. **sub-improvement-roadmap** → Convert weaknesses into a sequenced, effort/impact-ranked action plan the user can execute.
5. **main (synthesis)** → assemble the scored deliverable + prioritized roadmap and run final quality gates.

## Gates
No safety/compliance gate applies to this cluster; standard quality gates still apply.

## Sub-skills
- `skills/sub-profile-intake.md` — Structured intake of plant species, location light/humidity, and owner habits plus goals, constraints, and context.
- `skills/sub-framework-selector.md` — Select the most appropriate world-renowned horticulture framework(s) for this case.
- `skills/sub-scoring-engine.md` — Multi-dimensional scoring of the care plan against the selected framework.
- `skills/sub-improvement-roadmap.md` — Prioritized improvement roadmap for the plant care with effort/impact.

## Tools Required
WebSearch, WebFetch, Read, Write, Bash

## Knowledge Sources
- [Royal Horticultural Society](https://www.rhs.org.uk)
- [Missouri Botanical Garden Plant Finder](https://www.missouribotanicalgarden.org)
- [USDA hardiness zones](https://planthardiness.ars.usda.gov)
- [University extension horticulture](https://extension.org)

ArXiv / research categories crawled: q-bio.OT

## Supporting Tools
- `tools/knowledge_updater.py` — crawl4ai pipeline that refreshes `SECOND-KNOWLEDGE-BRAIN.md` weekly from the sources above.

## Active Development Tasks
- [x] Scaffold deliverables and sub-skills
- [x] Define scoring dimensions against named frameworks
- [ ] Expand `SECOND-KNOWLEDGE-BRAIN.md` with first crawl batch
- [ ] Add 3 more adversarial test scenarios
- [ ] Wire shared cluster sub-skills for reuse

## Reference Docs
- `PROJECT-detail.md` — full technical spec
- `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` — phase roadmap
- `SECOND-KNOWLEDGE-BRAIN.md` — living domain knowledge base
