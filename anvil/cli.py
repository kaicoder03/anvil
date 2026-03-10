"""Anvil CLI - Command line interface for the async coding agent."""

import asyncio
import click
from pathlib import Path

from anvil import __version__
from anvil.core.orchestrator import Orchestrator, OrchestratorConfig
from anvil.core.task import TaskStatus


@click.group()
@click.version_option(version=__version__)
def cli():
    """Anvil - Open-source async coding agent."""
    pass


@cli.command()
@click.argument("description")
@click.option("--repo", "-r", required=True, help="Repository in owner/repo format")
@click.option("--auto-approve", is_flag=True, help="Skip human approval step")
@click.option("--provider", default="anthropic", help="LLM provider (anthropic, openai)")
@click.option("--model", default="claude-sonnet-4-20250514", help="Model to use")
@click.option("--sandbox", default="docker", help="Sandbox provider (docker, modal)")
def task(description: str, repo: str, auto_approve: bool, provider: str, model: str, sandbox: str):
    """
    Create and run a coding task.
    
    Example:
        anvil task "Add unit tests for auth module" --repo owner/repo
    """
    config = OrchestratorConfig(
        llm_provider=provider,
        llm_model=model,
        sandbox_provider=sandbox,
        auto_approve=auto_approve,
    )
    
    async def run():
        orchestrator = Orchestrator(config)
        await orchestrator.initialize()
        
        click.echo(f"Creating task: {description}")
        task = await orchestrator.create_task(description, repo)
        click.echo(f"Task ID: {task.id}")
        
        click.echo("Running task through agents...")
        task = await orchestrator.run_task(task.id)
        
        if task.status == TaskStatus.COMPLETED:
            click.echo(click.style("✅ Task completed!", fg="green"))
            if task.pr_url:
                click.echo(f"PR: {task.pr_url}")
        else:
            click.echo(click.style(f"❌ Task failed: {task.error}", fg="red"))
    
    asyncio.run(run())


@cli.command()
@click.option("--host", default="0.0.0.0", help="Host to bind to")
@click.option("--port", default=8080, help="Port to bind to")
def serve(host: str, port: int):
    """Start the Anvil server."""
    click.echo(f"Starting Anvil server on {host}:{port}")
    # TODO: Implement server with FastAPI
    click.echo("Server not yet implemented")


@cli.command()
@click.argument("task_id")
def status(task_id: str):
    """Check the status of a task."""
    click.echo(f"Checking status of task {task_id}")
    # TODO: Implement status check
    click.echo("Status check not yet implemented")


@cli.command()
def agents():
    """List available agents."""
    from anvil.core.agent import load_agents, AgentRole
    
    agents_dir = Path("agents")
    if not agents_dir.exists():
        click.echo("No agents directory found")
        return
    
    loaded = load_agents(agents_dir)
    
    click.echo("Available agents:")
    for role in AgentRole:
        if role in loaded:
            agent = loaded[role]
            click.echo(f"  • {agent.name} ({role.value}) - {len(agent.tools)} tools")
        else:
            click.echo(f"  • {role.value} - NOT FOUND")


def main():
    cli()


if __name__ == "__main__":
    main()
