"""Tiered notification routing system."""

import logging
from typing import Any, Dict, List

from src.models import Issue, NotificationTarget, Severity, TeamConfig

logger = logging.getLogger(__name__)


class NotificationRecord:
    """Record of a sent notification."""

    def __init__(self, target: NotificationTarget, issue: Issue, tier: str):
        self.target = target
        self.issue = issue
        self.tier = tier


class NotificationRouter:
    """Routes notifications based on issue severity.

    - NORMAL: notify app owner directly
    - HIGH: notify team group chat
    - ULTRA_HIGH: escalate to management
    """

    def __init__(self, enabled: bool = True, default_channel: str = "ops-alerts"):
        self.enabled = enabled
        self.default_channel = default_channel
        self.sent: List[NotificationRecord] = []

    def route(self, issue: Issue, team_config: TeamConfig) -> NotificationRecord:
        """Route a notification based on issue severity."""
        if issue.severity == Severity.ULTRA_HIGH:
            return self._notify_ultra_high(issue, team_config)
        elif issue.severity == Severity.HIGH:
            return self._notify_high(issue, team_config)
        else:
            return self._notify_normal(issue, team_config)

    def route_batch(self, issues: List[Issue], team_config: TeamConfig) -> List[NotificationRecord]:
        """Route multiple issues for a team."""
        return [self.route(issue, team_config) for issue in issues]

    def _notify_normal(self, issue: Issue, team_config: TeamConfig) -> NotificationRecord:
        """Normal: notify app owner via default channel."""
        target = NotificationTarget(channel=self.default_channel)
        record = NotificationRecord(target=target, issue=issue, tier="normal")
        self._send(record)
        return record

    def _notify_high(self, issue: Issue, team_config: TeamConfig) -> NotificationRecord:
        """High: notify team group chat."""
        target = NotificationTarget(
            channel=team_config.team_group,
            bot_token=team_config.team_high_bot,
        )
        record = NotificationRecord(target=target, issue=issue, tier="high")
        self._send(record)
        return record

    def _notify_ultra_high(self, issue: Issue, team_config: TeamConfig) -> NotificationRecord:
        """Ultra high: escalate to management via parent channel."""
        target = NotificationTarget(
            channel=team_config.team_parent_id or team_config.team_group,
            bot_token=team_config.team_high_bot,
            mention_users=["management"],
        )
        record = NotificationRecord(target=target, issue=issue, tier="ultra_high")
        self._send(record)
        return record

    def _send(self, record: NotificationRecord) -> None:
        """Send the notification (logs in this implementation)."""
        if not self.enabled:
            logger.debug("Notifications disabled, skipping: %s", record.issue.title)
            return
        self.sent.append(record)
        logger.info(
            "[%s] Notification sent to %s: %s",
            record.tier.upper(), record.target.channel, record.issue.title,
        )
