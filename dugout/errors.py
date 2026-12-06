"""Domain exceptions shared by the console programs and the API."""


class PlayerNotFoundError(LookupError):
    def __init__(self, player_id: str):
        self.player_id = player_id
        super().__init__(f"No player with id {player_id}")


class InvalidTeamError(ValueError):
    def __init__(self, team_name: str, problems: list[str]):
        self.team_name, self.problems = team_name, problems
        super().__init__(f"{team_name}: " + " | ".join(problems))


class RegistryError(Exception):
    """The saved team file could not be read or updated safely."""
