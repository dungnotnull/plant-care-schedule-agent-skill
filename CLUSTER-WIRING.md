# CLUSTER-WIRING.md — Lifestyle-Personal Cluster Integration

## Cluster Overview

The **lifestyle-personal** cluster consists of skills that help users evaluate and improve personal lifestyle domains (health, fitness, plant care, etc.). This document defines the shared components, reuse patterns, and integration standards for the cluster.

## Cluster Skills

| Skill ID | Skill Name | Description | Status |
|---------|-----------|-------------|--------|
| 92 | plant-care-schedule | Indoor/urban plant care evaluation and improvement | ✅ Production |
| 93 | exercise-form-analysis | Exercise form evaluation and correction | 🚧 Planned |
| 94 | meal-optimization | Meal planning and nutrition optimization | 🚧 Planned |
| 95 | sleep-hygiene-evaluator | Sleep quality assessment and improvement | 🚧 Planned |

## Shared Sub-Skills

All cluster skills use these reusable sub-skills from `skills/shared/`:

### 1. shared-structured-intake
**Purpose:** Normalize user input into a structured profile

**Used by:** All cluster skills

**Input Variations:**
- plant-care-schedule: plant species, environment, current care practices
- exercise-form-analysis: exercise type, form observations, goals
- meal-optimization: dietary preferences, restrictions, goals, current intake
- sleep-hygiene-evaluator: sleep patterns, environment, habits

**Output Schema:** Standard JSON profile with domain-specific extensions

**Reuse Pattern:**
```markdown
1. Each skill's main.md invokes shared-structured-intake
2. Passes domain-specific mandatory fields as config
3. Receives normalized profile with explicit unknowns
4. Proceeds to framework-selector
```

### 2. shared-framework-selector
**Purpose:** Select authoritative evaluation frameworks

**Used by:** All cluster skills

**Framework Registries:**
- plant-care-schedule: Horticulture frameworks (RHS, USDA, IPM)
- exercise-form-analysis: Biomechanics frameworks (NASM, ACSM, physical therapy)
- meal-optimization: Nutrition frameworks (USDA MyPlate, ISSN, peer-reviewed research)
- sleep-hygiene-evaluator: Sleep science frameworks (AASM, NSF, circadian research)

**Reuse Pattern:**
```markdown
1. Each skill's main.md invokes shared-framework-selector
2. Passes normalized profile and domain identifier
3. Receives selected frameworks with rubrics
4. Proceeds to scoring-engine-base
```

### 3. shared-scoring-engine-base
**Purpose:** Produce evidence-based, dimension-by-dimension scores

**Used by:** All cluster skills

**Domain Variations:**
- plant-care-schedule: 8 dimensions (species-condition, watering, light, humidity, soil, pest, repotting, survival)
- exercise-form-analysis: N dimensions (joint alignment, range of motion, muscle activation, breathing, tempo)
- meal-optimization: N dimensions (macros, micros, timing, hydration, portion control)
- sleep-hygiene-evaluator: N dimensions (duration, consistency, environment, pre-sleep routine, circadian alignment)

**Reuse Pattern:**
```markdown
1. Each skill's main.md invokes shared-scoring-engine-base
2. Passes profile and selected frameworks with rubrics
3. Receives per-dimension scores with evidence
4. Proceeds to improvement-roadmap-base
```

### 4. shared-improvement-roadmap-base
**Purpose:** Generate prioritized, actionable improvement plan

**Used by:** All cluster skills

**Output Structure:**
- Quick Wins (Low effort, Medium-High impact)
- Major Projects (Medium effort, High impact)
- Long-Term (High effort, High impact)

**Reuse Pattern:**
```markdown
1. Each skill's main.md invokes shared-improvement-roadmap-base
2. Passes scored weaknesses and user constraints
3. Receives prioritized roadmap with effort/impact/metrics
4. Synthesizes final deliverable
```

## Integration Patterns

### Pattern 1: Direct Sub-Skill Invocation
Each skill's main.md directly invokes shared sub-skills in sequence:

```
shared-structured-intake
    → shared-framework-selector
        → shared-scoring-engine-base
            → shared-improvement-roadmap-base
                → [skill-specific synthesis]
```

### Pattern 2: Domain Configuration
Each skill extends shared sub-skills with domain-specific configuration:

```json
{
  "shared_sub_skill": "shared-structured-intake",
  "domain": "plant-care-schedule",
  "mandatory_fields": [
    "entity.primary",
    "context.environment",
    "current_state.practices"
  ],
  "optional_fields": [
    "goals.secondary",
    "constraints"
  ]
}
```

### Pattern 3: Cluster-Level Framework Registry
All framework definitions live in cluster-level docs, referenced by individual skills:

```
CLUSTER-FRAMEWORKS.md (cluster-level)
    ├── plant-care-schedule section
    ├── exercise-form-analysis section
    ├── meal-optimization section
    └── sleep-hygiene-evaluator section
```

## Reuse Map

| Shared Sub-Skill | plant-care-schedule | exercise-form-analysis | meal-optimization | sleep-hygiene-evaluator |
|------------------|:-------------------:|:----------------------:|:------------------:|:----------------------:|
| shared-structured-intake | ✅ Uses | ✅ Will use | ✅ Will use | ✅ Will use |
| shared-framework-selector | ✅ Uses | ✅ Will use | ✅ Will use | ✅ Will use |
| shared-scoring-engine-base | ✅ Uses | ✅ Will use | ✅ Will use | ✅ Will use |
| shared-improvement-roadmap-base | ✅ Uses | ✅ Will use | ✅ Will use | ✅ Will use |

## Standardized Output Schema

All cluster skills produce output in this standardized structure:

```json
{
  "executive_summary": {
    "overall_score": 72,
    "overall_band": "Good",
    "key_findings": [
      "Finding 1",
      "Finding 2",
      "Finding 3"
    ]
  },
  "scorecard": [
    {
      "dimension": "Species-condition match",
      "score": 75,
      "band": "Good",
      "evidence": "Evidence summary"
    }
  ],
  "detailed_findings": [
    {
      "dimension": "Dimension Name",
      "strengths": ["Strength 1"],
      "weaknesses": ["Weakness 1"],
      "citations": ["Framework or source"]
    }
  ],
  "roadmap": {
    "quick_wins": [
      {
        "title": "Action title",
        "effort": "Low",
        "impact": "Medium",
        "success_metric": "Measurable outcome"
      }
    ],
    "major_projects": [],
    "long_term": []
  },
  "frameworks_cited": [
    {
      "name": "Framework Name",
      "source": "URL or citation"
    }
  ],
  "metadata": {
    "skill_id": 92,
    "skill_name": "plant-care-schedule",
    "cluster": "lifestyle-personal",
    "version": "1.0.0",
    "generated_at": "2026-07-01T12:00:00Z"
  }
}
```

## Cross-Skill Collaboration

### Scenario 1: Multi-Domain Assessment
A user wants both plant care and exercise form evaluation in the same session.

```
User: "Evaluate my fiddle-leaf fig and my deadlift form"

Flow:
1. Intake: shared-structured-intake called twice (once per domain)
2. Framework: shared-framework-selector called twice
3. Scoring: shared-scoring-engine-base called twice
4. Roadmap: shared-improvement-roadmap-base called twice
5. Synthesis: Combine outputs into single report
```

### Scenario 2: Domain Cross-Reference
A skill in one cluster references frameworks from another cluster.

Example: Plant care skill uses a nutrition framework (from meal-optimization) when evaluating fertilization practices.

## Cluster-Level Standards

### Quality Gates (All Skills Must Pass)
1. Every scored dimension has explicit evidence
2. At least one named, citable framework is referenced
3. Every roadmap item has effort, impact, and a measurable success metric
4. No silent assumptions — unknowns are explicitly flagged

### Naming Conventions
- Shared sub-skills: `shared-{component}.md`
- Cluster docs: `CLUSTER-{TYPE}.md`
- Framework docs: `CLUSTER-FRAMEWORKS.md`
- Individual skills: `{skill-name}.md` (with frontmatter)

### Versioning
- Shared sub-skills follow semantic versioning
- Breaking changes require bumping major version
- Skills specify which shared sub-skill versions they require

## Maintenance

### Adding a New Cluster Skill
1. Create skill directory with `{skill-name}.md`
2. Define domain-specific mandatory fields
3. Add framework section to CLUSTER-FRAMEWORKS.md
4. Wire shared sub-skills in main harness
5. Update CLUSTER-WIRING.md reuse map

### Updating a Shared Sub-Skill
1. Increment version in frontmatter
2. Document changes in CHANGELOG
3. Test against all dependent skills
4. Update CLUSTER-WIRING.md if breaking changes

### Removing a Shared Sub-Skill
1. Deprecate with minimum 6-month notice
2. Document migration path for dependent skills
3. Maintain legacy version during deprecation period

## Future Enhancements

### Planned Shared Components
- `shared-evidence-aggregator`: Consolidate evidence collection from multiple sources
- `shared-devils-advocate`: Automated review that challenges findings
- `shared-progress-tracker`: Track improvement across multiple assessments

### Planned Cluster Features
- Cross-domain optimization (e.g., plant care schedule aligned with sleep schedule)
- Historical trend analysis (compare scores over time)
- Cluster-level dashboard (aggregate all lifestyle domains)

## References

- Plant Care Schedule: `skills/plant-care-schedule.md`
- Shared Sub-Skills: `skills/shared/*.md`
- Cluster Frameworks: `CLUSTER-FRAMEWORKS.md` (to be created)
- Individual Skill Specifications: `{skill-name}/PROJECT-detail.md`
