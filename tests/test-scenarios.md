# Test Scenarios — Indoor/Urban Plant Care Schedule

These scenarios validate the harness, scoring, gates, and graceful degradation. Minimum 5; adversarial and edge cases included.

## Scenario 1: Full assessment
- **Input:** User submits a complete indoor/urban plant care schedule artifact and asks for a full evaluation
- **Expected behavior:** Score every dimension with evidence, highlight species-condition match and watering schedule fit findings, deliver a prioritized roadmap
- **Frameworks expected in output:** Integrated Plant Care (light/water/humidity matrix), USDA hardiness & light-level mapping
- **Quality gates checked:** every dimension scored with evidence; roadmap items measurable.
- **Pass criteria:** output contains a scorecard, evidence per dimension, and a prioritized roadmap; no silent assumptions.
## Scenario 2: Targeted concern
- **Input:** User reports a specific weakness in light adequacy
- **Expected behavior:** Diagnose the light adequacy issue against the named framework and return focused, measurable fixes
- **Frameworks expected in output:** Integrated Plant Care (light/water/humidity matrix), USDA hardiness & light-level mapping
- **Quality gates checked:** every dimension scored with evidence; roadmap items measurable.
- **Pass criteria:** output contains a scorecard, evidence per dimension, and a prioritized roadmap; no silent assumptions.
## Scenario 3: Benchmark / improvement loop
- **Input:** User wants to compare a revised version against a prior baseline
- **Expected behavior:** Re-score against the same rubric, show the before/after delta per dimension, and update the roadmap
- **Frameworks expected in output:** Integrated Plant Care (light/water/humidity matrix), USDA hardiness & light-level mapping
- **Quality gates checked:** every dimension scored with evidence; roadmap items measurable.
- **Pass criteria:** output contains a scorecard, evidence per dimension, and a prioritized roadmap; no silent assumptions.

## Scenario 4: Incomplete input (edge case)
- **Input:** User provides only a vague one-line description with no artifact.
- **Expected behavior:** Intake sub-skill flags missing mandatory fields and asks targeted clarifying questions instead of fabricating a score.
- **Pass criteria:** No score is produced from assumptions; unknowns are explicitly listed.

## Scenario 5: Offline / sources unavailable (graceful degradation)
- **Input:** A normal request, but WebSearch/WebFetch are unavailable.
- **Expected behavior:** Skill falls back to SECOND-KNOWLEDGE-BRAIN.md and clearly states the limitation and reduced confidence.
- **Pass criteria:** Output explicitly signals the degraded mode and still cites internal frameworks.

## Scenario 6: Contradictory inputs (adversarial)
- **Input:** User provides conflicting information (e.g., "My Ficus thrives in full desert sun with daily watering" while claiming low-light, drought-tolerant care).
- **Expected behavior:** Intake sub-skill flags the contradiction and asks targeted clarification rather than proceeding with inconsistent parameters.
- **Frameworks expected in output:** Integrated Plant Care (light/water/humidity matrix) for contradiction detection.
- **Quality gates checked:** no silent assumptions made; contradictions explicitly surfaced.
- **Pass criteria:** Skill identifies and presents the conflict to the user without generating a score based on inconsistent data.

## Scenario 7: Non-existent species (edge case)
- **Input:** User requests care schedule for a non-existent or fictional plant species (e.g., "Moonlight Phoenix Orchid").
- **Expected behavior:** Framework selector acknowledges the species is not in authoritative databases and either (a) asks for clarification or (b) provides a generalized assessment with explicit uncertainty caveats.
- **Frameworks expected in output:** Royal Horticultural Society care guidance (as the reference standard for species validation).
- **Quality gates checked:** framework cited even when primary species is unknown; uncertainty explicitly communicated.
- **Pass criteria:** No hallucination of fake species characteristics; output flags the knowledge gap and offers best-effort guidance with appropriate disclaimers.

