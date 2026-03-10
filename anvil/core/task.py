"""Task management for Anvil."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional
import uuid


class TaskStatus(Enum):
    """Status of an Anvil task."""
    PENDING = "pending"
    ANALYZING = "analyzing"
    PLANNING = "planning"
    DESIGNING = "designing"
    IMPLEMENTING = "implementing"
    REVIEWING = "reviewing"
    AWAITING_APPROVAL = "awaiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Task:
    """Represents a coding task in Anvil."""
    
    description: str
    repo: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: TaskStatus = TaskStatus.PENDING
    branch: Optional[str] = None
    pr_url: Optional[str] = None
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Agent outputs
    analysis_brief: Optional[dict] = None
    execution_plan: Optional[dict] = None
    technical_design: Optional[dict] = None
    code_changes: Optional[list] = None
    review_result: Optional[dict] = None
    
    # Sandbox info
    sandbox_id: Optional[str] = None
    sandbox_provider: Optional[str] = None
    
    # Error tracking
    error: Optional[str] = None
    retries: int = 0
    
    def to_dict(self) -> dict:
        """Convert task to dictionary."""
        return {
            "id": self.id,
            "description": self.description,
            "repo": self.repo,
            "status": self.status.value,
            "branch": self.branch,
            "pr_url": self.pr_url,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "error": self.error,
        }
    
    def update_status(self, status: TaskStatus) -> None:
        """Update task status with timestamp tracking."""
        self.status = status
        if status == TaskStatus.ANALYZING and not self.started_at:
            self.started_at = datetime.utcnow()
        elif status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED):
            self.completed_at = datetime.utcnow()
