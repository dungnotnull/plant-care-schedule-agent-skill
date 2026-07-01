# PROJECT-detail.md — Indoor/Urban Plant Care Schedule

## Executive Summary
`plant-care-schedule` turns Claude into a horticulturist specializing in indoor and urban container gardening across climate zones. It runs a research-first harness that intakes the user's case, binds it to named world-renowned frameworks, scores it on 8 dimensions, and returns a prioritized improvement roadmap with effort/impact. The skill is self-improving: `tools/knowledge_updater.py` continuously refreshes its knowledge base from authoritative sources.

## Problem Statement
Urban plant owners kill plants through wrong watering, light, and humidity. They need a species-specific, condition-aware care schedule with a realistic survival assessment.

## Target Users & Use Cases
- Primary: practitioners and non-experts who need an expert-grade, evidence-based assessment of their indoor/urban plant care schedule artifact.
- Trigger examples:
  - User says: "Full assessment" → skill score every dimension with evidence, highlight species-condition match and watering schedule fit findings, deliver a prioritized roadmap
  - User says: "Targeted concern" → skill diagnose the light adequacy issue against the named framework and return focused, measurable fixes
  - User says: "Benchmark / improvement loop" → skill re-score against the same rubric, show the before/after delta per dimension, and update the roadmap

## Harness Architecture
```
intake/requirements
    │  profile-intake → framework-selector → scoring-engine → improvement-roadmap → synthesis
    ▼
[named frameworks] → [multi-dimensional scoring] → [prioritized roadmap] → [quality/compliance gates] → DELIVERABLE
```

## Evaluation Frameworks (world-renowned, citable)
- **Integrated Plant Care (light/water/humidity matrix)** — Species-condition matching
- **USDA hardiness & light-level mapping** — Environmental suitability
- **Royal Horticultural Society care guidance** — Authoritative species care standards
- **Evapotranspiration-based watering models** — Watering frequency logic
- **IPM (Integrated Pest Management)** — Pest prevention and response

## Scoring Dimensions
1. Species-condition match
2. Watering schedule fit
3. Light adequacy
4. Humidity & temperature
5. Soil & feeding
6. Pest risk & prevention
7. Repotting cadence
8. Survival likelihood

## Full Sub-Skill Catalog
### `sub-profile-intake`
- **Purpose:** Collect a complete, normalized profile before any analysis so downstream scoring is grounded in real inputs, not assumptions.
- **Inputs:** Free-form user description, uploaded artifacts, answers to clarifying questions
- **Outputs:** Normalized profile object (JSON-like) with goals, constraints, current state, and explicit unknowns flagged
- **Tools:** Read, WebSearch
- **Quality gate:** All mandatory fields captured or explicitly marked 'unknown'; no silent assumptions.
### `sub-framework-selector`
- **Purpose:** Map the intake context to one or more named, citable evaluation frameworks so scoring is never ad hoc.
- **Inputs:** Normalized profile, domain sub-type
- **Outputs:** Chosen framework(s) with citation, rationale, and the scoring rubric they imply
- **Tools:** Read, WebSearch, WebFetch
- **Quality gate:** At least one named framework selected with a source citation and a documented reason.
### `sub-scoring-engine`
- **Purpose:** Produce a transparent, dimension-by-dimension score (0-100 or band) with evidence for every sub-score.
- **Inputs:** Normalized profile, selected framework + rubric
- **Outputs:** Per-dimension scores, weighted total, strengths, and ranked weaknesses each tied to evidence
- **Tools:** Read, WebSearch
- **Quality gate:** Every dimension has a numeric score AND a one-line evidence/justification; no unscored dimension.
### `sub-improvement-roadmap`
- **Purpose:** Convert weaknesses into a sequenced, effort/impact-ranked action plan the user can execute.
- **Inputs:** Scored weaknesses, user constraints
- **Outputs:** Prioritized roadmap (Quick wins / Major projects / Long-term) with effort, impact, and success metric per item
- **Tools:** Read, Write
- **Quality gate:** Every recommendation has effort, impact, and a measurable success criterion.

## Skill File Format Specification
Each skill file uses YAML frontmatter (`name`, `description`) followed by: Role & Persona, Workflow (Harness Flow), Sub-skills Available, Tools, Output Format, Quality Gates. `skills/main.md` is the harness entry point and invokes the sub-skills above in order.

## E2E Execution Flow
1. Parse the user request and uploaded artifact(s).
2. Run intake/requirements sub-skill; flag unknowns (no silent assumptions).
3. (No safety gate for this cluster.)
4. Select governing framework(s) and rubric.
5. Score every dimension with cited evidence.
6. Generate the prioritized roadmap (effort/impact + success metric).
7. Run quality/devil's-advocate review.
8. Synthesize the final professional deliverable; pass all quality gates before display.

## SECOND-KNOWLEDGE-BRAIN Integration
- Sources: Royal Horticultural Society, Missouri Botanical Garden Plant Finder, USDA hardiness zones, University extension horticulture
- ArXiv categories: q-bio.OT
- Search queries: "indoor plant care light requirements", "houseplant watering evapotranspiration", "integrated pest management houseplant"
- Append format: dated entries with Title, Authors, Year, Venue, DOI/Link, Relevance.

## Supporting Tools Spec
`tools/knowledge_updater.py`: crawl4ai → fetch → parse → score (recency × relevance) → dedupe (URL/DOI hash) → append to `SECOND-KNOWLEDGE-BRAIN.md`. Schedule: weekly cron.

## Quality Gates (must all pass before output)
- Every scored dimension has evidence.
- At least one named framework cited.
- Roadmap items each have effort, impact, and a measurable success metric.
- Devil's-advocate review passed.

## Test Scenarios
1. **Full assessment** — Input: User submits a complete indoor/urban plant care schedule artifact and asks for a full evaluation → Expected: Score every dimension with evidence, highlight species-condition match and watering schedule fit findings, deliver a prioritized roadmap
2. **Targeted concern** — Input: User reports a specific weakness in light adequacy → Expected: Diagnose the light adequacy issue against the named framework and return focused, measurable fixes
3. **Benchmark / improvement loop** — Input: User wants to compare a revised version against a prior baseline → Expected: Re-score against the same rubric, show the before/after delta per dimension, and update the roadmap

## Key Design Decisions
1. Scoring is always bound to named, citable frameworks — never ad hoc.
2. Intake forbids silent assumptions; unknowns are surfaced.
3. Roadmap is effort/impact-ranked and measurable.
4. Knowledge base is self-updating for trend alignment.
5. Devil's-advocate review is mandatory before output.
