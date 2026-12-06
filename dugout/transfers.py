"""Find valid one-for-one swaps without changing the submitted XI."""

from dataclasses import replace

from .errors import InvalidTeamError
from .models import FantasyTeam, Pool, find_player
from .rules import MAX_CREDITS


def transfer_options(team: FantasyTeam, outgoing_id: str, pool: Pool) -> list[dict]:
    """Check every unselected player in the same role against the full rule set."""
    team.validate()
    outgoing = find_player(pool, outgoing_id)
    if outgoing not in team.players:
        raise InvalidTeamError(
            team.team_name, ["Select an outgoing player from this XI"]
        )
    slot = team.players.index(outgoing)
    options = []
    for candidate in pool.values():
        if candidate.role != outgoing.role or candidate in team.players:
            continue
        trial = replace(team, players=team.players.copy())
        trial.players[slot] = candidate
        if outgoing == team.captain:
            trial.captain = candidate
        if outgoing == team.vice_captain:
            trial.vice_captain = candidate
        if trial.check_rules():
            continue
        used = trial.total_credits()
        options.append(
            {
                "player_id": candidate.player_id,
                "name": candidate.name,
                "franchise": candidate.franchise,
                "credits": candidate.credits,
                "credits_used": used,
                "credits_left": round(MAX_CREDITS - used, 2),
            }
        )
    return sorted(options, key=lambda item: (item["credits"], item["name"]))
