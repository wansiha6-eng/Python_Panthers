from collections import Counter
from .matches import match_paths, read_match, scorecard


def main():
    matches = [scorecard(read_match(path)) for path in match_paths()]
    print(f"Total matches: {len(matches)}")
    print("\nMATCH RESULTS")
    for match in matches:
        print(f"{match['date']} | {' vs '.join(match['teams'])} | {match['result']}")

    wins = Counter()
    for match in matches:
        result = match["result"]
        for team in match["teams"]:
            if result.startswith(team + " won"):
                wins[team] += 1

    print("\nLEADERBOARD")
    for position, (team, count) in enumerate(wins.most_common(), start=1):
        print(f"{position}. {team}: {count} wins")


if __name__ == "__main__":
    main()
