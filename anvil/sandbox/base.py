"""Base sandbox interface for Anvil."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class ExecuteResult:
    """Result of executing a command in a sandbox."""
    stdout: str
    stderr: str
    exit_code: int
    
    @property
    def success(self) -> bool:
        return self.exit_code == 0


class Sandbox(ABC):
    """Abstract base class for sandbox providers."""
    
    @abstractmethod
    async def initialize(self) -> None:
        """Initialize the sandbox provider."""
        pass
    
    @abstractmethod
    async def create(self, repo: str) -> str:
        """
        Create a new sandbox for a repository.
        
        Args:
            repo: Repository in owner/repo format
            
        Returns:
            Sandbox ID
        """
        pass
    
    @abstractmethod
    async def destroy(self, sandbox_id: str) -> None:
        """
        Destroy a sandbox.
        
        Args:
            sandbox_id: ID of the sandbox to destroy
        """
        pass
    
    @abstractmethod
    async def execute(self, sandbox_id: str, command: str, timeout: int = 300) -> ExecuteResult:
        """
        Execute a command in a sandbox.
        
        Args:
            sandbox_id: ID of the sandbox
            command: Command to execute
            timeout: Timeout in seconds
            
        Returns:
            ExecuteResult with stdout, stderr, and exit code
        """
        pass
    
    @abstractmethod
    async def read_file(self, sandbox_id: str, path: str) -> str:
        """
        Read a file from the sandbox.
        
        Args:
            sandbox_id: ID of the sandbox
            path: Path to the file
            
        Returns:
            File contents
        """
        pass
    
    @abstractmethod
    async def write_file(self, sandbox_id: str, path: str, content: str) -> None:
        """
        Write a file to the sandbox.
        
        Args:
            sandbox_id: ID of the sandbox
            path: Path to the file
            content: Content to write
        """
        pass
    
    @abstractmethod
    async def list_files(self, sandbox_id: str, path: str = ".") -> list[str]:
        """
        List files in a directory.
        
        Args:
            sandbox_id: ID of the sandbox
            path: Directory path
            
        Returns:
            List of file paths
        """
        pass
