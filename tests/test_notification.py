"""Tests for notification routing system."""

from src.models import Issue, Severity, TeamConfig
from src.notification import NotificationRouter


def make_team():
    return TeamConfig(
        team_name="TestTeam",
        team_config="test.json",
        team_group="team-chat",
        team_high_bot="bot-token",
        team_parent_id="mgmt-channel",
    )


class TestNotificationRouter:
    def test_normal_routes_to_default_channel(self):
        router = NotificationRouter(default_channel="ops-alerts")
        issue = Issue(title="Minor", description="Low", severity=Severity.NORMAL)
        record = router.route(issue, make_team())
        assert record.tier == "normal"
        assert record.target.channel == "ops-alerts"

    def test_high_routes_to_team_group(self):
        router = NotificationRouter()
        issue = Issue(title="Elevated", description="High", severity=Severity.HIGH)
        record = router.route(issue, make_team())
        assert record.tier == "high"
        assert record.target.channel == "team-chat"
        assert record.target.bot_token == "bot-token"

    def test_ultra_high_routes_to_management(self):
        router = NotificationRouter()
        issue = Issue(title="Critical", description="Urgent", severity=Severity.ULTRA_HIGH)
        record = router.route(issue, make_team())
        assert record.tier == "ultra_high"
        assert record.target.channel == "mgmt-channel"
        assert "management" in record.target.mention_users

    def test_batch_routing(self):
        router = NotificationRouter()
        issues = [
            Issue(title="A", description="a", severity=Severity.NORMAL),
            Issue(title="B", description="b", severity=Severity.HIGH),
            Issue(title="C", description="c", severity=Severity.ULTRA_HIGH),
        ]
        records = router.route_batch(issues, make_team())
        assert len(records) == 3
        tiers = [r.tier for r in records]
        assert tiers == ["normal", "high", "ultra_high"]

    def test_disabled_router_does_not_send(self):
        router = NotificationRouter(enabled=False)
        issue = Issue(title="X", description="y", severity=Severity.NORMAL)
        router.route(issue, make_team())
        assert len(router.sent) == 0

    def test_enabled_router_tracks_sent(self):
        router = NotificationRouter(enabled=True)
        issue = Issue(title="X", description="y", severity=Severity.HIGH)
        router.route(issue, make_team())
        assert len(router.sent) == 1
