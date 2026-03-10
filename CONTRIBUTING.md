# Contributing to Anvil

Thanks for your interest in contributing to Anvil! 🎉

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/anvil.git
   cd anvil
   ```

3. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # or `.venv\Scripts\activate` on Windows
   ```

4. Install dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

5. Create a branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development

### Running Tests

```bash
pytest
```

### Code Style

We use `ruff` for linting and `black` for formatting:

```bash
# Format
black anvil tests

# Lint
ruff check anvil tests

# Type check
mypy anvil
```

### Project Structure

```
anvil/
├── agents/           # BMAD agent definitions (markdown)
├── anvil/
│   ├── core/         # Core orchestration logic
│   ├── sandbox/      # Sandbox providers (Docker, Modal, etc.)
│   ├── llm/          # LLM providers (Anthropic, OpenAI, etc.)
│   └── cli.py        # Command-line interface
├── tests/            # Test suite
└── docs/             # Documentation
```

## Pull Request Process

1. Ensure tests pass
2. Update documentation if needed
3. Follow commit message conventions:
   - `feat:` for new features
   - `fix:` for bug fixes
   - `docs:` for documentation
   - `refactor:` for refactoring
   - `test:` for tests

4. Open a PR with a clear description

## Adding New Agents

Agents are defined as markdown files in `agents/`. To add a new agent:

1. Create `agents/your_agent.md`
2. Include YAML config block:
   ```yaml
   agent:
     name: your_agent
     role: your_role
     tools:
       - tool_name
   ```
3. Add the role to `AgentRole` enum in `anvil/core/agent.py`

## Adding Sandbox Providers

1. Create `anvil/sandbox/your_provider.py`
2. Implement the `Sandbox` interface from `anvil/sandbox/base.py`
3. Add provider to `Orchestrator.initialize()`

## Questions?

Open an issue or start a discussion!
