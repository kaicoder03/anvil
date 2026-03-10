"""Task orchestration for Anvil using LangGraph."""

import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from anvil.core.agent import Agent, AgentRole, load_agents
from anvil.core.task import Task, TaskStatus
from anvil.sandbox.base import Sandbox
from anvil.llm.base import LLMProvider


@dataclass
class OrchestratorConfig:
    """Configuration for the Anvil orchestrator."""
    agents_dir: Path = Path("agents")
    sandbox_provider: str = "docker"
    llm_provider: str = "anthropic"
    llm_model: str = "claude-sonnet-4-20250514"
    auto_approve: bool = False
    max_retries: int = 3
    timeout: int = 3600  # 1 hour


class Orchestrator:
    """
    Orchestrates the Anvil workflow across multiple agents.
    
    Flow: Analyst -> PM -> (approval) -> Architect -> Developer -> Reviewer -> PR
    """
    
    def __init__(self, config: Optional[OrchestratorConfig] = None):
        self.config = config or OrchestratorConfig()
        self.agents = load_agents(self.config.agents_dir)
        self.tasks: dict[str, Task] = {}
        self._sandbox: Optional[Sandbox] = None
        self._llm: Optional[LLMProvider] = None
    
    async def initialize(self) -> None:
        """Initialize sandbox and LLM providers."""
        # Import providers dynamically based on config
        if self.config.sandbox_provider == "docker":
            from anvil.sandbox.docker import DockerSandbox
            self._sandbox = DockerSandbox()
        elif self.config.sandbox_provider == "modal":
            from anvil.sandbox.modal import ModalSandbox
            self._sandbox = ModalSandbox()
        else:
            raise ValueError(f"Unknown sandbox provider: {self.config.sandbox_provider}")
        
        if self.config.llm_provider == "anthropic":
            from anvil.llm.anthropic import AnthropicProvider
            self._llm = AnthropicProvider(model=self.config.llm_model)
        elif self.config.llm_provider == "openai":
            from anvil.llm.openai import OpenAIProvider
            self._llm = OpenAIProvider(model=self.config.llm_model)
        else:
            raise ValueError(f"Unknown LLM provider: {self.config.llm_provider}")
        
        await self._sandbox.initialize()
    
    async def create_task(self, description: str, repo: str) -> Task:
        """Create a new coding task."""
        task = Task(description=description, repo=repo)
        self.tasks[task.id] = task
        return task
    
    async def run_task(self, task_id: str) -> Task:
        """
        Run a task through the full Anvil workflow.
        
        Workflow:
        1. Analyst: Gather context and understand requirements
        2. PM: Create execution plan
        3. (Human approval if not auto_approve)
        4. Architect: Design technical solution
        5. Developer: Implement changes
        6. Reviewer: Review and approve
        7. Create PR
        """
        task = self.tasks.get(task_id)
        if not task:
            raise ValueError(f"Task not found: {task_id}")
        
        try:
            # Create sandbox for this task
            sandbox_id = await self._sandbox.create(task.repo)
            task.sandbox_id = sandbox_id
            task.sandbox_provider = self.config.sandbox_provider
            
            # Run through agents
            task = await self._run_analyst(task)
            task = await self._run_pm(task)
            
            if not self.config.auto_approve:
                task.update_status(TaskStatus.AWAITING_APPROVAL)
                # In real implementation, wait for human approval
                # For now, auto-continue
            
            task = await self._run_architect(task)
            task = await self._run_developer(task)
            task = await self._run_reviewer(task)
            
            # Create PR if approved
            if task.review_result and task.review_result.get("approved"):
                task = await self._create_pr(task)
            
            task.update_status(TaskStatus.COMPLETED)
            
        except Exception as e:
            task.error = str(e)
            task.update_status(TaskStatus.FAILED)
            raise
        
        finally:
            # Cleanup sandbox
            if task.sandbox_id:
                await self._sandbox.destroy(task.sandbox_id)
        
        return task
    
    async def _run_agent(self, agent: Agent, task: Task, context: dict) -> dict:
        """Run a single agent and return its output."""
        prompt = agent.get_system_prompt(context)
        
        # Build messages for LLM
        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": f"Task: {task.description}\n\nContext:\n{context}"},
        ]
        
        # Get available tools for this agent
        tools = self._get_tools_for_agent(agent)
        
        # Run the agent loop
        response = await self._llm.chat(messages, tools=tools)
        
        return response
    
    async def _run_analyst(self, task: Task) -> Task:
        """Run the Analyst agent."""
        task.update_status(TaskStatus.ANALYZING)
        
        agent = self.agents.get(AgentRole.ANALYST)
        if not agent:
            raise ValueError("Analyst agent not found")
        
        context = {
            "repo": task.repo,
            "sandbox_id": task.sandbox_id,
        }
        
        result = await self._run_agent(agent, task, context)
        task.analysis_brief = result
        
        return task
    
    async def _run_pm(self, task: Task) -> Task:
        """Run the PM agent."""
        task.update_status(TaskStatus.PLANNING)
        
        agent = self.agents.get(AgentRole.PM)
        if not agent:
            raise ValueError("PM agent not found")
        
        context = {
            "analysis_brief": task.analysis_brief,
        }
        
        result = await self._run_agent(agent, task, context)
        task.execution_plan = result
        
        return task
    
    async def _run_architect(self, task: Task) -> Task:
        """Run the Architect agent."""
        task.update_status(TaskStatus.DESIGNING)
        
        agent = self.agents.get(AgentRole.ARCHITECT)
        if not agent:
            raise ValueError("Architect agent not found")
        
        context = {
            "analysis_brief": task.analysis_brief,
            "execution_plan": task.execution_plan,
        }
        
        result = await self._run_agent(agent, task, context)
        task.technical_design = result
        
        return task
    
    async def _run_developer(self, task: Task) -> Task:
        """Run the Developer agent."""
        task.update_status(TaskStatus.IMPLEMENTING)
        
        agent = self.agents.get(AgentRole.DEVELOPER)
        if not agent:
            raise ValueError("Developer agent not found")
        
        context = {
            "technical_design": task.technical_design,
            "execution_plan": task.execution_plan,
            "sandbox_id": task.sandbox_id,
        }
        
        result = await self._run_agent(agent, task, context)
        task.code_changes = result.get("changes", [])
        
        return task
    
    async def _run_reviewer(self, task: Task) -> Task:
        """Run the Reviewer agent."""
        task.update_status(TaskStatus.REVIEWING)
        
        agent = self.agents.get(AgentRole.REVIEWER)
        if not agent:
            raise ValueError("Reviewer agent not found")
        
        context = {
            "code_changes": task.code_changes,
            "technical_design": task.technical_design,
            "execution_plan": task.execution_plan,
        }
        
        result = await self._run_agent(agent, task, context)
        task.review_result = result
        
        return task
    
    async def _create_pr(self, task: Task) -> Task:
        """Create a pull request for the completed task."""
        # Implementation would use GitHub API
        # For now, just set branch name
        task.branch = f"anvil/{task.id[:8]}"
        task.pr_url = f"https://github.com/{task.repo}/pull/new/{task.branch}"
        
        return task
    
    def _get_tools_for_agent(self, agent: Agent) -> list[dict]:
        """Get tool definitions for an agent."""
        # Map tool names to actual tool implementations
        tool_registry = {
            "read_file": {
                "name": "read_file",
                "description": "Read the contents of a file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to the file"}
                    },
                    "required": ["path"]
                }
            },
            "write_file": {
                "name": "write_file",
                "description": "Write content to a file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to the file"},
                        "content": {"type": "string", "description": "Content to write"}
                    },
                    "required": ["path", "content"]
                }
            },
            "execute": {
                "name": "execute",
                "description": "Execute a shell command",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {"type": "string", "description": "Command to execute"}
                    },
                    "required": ["command"]
                }
            },
            "glob": {
                "name": "glob",
                "description": "Find files matching a pattern",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "pattern": {"type": "string", "description": "Glob pattern"}
                    },
                    "required": ["pattern"]
                }
            },
            "grep": {
                "name": "grep",
                "description": "Search for text in files",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "pattern": {"type": "string", "description": "Search pattern"},
                        "path": {"type": "string", "description": "Path to search in"}
                    },
                    "required": ["pattern"]
                }
            },
        }
        
        return [tool_registry[name] for name in agent.tools if name in tool_registry]
    
    async def get_task(self, task_id: str) -> Optional[Task]:
        """Get a task by ID."""
        return self.tasks.get(task_id)
    
    async def list_tasks(self) -> list[Task]:
        """List all tasks."""
        return list(self.tasks.values())
