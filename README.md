# ⚒️ Anvil

**Open-source async coding agent** — delegate tasks, get pull requests.

Anvil is a self-hostable, model-agnostic coding agent that works asynchronously in isolated cloud sandboxes. Inspired by Google's Jules, built with BMAD methodology, powered by open-source tools.

## Features

- 🔄 **Async execution** — Fire tasks, get PRs when done
- 🐳 **Isolated sandboxes** — Each task runs in its own container
- 🔌 **Model-agnostic** — Claude, GPT-4, Gemini, Ollama
- 🐙 **GitHub native** — Issues → PRs, automatic updates
- 👁️ **Human-in-the-loop** — Approve plans before execution
- 📝 **Context-aware** — Reads AGENTS.md, understands your codebase
- 🏗️ **BMAD architecture** — Multi-agent workflows with specialized roles

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Anvil Core                           │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐        │
│  │ Analyst │  │   PM    │  │Architect│  │Developer│  ...   │
│  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘        │
│       └────────────┴────────────┴────────────┘              │
│                         │                                   │
│              ┌──────────▼──────────┐                       │
│              │   Task Orchestrator  │                       │
│              │     (LangGraph)      │                       │
│              └──────────┬──────────┘                       │
│                         │                                   │
│       ┌─────────────────┼─────────────────┐                │
│       ▼                 ▼                 ▼                │
│  ┌─────────┐      ┌─────────┐      ┌─────────┐            │
│  │ Sandbox │      │ Sandbox │      │ Sandbox │            │
│  │ (Modal) │      │(Daytona)│      │(Docker) │            │
│  └─────────┘      └─────────┘      └─────────┘            │
└─────────────────────────────────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
     ┌─────────┐    ┌─────────┐    ┌─────────┐
     │ GitHub  │    │  Slack  │    │ Linear  │
     └─────────┘    └─────────┘    └─────────┘
```

## Quick Start

```bash
# Clone the repo
git clone https://github.com/kaicoder03/anvil.git
cd anvil

# Install dependencies
pip install -e .

# Configure (API keys, sandbox provider)
cp .env.example .env
# Edit .env with your settings

# Run the server
anvil serve

# Or use CLI
anvil task "Add unit tests for auth module" --repo owner/repo
```

## Configuration

```yaml
# anvil.yaml
llm:
  provider: anthropic  # anthropic, openai, google, ollama
  model: claude-sonnet-4-20250514

sandbox:
  provider: docker  # docker, modal, daytona, runloop
  timeout: 3600

github:
  auto_pr: true
  draft: true

agents:
  - analyst
  - pm
  - architect
  - developer
  - reviewer
```

## BMAD Agents

Anvil uses the [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) — specialized agents that collaborate:

| Agent | Role |
|-------|------|
| **Analyst** | Understands requirements, gathers context |
| **PM** | Creates execution plan, manages scope |
| **Architect** | Designs solution, picks patterns |
| **Developer** | Writes code, runs tests |
| **Reviewer** | Reviews changes, suggests improvements |

Each agent is defined as markdown with embedded YAML — easy to customize.

## Integrations

- **GitHub** — Trigger from issues, auto-open PRs
- **Slack** — Chat interface, status updates
- **Linear** — Track tasks, sync status
- **CLI** — Local development and automation

## Tech Stack

- **[LangGraph](https://github.com/langchain-ai/langgraph)** — Stateful agent orchestration
- **[Deep Agents](https://github.com/langchain-ai/deepagents)** — Composable agent framework
- **[Modal](https://modal.com)** / **[Daytona](https://daytona.io)** — Cloud sandboxes
- **[LiteLLM](https://github.com/BerriAI/litellm)** — Unified LLM interface

## Roadmap

- [x] Core agent loop
- [x] Docker sandbox provider
- [x] GitHub integration
- [ ] Modal sandbox provider
- [ ] Slack bot
- [ ] Linear integration
- [ ] Web UI
- [ ] Multi-repo support
- [ ] Team workflows

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License — see [LICENSE](LICENSE) for details.

---

Built with ⚒️ by the community. Inspired by [Jules](https://jules.google), [Open SWE](https://github.com/langchain-ai/open-swe), and [OpenHands](https://github.com/OpenHands/OpenHands).
