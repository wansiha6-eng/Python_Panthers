"""Regression tests for Wanisha's original roster and the transfer finder."""

import tempfile
import unittest
from pathlib import Path

import httpx

from dugout.api import create_app
from dugout.loader import DATA, load_players, load_team, load_teams
from dugout.models import League
from dugout.transfers import transfer_options


class PanthersTests(unittest.TestCase):
    def setUp(self):
        self.pool = load_players()
        self.team = load_team(DATA / "my_team.csv", self.pool)

    def test_original_eleven_unchanged(self):
        original = load_players(DATA / "original_xi.csv")
        self.assertEqual(len(original), 11)
        self.assertEqual(self.team.players, list(original.values()))
        self.assertEqual(self.team.owner, "Wanisha")
        self.assertEqual(self.team.team_name, "Python Panthers")
        self.assertEqual(self.team.count_by_franchise()["Karachi Kings"], 5)

    def test_practice_league(self):
        league = League("Dugout")
        for team in load_teams(DATA / "sample_teams.csv", self.pool):
            league.add_team(team)
        league.add_team(self.team)
        self.assertIs(league.find_team("Wanisha"), self.team)
        self.assertEqual(len(league.legal_teams()), 3)
        costs = [t.total_credits() for t in league.rank_teams()]
        self.assertEqual(costs, sorted(costs))

    def test_transfer_at_budget_without_mutating_team(self):
        before = self.team.to_dict()
        rows = transfer_options(self.team, "P079", self.pool)
        self.assertEqual(len(rows), 34)
        choices = {row["player_id"]: row for row in rows}
        self.assertEqual(choices["P066"]["credits_left"], 0.0)
        self.assertNotIn("P140", choices)
        self.assertTrue(all(self.pool[code].role == "BOWL" for code in choices))
        self.assertTrue(set(choices).isdisjoint(before["player_ids"]))
        self.assertEqual(self.team.to_dict(), before)

    def test_leadership_can_transfer(self):
        for captain in ("P012", "P027"):
            rows = transfer_options(self.team, captain, self.pool)
            self.assertTrue(rows)
            self.assertTrue(all(self.pool[r["player_id"]].role == "AR" for r in rows))
        self.assertEqual(self.team.captain.player_id, "P012")
        self.assertEqual(self.team.vice_captain.player_id, "P027")


class TransferApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_preview_never_registers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "teams.json"
            transport = httpx.ASGITransport(app=create_app(path))
            async with httpx.AsyncClient(
                transport=transport, base_url="http://local"
            ) as client:
                body = (await client.get("/builder-config")).json()["starter"]
                for code, status in [("P079", 200), ("P999", 404), ("P089", 400)]:
                    reply = await client.post("/transfers/" + code, json=body)
                    self.assertEqual(reply.status_code, status)
                    if status == 200:
                        self.assertEqual(len(reply.json()), 34)
                self.assertFalse(path.exists())
