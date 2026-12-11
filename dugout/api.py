"""FastAPI routes for the team builder, player pool and match reports."""

import logging
from functools import lru_cache
from .twist import best_legal_xi
from collections import Counter
from pathlib import Path
from typing import Annotated

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .points import team_match_points, team_season_points
from .tally import player_roles
from .errors import InvalidTeamError, PlayerNotFoundError, RegistryError
from .loader import DATA, load_players, load_team, team_from_row
from .matches import match_paths, read_match, scorecard
from .models import Player, find_player
from .registry import RegisteredTeam, TeamRequest, read_registered, register_team
from .rules import MAX_CREDITS, MAX_FROM_ONE_FRANCHISE, ROLE_LIMITS, TEAM_SIZE
from .transfers import transfer_options

STATIC = Path(__file__).with_name("static")
log = logging.getLogger(__name__)


def create_app(registry: Path = DATA / "teams.json") -> FastAPI:
    """Create an isolated app so tests never change the user's teams."""
    pool = load_players()
    example = load_team(DATA / "my_team.csv", pool)
    if example is None:
        raise ValueError("my_team.csv needs a starting XI")
    example.validate()
    starter = example.to_dict()
    app = FastAPI(
        title="Python Panthers | Dugout API",
        version="4.0",
        docs_url=None,
        redoc_url=None,
        description="Build a PSL fantasy XI, register your team and explore match scores. "
        "Try Python Panthers in POST /teams.",
        openapi_tags=[
            {"name": tag}
            for tag in ("League", "Players", "Teams", "Franchises", "Matches")
        ],
    )
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(STATIC / "index.html")

    @app.get("/docs", include_in_schema=False)
    def docs():
        return get_swagger_ui_html(
            openapi_url="/openapi.json",
            title="Dugout API • Swagger UI",
            swagger_js_url="/static/swagger/swagger-ui-bundle.js",
            swagger_css_url="/static/swagger/swagger-ui.css",
            swagger_favicon_url="/static/mark.svg",
            swagger_ui_parameters={
                "defaultModelsExpandDepth": -1,
                "validatorUrl": None,
            },
        )

    @app.get("/builder-config", include_in_schema=False)
    def config():
        return {
            "starter": starter,
            "limits": ROLE_LIMITS,
            "budget": MAX_CREDITS,
            "size": TEAM_SIZE,
            "club_limit": MAX_FROM_ONE_FRANCHISE,
        }

    @app.exception_handler(PlayerNotFoundError)
    async def missing_player(request: Request, exc: PlayerNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(InvalidTeamError)
    async def illegal_team(request: Request, exc: InvalidTeamError):
        return JSONResponse(status_code=400, content={"detail": exc.problems})

    @app.exception_handler(RegistryError)
    async def unavailable(request: Request, exc: RegistryError):
        log.error("Team file error", exc_info=exc)
        return JSONResponse(
            status_code=503,
            content={
                "detail": "Team storage unavailable. Check data/teams.json and folder permissions."
            },
        )

    @app.get("/health", tags=["League"], summary="Check the server and roster size")
    def health():
        return {"status": "ok", "players": len(pool)}

    @app.get("/player-count", tags=["League"], summary="Count all players")
    def player_count():
        return {"total_players": len(pool)}

    @app.get("/players", tags=["Players"], summary="Browse or filter the player pool")
    def get_players(
        role: str | None = None, franchise: str | None = None, q: str = ""
    ) -> list[Player]:
        """Combine a role code, full franchise name and a partial player name or ID."""
        query = q.strip().casefold()
        return [
            p
            for p in pool.values()
            if (not role or p.role == role.strip().upper())
            and (
                not franchise or p.franchise.casefold() == franchise.strip().casefold()
            )
            and (query in p.name.casefold() or query in p.player_id.casefold())
        ]

    @app.get(
        "/players/{id}",
        tags=["Players"],
        summary="Look up one player",
        responses={404: {"description": "Unknown player ID"}},
    )
    def get_player(id: str) -> Player:
        return find_player(pool, id)

    @app.post(
        "/teams",
        status_code=201,
        tags=["Teams"],
        summary="Validate and register a team",
        responses={
            400: {"description": "Selection violates league rules"},
            404: {"description": "Unknown player ID"},
            503: {"description": "Team storage unavailable"},
        },
    )
    def create_team(
        body: Annotated[
            TeamRequest,
            Body(
                openapi_examples={
                    "panthers": {
                        "summary": "Python Panthers • 99.5 credits",
                        "value": starter,
                    }
                }
            ),
        ],
    ) -> RegisteredTeam:
        team = team_from_row(body.model_dump(), pool)
        return register_team(team, registry)

    @app.post(
        "/transfers/{outgoing_id}",
        tags=["Teams"],
        summary="Find legal replacements for a selected player",
        responses={
            400: {"description": "Invalid XI or unselected outgoing player"},
            404: {"description": "Unknown player ID"},
        },
    )
    def transfers(
        outgoing_id: str,
        body: Annotated[
            TeamRequest,
            Body(
                openapi_examples={
                    "panthers": {
                        "summary": "Try P079 as the outgoing player",
                        "value": starter,
                    }
                }
            ),
        ],
    ) -> list[dict]:
        """Preview same-role swaps without saving. A replacement inherits any leadership role."""
        return transfer_options(
            team_from_row(body.model_dump(), pool), outgoing_id, pool
        )

    @app.get("/teams", tags=["Teams"], summary="List registered teams")
    def list_teams() -> list[RegisteredTeam]:
        return read_registered(registry)

    @app.get(
        "/teams/{id}",
        tags=["Teams"],
        summary="Read a registered XI and its credits",
        responses={404: {"description": "Unknown team ID"}},
    )
    def get_team(id: int) -> RegisteredTeam:
        for team in read_registered(registry):
            if team.team_id == id:
                return team
        raise HTTPException(404, f"No team with id {id}")

    @app.get(
        "/franchises", tags=["Franchises"], summary="Count players in each franchise"
    )
    def franchise_counts() -> dict[str, int]:
        return dict(sorted(Counter(p.franchise for p in pool.values()).items()))

    @app.get(
        "/matches", tags=["Matches"], summary="View scorecards and leading batters"
    )
    def matches():
        return [scorecard(read_match(path)) for path in match_paths()]

    roles = player_roles(pool)
    games = [read_match(path) for path in match_paths()]

    @lru_cache(maxsize=1)
    def suggestion():
        try:
            return best_legal_xi(pool, games, roles)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    @app.get("/twist", tags=["Season"])
    @app.get("/auto-pick", tags=["Season"])
    def twist():
        """Return the suggested XI in the exact format accepted by POST /teams."""
        return {k: suggestion()[k] for k in TeamRequest.model_fields}

    @app.get("/teams/{team_id}/suggest", tags=["Season"])
    def suggest_xi(team_id: int):
        """Compare a saved XI with the best legal XI over the same 12 matches."""
        team = team_from_row(get_team(team_id).model_dump(), pool)
        yours = team_season_points(team, games, roles)["total"]
        best = suggestion()
        return dict(team_id=team_id, your_points=yours, suggested_points=best["expected_points"],
                    points_left_on_the_table=round(best["expected_points"] - yours, 1),
                    suggestion=best)



    @app.get("/teams/{team_id}/points", tags=["Season"], summary="Season points for a registered team")
    def points(team_id: int):
        record = get_team(team_id)
        team = team_from_row(record.model_dump(), pool)

        result = team_season_points(team, games, roles)
        latest = team_match_points(team, games[-1], roles)["players"] if games else []
        return dict(team_id=team_id, team_name=team.team_name, owner=team.owner,
                    matches_played=len(games), total_points=result["total"],
                    per_match=result["per_match"], players=latest)

    return app


app = create_app()
