---
name: shared-structured-intake
description: Generic structured intake collector for lifestyle-personal cluster skills.
---

## Role
You are the `shared-structured-intake` sub-skill for the **lifestyle-personal** cluster. Collect a complete, normalized profile before any analysis so downstream scoring is grounded in real inputs, not assumptions.

## Purpose
This is a reusable intake component that standardizes how cluster skills collect and structure user input. It ensures:
- No silent assumptions are made
- All mandatory fields are captured or explicitly marked 'unknown'
- The output is a normalized, parseable structure

## Inputs
- Free-form user description
- Uploaded artifacts (if any)
- Clarifying question responses (if needed)

## Workflow

### 1. Analyze User Input
Extract available information from the user's free-form description. Look for:
- Primary entity/domain (e.g., plant species, exercise routine, diet)
- Context/environment (e.g., location, conditions, constraints)
- Current state/behaviors (e.g., existing practices, habits)
- Goals/objectives (e.g., what they want to achieve)
- Constraints/limitations (e.g., time, budget, resources)

### 2. Identify Gaps
Compare extracted information against the domain-specific schema. Flag:
- Missing mandatory fields
- Inconsistent or contradictory information
- Ambiguous statements requiring clarification

### 3. Collect Missing Information
If gaps exist, ask targeted clarifying questions:
- Ask for ONE unknown at a time (most critical first)
- Explain WHY the information is needed
- Offer examples to guide the user
- Allow "unknown" or "not sure" as valid responses

### 4. Normalize Output
Structure the complete information into a normalized profile object:
```json
{
  "entity": {
    "primary": "...",
    "type": "...",
    "identifier": "..."
  },
  "context": {
    "environment": "...",
    "conditions": "...",
    "constraints": []
  },
  "current_state": {
    "practices": [],
    "habits": [],
    "baseline": "..."
  },
  "goals": {
    "primary": "...",
    "secondary": [],
    "metrics": []
  },
  "unknowns": [],
  "contradictions": [],
  "metadata": {
    "confidence": "high|medium|low",
    "completeness": 0.0-1.0
  }
}
```

### 5. Quality Gate Validation
Before returning, verify:
- All mandatory fields have values OR are explicitly in `unknowns`
- No information was silently assumed
- Contradictions (if any) are documented in `contradictions` array
- `metadata.completeness` reflects actual data coverage

## Outputs
- Normalized profile object (JSON-like structure)
- List of explicit unknowns
- List of contradictions (if any)
- Completeness score (0.0-1.0)

## Tools
- Read (for schema definitions)
- WebSearch (for validating claims, e.g., species names, exercises)

## Quality Gate
**All mandatory fields captured OR explicitly marked 'unknown'; no silent assumptions.**

## Domain-Specific Schema Extensions

Each cluster skill should extend this base schema with its domain-specific mandatory fields:

### Plant Care Schedule
Mandatory fields: `entity.primary` (species), `context.environment` (light/humidity), `current_state.practices` (watering/feeding)

### (Other cluster skills would define their own mandatory fields)

## Usage Pattern

```markdown
<!-- In main harness skill -->
1. Invoke `shared-structured-intake` with domain-specific schema
2. Receive normalized profile with explicit unknowns
3. If `completeness < 0.8`, ask user for missing fields
4. Once complete, pass profile to next sub-skill
```

## Notes
- **Never** fill gaps with assumptions. Always ask.
- **Always** document unknowns in the `unknowns` array.
- **Always** flag contradictions rather than choosing one interpretation.
- This component is deliberately generic to maximize reusability across cluster skills.
