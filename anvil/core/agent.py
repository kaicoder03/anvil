"""Agent definitions for Anvil."""

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Optional
import yaml


class AgentRole(Enum):
    """Roles for Anvil agents."""
    ANALYST = "analyst"
    PM = "pm"
    ARCHITECT = "architect"
    DEVELOPER = "developer"
    REVIEWER = "reviewer"


@dataclass
class Agent:
    """An Anvil agent with a specific role."""
    
    role: AgentRole
    name: str
    system_prompt: str
    tools: list[str] = field(default_factory=list)
    priority: int = 0
    
    @classmethod
    def from_markdown(cls, path: Path) -> "Agent":
        """Load agent definition from a markdown file with embedded YAML."""
        content = path.read_text()
        
        # Extract role from filename
        role_name = path.stem
        role = AgentRole(role_name)
        
        # Extract YAML config from ```yaml blocks
        config = {}
        in_yaml = False
        yaml_content = []
        
        for line in content.split("\n"):
            if line.strip() == "```yaml":
                in_yaml = True
                continue
            elif line.strip() == "```" and in_yaml:
                in_yaml = False
                try:
                    parsed = yaml.safe_load("\n".join(yaml_content))
                    if parsed and "agent" in parsed:
                        config = parsed["agent"]
                        break
                except yaml.YAMLError:
                    pass
                yaml_content = []
                continue
            elif in_yaml:
                yaml_content.append(line)
        
        return cls(
            role=role,
            name=config.get("name", role_name),
            system_prompt=content,
            tools=config.get("tools", []),
            priority=config.get("priority", 0),
        )
    
    def get_system_prompt(self, context: Optional[dict] = None) -> str:
        """Get the system prompt, optionally with context injection."""
        prompt = self.system_prompt
        
        if context:
            # Inject context variables
            for key, value in context.items():
                prompt = prompt.replace(f"{{{{ {key} }}}}", str(value))
        
        return prompt


def load_agents(agents_dir: Path) -> dict[AgentRole, Agent]:
    """Load all agents from a directory."""
    agents = {}
    
    for path in agents_dir.glob("*.md"):
        try:
            agent = Agent.from_markdown(path)
            agents[agent.role] = agent
        except (ValueError, KeyError) as e:
            print(f"Warning: Could not load agent from {path}: {e}")
    
    return agents
