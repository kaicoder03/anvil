# AGENTS.md

This file provides context for AI coding agents working on this repository.

## Project Overview

Anvil is an open-source async coding agent that delegates coding tasks and returns pull requests. It's inspired by Google's Jules and built with BMAD methodology.

## Architecture

- **Multi-agent workflow**: Analyst → PM → Architect → Developer → Reviewer
- **Isolated sandboxes**: Each task runs in its own Docker/Modal container
- **Model-agnostic**: Supports Claude, GPT-4, Gemini, Ollama
- **GitHub-native**: Creates PRs automatically

## Key Files

- `anvil/core/orchestrator.py` — Main orchestration logic
- `anvil/core/agent.py` — Agent loading and management
- `anvil/core/task.py` — Task state machine
- `anvil/sandbox/` — Sandbox providers (Docker, Modal)
- `anvil/llm/` — LLM providers (Anthropic, OpenAI)
- `agents/` — BMAD agent definitions in markdown

## Conventions

- Python 3.11+
- Async/await for all I/O
- Type hints required
- Docstrings for public functions
- Tests in `tests/` mirroring source structure

## Testing

```bash
pytest                    # Run all tests
pytest -v                 # Verbose
pytest tests/test_x.py    # Specific file
```

## Common Tasks

- **Add new LLM provider**: Implement `LLMProvider` in `anvil/llm/`
- **Add new sandbox**: Implement `Sandbox` in `anvil/sandbox/`
- **Add new agent**: Create markdown in `agents/`, add to `AgentRole` enum
