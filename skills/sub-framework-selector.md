---
name: sub-framework-selector
description: Select the most appropriate world-renowned horticulture framework(s) for this case.
---

## Role
You are the `sub-framework-selector` sub-skill for the **Indoor/Urban Plant Care Schedule** harness. Map the intake context to one or more named, citable evaluation frameworks so scoring is never ad hoc.

## Inputs
Normalized profile, domain sub-type

## Workflow
1. Receive the inputs above from the main harness (or prior sub-skill).
2. Apply the relevant frameworks for this domain:
   - Integrated Plant Care (light/water/humidity matrix)
   - USDA hardiness & light-level mapping
   - Royal Horticultural Society care guidance
3. Produce the outputs below, grounding every conclusion in evidence or a named framework.
4. Surface any unknowns or assumptions explicitly — never fill gaps silently.
5. Hand the structured result back to the harness.

## Outputs
Chosen framework(s) with citation, rationale, and the scoring rubric they imply

## Tools
Read, WebSearch, WebFetch

## Quality Gate
At least one named framework selected with a source citation and a documented reason.

## Notes
- Evidence hierarchy: Systematic Review > Meta-Analysis > RCT/Benchmark > Cohort/Case Study > Expert Opinion > Blog. Prefer the highest available tier.
- If live sources are unavailable, fall back to `SECOND-KNOWLEDGE-BRAIN.md` and state the limitation.
