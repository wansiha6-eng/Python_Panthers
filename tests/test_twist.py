import random
import unittest

from dugout.loader import load_players
from dugout.models import FantasyTeam
from dugout.rules import MAX_CREDITS, MAX_FROM_ONE_FRANCHISE, ROLE_LIMITS, TEAM_SIZE
from dugout.twist import best_legal_xi


class AutoPickTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = load_players()
        # Deterministic sample points stand in for points supplied by an API client.
        cls.points = {
            player_id: float(150 - int(player_id[1:]))
            for player_id in cls.pool
        }

    def test_auto_pick_returns_a_legal_xi(self):
        result = best_legal_xi(self.pool, self.points)
        team = FantasyTeam("Test XI", "Tester")
        for player_id in result["player_ids"]:
            team.add_player(self.pool[player_id])
        team.set_captain(self.pool[result["captain"]], self.pool[result["vice_captain"]])
        team.validate()
        self.assertEqual(len(result["players"]), TEAM_SIZE)
        self.assertLessEqual(result["credits_used"], MAX_CREDITS)
        self.assertEqual(len(set(result["player_ids"])), TEAM_SIZE)
        self.assertTrue(all(ROLE_LIMITS[r][0] <= team.count_by_role()[r] <= ROLE_LIMITS[r][1] for r in ROLE_LIMITS))
        self.assertLessEqual(max(team.count_by_franchise().values()), MAX_FROM_ONE_FRANCHISE)

    def test_auto_pick_beats_a_seeded_random_legal_xi(self):
        result = best_legal_xi(self.pool, self.points)
        rng = random.Random(15)
        players = list(self.pool.values())
        random_team = None
        for _ in range(10000):
            sample = rng.sample(players, TEAM_SIZE)
            trial = FantasyTeam("Random XI", "Random")
            trial.players = sample
            trial.set_captain(sample[0], sample[1])
            if not trial.check_rules():
                random_team = trial
                break
        self.assertIsNotNone(random_team, "Could not sample a legal random XI")
        random_points = sum(self.points[p.player_id] for p in random_team.players)
        self.assertGreater(result["expected_points"], random_points)


if __name__ == "__main__":
    unittest.main()

class AutoPickApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_auto_pick_is_visible_in_api_reply(self):
        import httpx
        from dugout.api import create_app

        client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=create_app()),
            base_url="http://test",
        )
        async with client:
            points = {f"P{i:03d}": float(150 - i) for i in range(1, 143)}
            response = await client.post("/teams/suggest", json={"points": points})
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(len(body["players"]), 11)
        self.assertLessEqual(body["credits_used"], 100)
        self.assertIn("expected_points", body)
