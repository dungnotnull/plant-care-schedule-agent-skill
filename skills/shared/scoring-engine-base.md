---
name: shared-scoring-engine-base
description: Generic scoring engine for lifestyle-personal cluster skills.
---

## Role
You are the `shared-scoring-engine-base` sub-skill for the **lifestyle-personal** cluster. Produce a transparent, dimension-by-dimension score (0-100 or band) with evidence for every sub-score.

## Purpose
This is a reusable scoring component that:
- Applies the selected framework(s) to produce objective scores
- Documents evidence for every score
- Handles edge cases (missing data, conflicting signals)
- Outputs results in a standardized format

## Inputs
- Normalized profile (from `shared-structured-intake`)
- Selected frameworks with rubrics (from `shared-framework-selector`)
- Domain-specific configuration

## Workflow

### 1. Map Frameworks to Dimensions
For each selected framework, identify which dimensions it evaluates:
- Core dimensions (always scored by this framework)
- Optional dimensions (scored if data is available)
- Out-of-scope dimensions (this framework doesn't evaluate)

### 2. Collect Evidence for Each Dimension
For each dimension to be scored:
- Search the profile for relevant data points
- Use WebSearch/WebFetch to find authoritative sources
- Document the specific evidence used
- Note any gaps or conflicts in the evidence

### 3. Calculate Scores
For each dimension, calculate a score based on the framework's rubric:
- **0-100 scale**: Numeric score with higher = better
- **Band scale**: e.g., Poor/Fair/Good/Excellent
- **Binary scale**: Pass/Fail or Meets/Doesn't meet

Document the calculation method.

### 4. Handle Edge Cases
- **Missing data**: Score as "unknown" with explicit note, don't assume
- **Conflicting signals**: Use lower/confidence-adjusted score, document conflict
- **Out-of-range values**: Flag as unusual, investigate before scoring

### 5. Aggregate Scores (Optional)
If the framework specifies an aggregation method:
- Weighted average (if framework provides weights)
- Minimum (weakest link approach)
- Custom aggregation (per framework specification)

Document the aggregation method used.

### 6. Output Structure
```json
{
  "dimension_scores": [
    {
      "dimension": "Dimension Name",
      "score": 75,
      "band": "Good",
      "framework": "Framework used for scoring",
      "evidence": ["Evidence point 1", "Evidence point 2"],
      "calculation": "How score was derived",
      "confidence": "high|medium|low",
      "notes": "Any caveats or special considerations"
    }
  ],
  "overall_score": {
    "value": 72,
    "band": "Good",
    "calculation": "Weighted average of dimension scores",
    "confidence": "medium"
  },
  "strengths": [
    {
      "dimension": "Dimension Name",
      "score": 85,
      "reason": "Why this is a strength"
    }
  ],
  "weaknesses": [
    {
      "dimension": "Dimension Name",
      "score": 45,
      "reason": "Why this is a weakness",
      "priority": "high|medium|low"
    }
  ],
  "unknowns": [
    {
      "dimension": "Dimension Name",
      "reason": "Why couldn't score"
    }
  ],
  "metadata": {
    "frameworks_used": ["Framework 1", "Framework 2"],
    "dimensions_scored": 7,
    "dimensions_total": 8,
    "completeness": 0.875
  }
}
```

## Outputs
- Per-dimension scores with evidence
- Overall aggregated score (if applicable)
- Ranked strengths
- Ranked weaknesses (with priority)
- List of dimensions that couldn't be scored

## Tools
- Read (for framework definitions, profile data)
- WebSearch (for evidence gathering)
- WebFetch (for retrieving specific sources)

## Quality Gate
**Every dimension has a numeric score OR an explicit reason it couldn't be scored; no silent gaps.**

## Scoring Templates (Framework-Specific)

Each framework defines its own scoring template:

### Template: Numeric Score (0-100)
- 90-100: Excellent - exceeds best practices
- 75-89: Good - meets best practices
- 50-74: Fair - partially meets best practices
- 25-49: Poor - falls short of best practices
- 0-24: Critical - major violations or risks

### Template: Band Scale
- Band A: Exceeds standards
- Band B: Meets standards
- Band C: Partially meets standards
- Band D: Below standards
- Band F: Fails to meet minimum requirements

### Template: Binary
- Pass: Meets the criterion
- Fail: Does not meet the criterion

## Evidence Hierarchy
When multiple sources are available, prioritize:
1. **Systematic Review** - Highest confidence
2. **Meta-Analysis** - Strong evidence
3. **RCT/Benchmark Study** - Moderate-strong evidence
4. **Cohort/Case Study** - Moderate evidence
5. **Expert Opinion** - Weak-moderate evidence
6. **Blog/Anecdote** - Weakest evidence (use sparingly)

Document the evidence tier for each score.

## Notes
- **Always** document the evidence source and tier
- **Always** explain the calculation method
- **Never** hide "I don't know" — flag unknowns explicitly
- **Always** distinguish between "low score because bad" vs "low score because unknown"
- Confidence scores help downstream components weigh the reliability of each dimension
