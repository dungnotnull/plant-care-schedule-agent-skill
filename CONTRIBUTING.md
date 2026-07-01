# Contributing to Plant Care Schedule

Thank you for your interest in contributing to Plant Care Schedule! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation Standards](#documentation-standards)
- [Submitting Changes](#submitting-changes)

## Code of Conduct

We are committed to providing a welcoming and inclusive environment. Please:

- Be respectful and constructive
- Welcome newcomers and help them learn
- Focus on what is best for the community
- Show empathy towards other community members

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Git
- Familiarity with horticulture/plant care (helpful but not required)

### Setup Development Environment

```bash
# Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/plant-care-schedule.git
cd plant-care-schedule

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # For development tools

# Install pre-commit hooks
pre-commit install
```

### Understanding the Codebase

Before contributing, please review:

- [README.md](README.md) — Project overview and quick start
- [PROJECT-detail.md](PROJECT-detail.md) — Technical specification
- [CLUSTER-WIRING.md](CLUSTER-WIRING.md) — Architecture and integration patterns

Key directories:
- `skills/` — Skill definitions and shared components
- `tools/` — Automation and knowledge update tools
- `tests/` — Test suite and scenarios

## Development Workflow

### 1. Choose an Issue

Check [GitHub Issues](https://github.com/yourusername/plant-care-schedule/issues) for:
- Bugs needing fixes
- Feature requests
- Documentation improvements
- Enhancement opportunities

Comment on an issue to claim it (if it's not already assigned).

### 2. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

Branch naming conventions:
- `feature/` — New features
- `fix/` — Bug fixes
- `docs/` — Documentation changes
- `test/` — Test additions or updates
- `refactor/` — Code refactoring

### 3. Make Your Changes

Follow the coding standards below. Test your changes thoroughly.

### 4. Write Tests

If your change affects functionality:
- Add or update tests
- Ensure all existing tests pass
- Test edge cases and error conditions

### 5. Update Documentation

If your change affects user-facing behavior:
- Update relevant documentation
- Add examples if applicable
- Update CHANGELOG.md

### 6. Commit Your Changes

```bash
git add .
git commit -m "feat: add new feature description"
```

Commit message format:
- `feat:` — New feature
- `fix:` — Bug fix
- `docs:` — Documentation change
- `test:` — Test addition/update
- `refactor:` — Code refactoring
- `chore:` — Maintenance tasks

### 7. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub with:
- Clear title and description
- Reference to related issue
- Summary of changes
- Screenshots if applicable

## Coding Standards

### Python Code

- Follow PEP 8 style guide
- Use type hints for function signatures
- Write docstrings for functions and classes
- Keep functions focused and concise
- Use meaningful variable names

### Skill Files

- Use YAML frontmatter for metadata
- Follow the template structure
- Include examples in documentation
- Specify tools required

### Documentation

- Use clear, concise language
- Include examples where helpful
- Update table of contents if needed
- Use proper Markdown formatting

## Testing Guidelines

### Running Tests

```bash
# Run all tests
python tests/test_runner.py

# Run with verbose output
python tests/test_runner.py --verbose

# Run specific scenario
python tests/test_runner.py --scenario 1

# Run unit tests
python -m pytest tests/test_knowledge_updater.py
```

### Writing Tests

When adding new features:
1. Write test scenarios covering expected behavior
2. Include edge cases and error conditions
3. Test both positive and negative cases
4. Ensure tests are deterministic

### Test Scenarios

Add test scenarios to `tests/test-scenarios.md`:
- Clear input description
- Expected behavior
- Quality gates to check
- Pass/fail criteria

## Documentation Standards

### README.md

Keep the README up-to-date with:
- Installation instructions
- Quick start examples
- Key features
- Link to full documentation

### Code Comments

- Comment "why" not "what"
- Explain non-obvious logic
- Note any workarounds
- Reference issues or decisions

### API Documentation

For functions and classes:
```python
def calculate_relevance_score(entry: KnowledgeEntry) -> float:
    """Calculate relevance score for a knowledge entry.

    Combines recency and keyword matching to produce a score 0-1.

    Args:
        entry: The knowledge entry to score.

    Returns:
        A score between 0.0 and 1.0, where higher is more relevant.

    Raises:
        ValueError: If entry year is invalid.
    """
```

## Submitting Changes

### Pull Request Checklist

Before submitting, ensure:
- [ ] All tests pass
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated
- [ ] Commit messages are clear
- [ ] PR description explains the change

### Review Process

Maintainers will:
1. Review your changes
2. Provide feedback or request changes
3. Test your changes
4. Approve and merge when ready

### After Merge

- Your contribution will be credited
- You can update your local repository
- Watch for the next release

## Recognition

Contributors are recognized in:
- README.md acknowledgments
- Release notes for significant contributions
- CONTRIBUTORS.md file

## Getting Help

If you need help:
- Open an issue with your question
- Join our discussions (if available)
- Check existing issues and documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Plant Care Schedule! 🌿
