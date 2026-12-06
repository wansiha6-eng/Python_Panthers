import sys
from pathlib import Path
from dugout.matches import read_match, scorecard

def main():
    if len(sys.argv) != 2:
        print("Usage: python score.py data/matches/match_01.json")
        raise SystemExit(1)

    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"Match file not found: {path}")
        raise SystemExit(1)

    result = scorecard(read_match(path))

    print("MATCH SCORECARD")
    print("Date:", result["date"])
    print("Teams:", " vs ".join(result["teams"]))
    print("Venue:", result["venue"])
    print("Result:", result["result"])

    for innings in result["innings"]:
        print(
            f'{innings["team"]}: {innings["runs"]}/'
            f'{innings["wickets"]} ({innings["overs"]} overs)'
        )

    print("Top scorers:")
    for player in result["top_scorers"]:
        print(f'{player["name"]}: {player["runs"]} runs')

if __name__ == "__main__":
    main()
