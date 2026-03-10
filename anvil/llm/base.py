"""Base LLM provider interface for Anvil."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class Message:
    """A chat message."""
    role: str  # system, user, assistant
    content: str
    tool_calls: Optional[list[dict]] = None
    tool_call_id: Optional[str] = None


@dataclass
class ChatResponse:
    """Response from an LLM chat completion."""
    content: str
    tool_calls: Optional[list[dict]] = None
    usage: Optional[dict] = None
    
    @property
    def has_tool_calls(self) -> bool:
        return bool(self.tool_calls)


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, model: str):
        self.model = model
    
    @abstractmethod
    async def chat(
        self,
        messages: list[dict],
        tools: Optional[list[dict]] = None,
        tool_choice: Optional[str] = None,
    ) -> ChatResponse:
        """
        Send a chat completion request.
        
        Args:
            messages: List of messages
            tools: Optional list of tool definitions
            tool_choice: Optional tool choice strategy
            
        Returns:
            ChatResponse with content and optional tool calls
        """
        pass
    
    @abstractmethod
    async def stream_chat(
        self,
        messages: list[dict],
        tools: Optional[list[dict]] = None,
    ):
        """
        Stream a chat completion response.
        
        Args:
            messages: List of messages
            tools: Optional list of tool definitions
            
        Yields:
            Chunks of the response
        """
        pass
