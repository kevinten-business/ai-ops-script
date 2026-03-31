"""Data models for the AI Ops Script system."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class Severity(Enum):
    """Issue severity levels for notification routing."""
    NORMAL = "normal"
    HIGH = "high"
    ULTRA_HIGH = "ultra_high"


@dataclass
class TeamConfig:
    """Configuration for a single team."""
    team_name: str
    team_config: str
    team_group: str
    team_high_bot: str = ""
    team_parent_id: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "TeamConfig":
        return cls(
            team_name=data["teamName"],
            team_config=data.get("teamConfig", ""),
            team_group=data.get("teamGroup", ""),
            team_high_bot=data.get("teamHighBot", ""),
            team_parent_id=data.get("teamParentId", ""),
        )


@dataclass
class Issue:
    """A detected issue with severity and context."""
    title: str
    description: str
    severity: Severity
    source: str = ""
    app_id: str = ""
    count: int = 1
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnalysisResult:
    """Result from LLM analysis."""
    root_cause: str
    impact_assessment: str
    recommendations: List[str]
    confidence_score: float = 0.0


@dataclass
class NotificationTarget:
    """Target for sending notifications."""
    channel: str
    bot_token: str = ""
    mention_users: List[str] = field(default_factory=list)


@dataclass
class ScriptResult:
    """Result from a script execution."""
    script_name: str
    success: bool
    issues: List[Issue] = field(default_factory=list)
    analysis: Optional[AnalysisResult] = None
    summary: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
