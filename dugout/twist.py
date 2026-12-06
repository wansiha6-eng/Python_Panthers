"""Auto-pick a legal fantasy XI using supplied player points per credit.

Points are supplied by the caller because this project does not define an
official fantasy scoring formula. The selector does not invent one.
"""

from __future__ import annotations

from collections import Counter

from .models import FantasyTeam, Pool
from .rules import (
    MAX_CREDITS,
    MAX_FROM_ONE_FRANCHISE,
    ROLE_LIMITS,
    TEAM_SIZE,
)


def best_legal_xi(
    pool: Pool,
    points_by_player: dict[str, float],
    *,
    team_name: str = "Auto-picked XI",
    owner: str = "Dugout Auto-pick",
) -> dict:
    """Return a legal XI ranked greedily by points per credit.

    The algorithm first satisfies each role's minimum, then fills remaining
    slots with the best affordable candidates without breaking any limit.
    """
    if not pool:
        raise ValueError("Player pool is empty")

    def points(player_id: str) -> float:
        value = float(points_by_player.get(player_id, 0.0))
        if value < 0:
            raise ValueError(f"Points cannot be negative: {player_id}")
        return value

    ranked = sorted(
        pool.values(),
        key=lambda player: (
            -(points(player.player_id) / player.credits),
            -points(player.player_id),
            player.player_id,
        ),
    )

    selected = []
    roles = Counter()
    franchises = Counter()
    credits_used = 0.0

    def can_add(player) -> bool:
        return (
            player not in selected
            and roles[player.role] < ROLE_LIMITS[player.role][1]
            and franchises[player.franchise] < MAX_FROM_ONE_FRANCHISE
            and credits_used + player.credits <= MAX_CREDITS + 1e-9
        )

    # Meet the minimum required number for every role first.
    for role, (minimum, _maximum) in ROLE_LIMITS.items():
        while roles[role] < minimum:
            candidate = next(
                (p for p in ranked if p.role == role and can_add(p)), None
            )
            if candidate is None:
                raise ValueError(f"Cannot satisfy the minimum {role} requirement")
            selected.append(candidate)
            roles[role] += 1
            franchises[candidate.franchise] += 1
            credits_used += candidate.credits

    # Fill the remaining slots by the same points-per-credit ranking.
    while len(selected) < TEAM_SIZE:
        candidate = next((p for p in ranked if can_add(p)), None)
        if candidate is None:
            raise ValueError("Could not build an XI within the selection rules")
        selected.append(candidate)
        roles[candidate.role] += 1
        franchises[candidate.franchise] += 1
        credits_used += candidate.credits

    ordered_by_points = sorted(
        selected, key=lambda p: (-points(p.player_id), p.player_id)
    )
    team = FantasyTeam(team_name, owner, selected)
    team.set_captain(ordered_by_points[0], ordered_by_points[1])
    team.validate()

    player_rows = [
        {
            "player_id": player.player_id,
            "name": player.name,
            "role": player.role,
            "franchise": player.franchise,
            "credits": player.credits,
            "points": points(player.player_id),
            "points_per_credit": round(points(player.player_id) / player.credits, 3),
        }
        for player in selected
    ]
    return {
        "team_name": team_name,
        "owner": owner,
        "players": player_rows,
        "player_ids": [p.player_id for p in selected],
        "captain": team.captain.player_id,
        "vice_captain": team.vice_captain.player_id,
        "credits_used": round(team.total_credits(), 2),
        "credits_left": round(MAX_CREDITS - team.total_credits(), 2),
        "expected_points": round(sum(points(p.player_id) for p in selected), 2),
        "selection_method": "greedy points per credit; role minimums first",
    }
