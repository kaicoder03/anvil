"""Docker sandbox provider for Anvil."""

import asyncio
import os
import uuid
from typing import Optional

from anvil.sandbox.base import Sandbox, ExecuteResult


class DockerSandbox(Sandbox):
    """
    Docker-based sandbox provider.
    
    Creates isolated containers for each task with the repository cloned.
    """
    
    def __init__(self, image: str = "anvil-sandbox:latest"):
        self.image = image
        self.containers: dict[str, str] = {}  # sandbox_id -> container_id
    
    async def initialize(self) -> None:
        """Verify Docker is available and build sandbox image if needed."""
        result = await self._run_docker("version")
        if result.exit_code != 0:
            raise RuntimeError("Docker is not available")
        
        # Check if sandbox image exists, if not build it
        result = await self._run_docker(f"images -q {self.image}")
        if not result.stdout.strip():
            await self._build_sandbox_image()
    
    async def _build_sandbox_image(self) -> None:
        """Build the sandbox Docker image."""
        dockerfile = """
FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    git \\
    curl \\
    build-essential \\
    && rm -rf /var/lib/apt/lists/*

# Install common dev tools
RUN pip install --no-cache-dir \\
    pytest \\
    black \\
    ruff \\
    mypy

# Set up workspace
WORKDIR /workspace

# Keep container running
CMD ["tail", "-f", "/dev/null"]
"""
        # Write Dockerfile and build
        dockerfile_path = "/tmp/anvil-dockerfile"
        with open(dockerfile_path, "w") as f:
            f.write(dockerfile)
        
        result = await self._run_docker(f"build -t {self.image} -f {dockerfile_path} /tmp")
        if result.exit_code != 0:
            raise RuntimeError(f"Failed to build sandbox image: {result.stderr}")
    
    async def create(self, repo: str) -> str:
        """Create a new sandbox with the repository cloned."""
        sandbox_id = str(uuid.uuid4())
        container_name = f"anvil-{sandbox_id[:8]}"
        
        # Create and start container
        result = await self._run_docker(
            f"run -d --name {container_name} "
            f"--memory=4g --cpus=2 "
            f"-v /var/run/docker.sock:/var/run/docker.sock "
            f"{self.image}"
        )
        
        if result.exit_code != 0:
            raise RuntimeError(f"Failed to create container: {result.stderr}")
        
        container_id = result.stdout.strip()
        self.containers[sandbox_id] = container_id
        
        # Clone the repository
        github_token = os.environ.get("GITHUB_TOKEN", "")
        clone_url = f"https://{github_token}@github.com/{repo}.git" if github_token else f"https://github.com/{repo}.git"
        
        result = await self.execute(sandbox_id, f"git clone {clone_url} /workspace/repo")
        if result.exit_code != 0:
            await self.destroy(sandbox_id)
            raise RuntimeError(f"Failed to clone repository: {result.stderr}")
        
        # Set working directory
        await self.execute(sandbox_id, "cd /workspace/repo")
        
        return sandbox_id
    
    async def destroy(self, sandbox_id: str) -> None:
        """Stop and remove the container."""
        container_id = self.containers.get(sandbox_id)
        if not container_id:
            return
        
        await self._run_docker(f"stop {container_id}")
        await self._run_docker(f"rm {container_id}")
        del self.containers[sandbox_id]
    
    async def execute(self, sandbox_id: str, command: str, timeout: int = 300) -> ExecuteResult:
        """Execute a command in the container."""
        container_id = self.containers.get(sandbox_id)
        if not container_id:
            raise ValueError(f"Sandbox not found: {sandbox_id}")
        
        result = await self._run_docker(
            f"exec {container_id} /bin/bash -c '{command}'",
            timeout=timeout
        )
        
        return result
    
    async def read_file(self, sandbox_id: str, path: str) -> str:
        """Read a file from the container."""
        result = await self.execute(sandbox_id, f"cat /workspace/repo/{path}")
        if result.exit_code != 0:
            raise FileNotFoundError(f"File not found: {path}")
        return result.stdout
    
    async def write_file(self, sandbox_id: str, path: str, content: str) -> None:
        """Write a file to the container."""
        # Escape content for shell
        escaped = content.replace("'", "'\\''")
        result = await self.execute(sandbox_id, f"cat > /workspace/repo/{path} << 'ANVIL_EOF'\n{content}\nANVIL_EOF")
        if result.exit_code != 0:
            raise IOError(f"Failed to write file: {result.stderr}")
    
    async def list_files(self, sandbox_id: str, path: str = ".") -> list[str]:
        """List files in a directory."""
        result = await self.execute(sandbox_id, f"find /workspace/repo/{path} -type f")
        if result.exit_code != 0:
            return []
        return [line.replace("/workspace/repo/", "") for line in result.stdout.strip().split("\n") if line]
    
    async def _run_docker(self, args: str, timeout: int = 60) -> ExecuteResult:
        """Run a docker command."""
        try:
            proc = await asyncio.create_subprocess_shell(
                f"docker {args}",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
            
            return ExecuteResult(
                stdout=stdout.decode(),
                stderr=stderr.decode(),
                exit_code=proc.returncode or 0,
            )
        except asyncio.TimeoutError:
            return ExecuteResult(stdout="", stderr="Timeout", exit_code=124)
