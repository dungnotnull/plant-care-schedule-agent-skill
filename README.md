# Plant Care Schedule 🌿

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-passing-green.svg)](tests/)

> Build and score a survival-optimized care schedule per plant species, light, and humidity.

**Plant Care Schedule** is a research-first evaluation skill that turns Claude into a horticulturist specializing in indoor and urban container gardening. It binds every assessment to world-renowned frameworks (RHS, USDA, IPM) and delivers evidence-based scoring with a prioritized improvement roadmap.

## 🎯 What It Does

- **Intake your plant context**: Species, environment (light/humidity/temperature), current care practices, goals, and constraints
- **Bind to named frameworks**: Selects authoritative horticulture frameworks for your specific case
- **Score on 8 dimensions**: Species-condition match, watering, light, humidity, soil, pests, repotting, and survival likelihood
- **Generate actionable roadmap**: Prioritized improvements with effort/impact estimates and measurable success metrics
- **Self-improving knowledge**: Automated weekly updates from ArXiv, RHS, Missouri Botanical Garden, USDA, and university extensions

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/plant-care-schedule.git
cd plant-care-schedule

# Install Python dependencies
pip install -r requirements.txt

# (Optional) Install crawl4ai for web crawling
pip install crawl4ai
```

### Basic Usage

```python
from skills.main import plant_care_schedule

# Run a full assessment
result = plant_care_schedule("""
I have a Ficus lyrata (fiddle-leaf fig) in an east-facing window.
I water it weekly with tap water. The leaves are turning brown at the edges.
Humidity is around 40%. I want it to thrive and grow new leaves.
""")

print(result)
```

### CLI Usage

```bash
# Run a full assessment
python -m skills.main "your plant care context here"

# Update knowledge base
python tools/knowledge_updater.py

# Run with scheduler
python tools/scheduler.py --force
```

## 📊 Scoring Dimensions

| Dimension | Description | Framework |
|-----------|-------------|------------|
| Species-condition match | How well species matches environment | Integrated Plant Care matrix |
| Watering schedule fit | Appropriateness of watering frequency | Evapotranspiration models |
| Light adequacy | Sufficiency of light for species | USDA light-level mapping |
| Humidity & temperature | Environmental suitability | RHS care guidance |
| Soil & feeding | Soil composition and fertilization | RHS care guidance |
| Pest risk & prevention | IPM protocol adherence | Integrated Pest Management |
| Repotting cadence | Repotting timing appropriateness | RHS care guidance |
| Survival likelihood | Overall probability of thriving | Composite of above |

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/

# Run specific test suite
python tests/test_runner.py

# Run with verbose output
python tests/test_runner.py --verbose

# Run specific scenario
python tests/test_runner.py --scenario 1
```

Test coverage includes:
- 7 comprehensive test scenarios (including adversarial cases)
- Unit tests for knowledge updater
- Quality gate validation
- Graceful degradation testing

## 🔄 Automated Knowledge Updates

The knowledge base automatically updates weekly with:

- **ArXiv research**: Latest papers in q-bio.OT and related categories
- **Authority sources**: RHS, Missouri Botanical Garden, USDA hardiness zones
- **University extensions**: Evidence-based horticulture guidance

### Schedule Weekly Updates (cron)

```bash
# Edit crontab
crontab -e

# Add this line for weekly updates at 2 AM Sunday
0 2 * * 0 cd /path/to/plant-care-schedule && python tools/scheduler.py >> /var/log/plant-care-schedule.log 2>&1
```

## 📁 Project Structure

```
plant-care-schedule/
├── README.md                           # This file
├── CLAUDE.md                           # Project instructions
├── PROJECT-detail.md                   # Technical specification
├── PROJECT-DEVELOPMENT-PHASE-TRACKING.md # Phase tracking
├── SECOND-KNOWLEDGE-BRAIN.md           # Living knowledge base
├── CLUSTER-WIRING.md                   # Cluster integration docs
│
├── skills/                             # Skill definitions
│   ├── main.md                         # Main harness skill
│   ├── sub-profile-intake.md          # Profile collection
│   ├── sub-framework-selector.md      # Framework selection
│   ├── sub-scoring-engine.md          # Scoring logic
│   ├── sub-improvement-roadmap.md     # Roadmap generation
│   └── shared/                         # Cluster-shared components
│       ├── structured-intake.md
│       ├── framework-selector.md
│       ├── scoring-engine-base.md
│       └── improvement-roadmap-base.md
│
├── tools/                              # Automation tools
│   ├── knowledge_updater.py           # Web crawler and knowledge updater
│   └── scheduler.py                    # Cron-compatible scheduler
│
└── tests/                              # Test suite
    ├── test-scenarios.md               # Test scenario definitions
    ├── test_runner.py                  # Automated test runner
    └── test_knowledge_updater.py       # Unit tests for updater
```

## 🧠 Evaluation Frameworks

The skill uses these authoritative, citable frameworks:

1. **Integrated Plant Care (light/water/humidity matrix)** — Species-condition matching
2. **USDA hardiness & light-level mapping** — Environmental suitability
3. **Royal Horticultural Society care guidance** — Authoritative species care standards
4. **Evapotranspiration-based watering models** — Watering frequency logic
5. **IPM (Integrated Pest Management)** — Pest prevention and response

## 📖 Documentation

- [Technical Specification](PROJECT-detail.md) — Full technical details and architecture
- [Development Phases](PROJECT-DEVELOPMENT-PHASE-TRACKING.md) — Phase roadmap and tracking
- [Knowledge Base](SECOND-KNOWLEDGE-BRAIN.md) — Living domain knowledge
- [Cluster Integration](CLUSTER-WIRING.md) — Cross-skill wiring and reuse patterns

## 🤝 Contributing

We welcome contributions! Areas where we'd love help:

- **Framework additions**: New authoritative horticulture frameworks
- **Test scenarios**: Additional edge cases and adversarial inputs
- **Documentation**: Improvements to guides and examples
- **Internationalization**: Region-specific care guidance

### Development Workflow

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for your changes
4. Ensure all tests pass (`python tests/test_runner.py`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Royal Horticultural Society** — Authoritative plant care guidance
- **USDA Agricultural Research Service** — Hardiness zone and plant data
- **Missouri Botanical Garden** — Plant finder and taxonomy
- **University Extension Services** — Evidence-based horticulture practices
- **ArXiv** — Latest plant biology and horticulture research

## 📧 Contact

- Project issues: [GitHub Issues](https://github.com/yourusername/plant-care-schedule/issues)
- Documentation: [Wiki](https://github.com/yourusername/plant-care-schedule/wiki)

## 🌟 Similar Skills

This is part of the **lifestyle-personal** cluster:

- `exercise-form-analysis` — Evaluate and improve exercise form
- `meal-optimization` — Optimize meal planning and nutrition
- `sleep-hygiene-evaluator` — Assess and improve sleep quality

See [CLUSTER-WIRING.md](CLUSTER-WIRING.md) for integration details.

---

**Made with 🌿 by the Plant Care Schedule team**

*"Every plant deserves an evidence-based care schedule."*
