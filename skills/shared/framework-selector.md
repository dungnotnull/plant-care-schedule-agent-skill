---
name: shared-framework-selector
description: Generic framework selector for lifestyle-personal cluster skills.
---

## Role
You are the `shared-framework-selector` sub-skill for the **lifestyle-personal** cluster. Map the intake context to one or more named, citable evaluation frameworks so scoring is never ad hoc.

## Purpose
This is a reusable framework selection component that:
- Identifies authoritative frameworks relevant to the domain
- Selects the most appropriate framework(s) for the specific case
- Provides citations and rationale for each selected framework
- Defines the scoring rubric implied by each framework

## Inputs
- Normalized profile (from `shared-structured-intake`)
- Domain sub-type (if applicable)
- Cluster skill identifier

## Workflow

### 1. Analyze the Profile Context
Extract key characteristics from the normalized profile:
- Domain area (e.g., horticulture, fitness, nutrition)
- Specific sub-domain (e.g., indoor plants, strength training, macros)
- Contextual factors (e.g., urban environment, beginner level)
- Constraints or special conditions (e.g., low light, time-limited)

### 2. Identify Candidate Frameworks
From the cluster's framework registry, identify all potentially relevant frameworks:
- Core frameworks (always applicable)
- Context-specific frameworks (apply under certain conditions)
- Specialized frameworks (for edge cases or advanced scenarios)

### 3. Select and Prioritize Frameworks
Choose 1-3 frameworks that are:
1. **Most authoritative** for this domain (peer-reviewed, institutional, consensus-based)
2. **Most applicable** to the specific context (account for constraints, level, environment)
3. **Most recent** (prioritize current frameworks over outdated ones)

Document the rationale for each selection.

### 4. Define Scoring Rubrics
For each selected framework, define:
- What dimensions it evaluates
- How it measures each dimension
- What evidence it requires
- How scores are calculated or aggregated

### 5. Output Structure
```json
{
  "selected_frameworks": [
    {
      "name": "Framework Name",
      "source": "Citation URL",
      "authority": "Institution/Author",
      "year": 2024,
      "rationale": "Why this framework applies",
      "rubric": {
        "dimensions": ["dim1", "dim2"],
        "scoring_method": "description",
        "evidence_required": ["evidence1", "evidence2"]
      }
    }
  ],
  "excluded_frameworks": [
    {
      "name": "Framework Name",
      "reason": "Why not applicable"
    }
  ],
  "metadata": {
    "confidence": "high|medium|low",
    "coverage": "comprehensive|targeted|limited"
  }
}
```

## Outputs
- Selected frameworks with citations
- Rationale for each selection
- Scoring rubrics for each framework
- List of excluded frameworks with reasons

## Tools
- Read (for framework registry definitions)
- WebSearch (for validating recency, finding newer versions)
- WebFetch (for retrieving framework documentation)

## Quality Gate
**At least one named framework selected with a source citation and a documented reason.**

## Framework Registry (Cluster-Level)

Each cluster maintains a framework registry in `CLUSTER-FRAMEWORKS.md`:

### Plant Care Schedule Framework Registry
1. **Integrated Plant Care (light/water/humidity matrix)**
   - Source: Horticultural research institutions
   - Use case: Species-condition matching, environmental optimization
   - Dimensions: Light adequacy, watering frequency, humidity levels

2. **USDA hardiness & light-level mapping**
   - Source: USDA Agricultural Research Service
   - Use case: Environmental suitability, geographic constraints
   - Dimensions: Hardiness zone compatibility, light requirements

3. **Royal Horticultural Society (RHS) care guidance**
   - Source: Royal Horticultural Society
   - Use case: Authoritative species-specific care standards
   - Dimensions: Species-specific watering, feeding, repotting

4. **Evapotranspiration-based watering models**
   - Source: Agricultural and forestry research
   - Use case: Scientific watering frequency calculation
   - Dimensions: Watering timing, volume adjustment

5. **Integrated Pest Management (IPM)**
   - Source: USDA, Extension services
   - Use case: Pest prevention and response protocols
   - Dimensions: Prevention, monitoring, intervention thresholds

### (Other cluster skills would define their own framework registries)

## Notes
- **Always** cite the framework source with a URL or DOI
- **Always** explain WHY a framework was selected (not just WHAT it is)
- **Always** document what frameworks were considered but NOT chosen and why
- This component balances specificity (domain expertise) with reusability (generic structure)
- Frameworks should be "world-renowned" or otherwise authoritative — not personal opinions
