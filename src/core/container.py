"""
Container Model
Represents a Distrobox container
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Container:
    """Data model for a Distrobox container"""
    
    name: str
    status: str  # "running", "stopped", "created", "exited"
    image: str
    id: Optional[str] = None
    
    def __str__(self) -> str:
        """String representation for display"""
        return f"{self.name} ({self.status})"
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "name": self.name,
            "status": self.status,
            "image": self.image,
            "id": self.id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Container':
        """Create Container from dictionary"""
        return cls(
            name=data.get("name", ""),
            status=data.get("status", "unknown"),
            image=data.get("image", ""),
            id=data.get("id")
        )
    
    def is_running(self) -> bool:
        """Check if container is running"""
        status_lower = self.status.lower()
        return "up" in status_lower or "running" in status_lower
    
    def is_stopped(self) -> bool:
        """Check if container is stopped"""
        status_lower = self.status.lower()
        return "stop" in status_lower or "exit" in status_lower or "created" in status_lower
