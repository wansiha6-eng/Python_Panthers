# Python Panthers | The Dugout

**Wanisha · Advanced Python for AI · Deliverable 2**

Build a PSL fantasy cricket XI from 142 players across eight franchises. The original team costs **99.5 credits**. Saim Ayub (P012) is captain and Faheem Ashraf (P027) is vice-captain. The starters include one wicket-keeper, four batters, two all-rounders and four bowlers. Karachi Kings contribute five players.

[Step-by-step PDF](Python_Panthers_Guide.pdf) · [GitHub upload instructions](GITHUB_GUIDE.md) · [API screenshot](Dugout_API_Docs.png) · [Invalid requests](my_bad_teams.md) · [Data sources](SOURCES.md)

## Run the project

On Windows, extract the ZIP, install Python 3.12 and double-click **Start_Dugout.bat**. Internet is needed for the first package installation. Leave the terminal open and visit the [dashboard](http://127.0.0.1:8000/) or [interactive docs](http://127.0.0.1:8000/docs). Press Ctrl+C to stop the server.

### Windows PowerShell, manual alternative

Run these lines in the folder containing this README.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

### macOS or Linux

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

To run on a different port, use the environment's Python with `python -m uvicorn dugout.api:app --port 8001` and open [port 8001](http://127.0.0.1:8001/).

## Try three decisions

1. **Register the starting team.** Select **Register team**, then **Saved teams**. Each accepted submission has its own ID and remains available after restart.
2. **Use exactly 100 credits.** Open **Find a legal transfer**, choose Faisal Akram (P079) and click **Find replacements**. Select Haris Rauf (P066). The cost changes from 99.5 to 100.0. The preview checks team rules without writing a record. Register again to save a new version.
3. **Go over budget.** Select **Load Panthers XI**, click Faisal Akram's shirt, search for P140 and add Naseem Shah. The new total is 100.5. The interface disables registration. Use the examples in my_bad_teams.md to test server rejections in Swagger.

### Selection rules

Pick exactly 11 different players within 100 credits. Use at most seven from any one franchise. Include 1–2 WK, 3–5 BAT, 1–3 AR and 3–5 BOWL. Choose two different members of the team as leaders. The 2× and 1.5× labels are fantasy points multipliers from the assignment. They do not alter credits. Scorecards show cricket runs and wickets, without a fantasy points leaderboard.

## Console and automated checks

The first four commands use only Python's standard library. Use the environment's Python for the last two commands. On Windows you can replace `python` with `.\.venv\Scripts\python.exe`.

```sh
python wanisha_python_panthers.py
python scratch.py
python main.py
python match_report.py
python -m pip install -r requirements-dev.txt
python -m unittest discover -v
```

The standalone Week 1 program is retained for comparison. The dashboard and all other checks use the shared package and CSV files. The validator accepts the Panthers, two of six mixed examples and all three legal JSON teams. Each rejection file ends with **6 of 6 refused**. The 23 automated tests use temporary registries. The included GitHub Actions workflow runs on Windows and Linux when enabled.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status and loaded roster size |
| GET | `/player-count` | Player count for compatibility |
| GET | `/players` | Filter by role, franchise and partial name or ID using q |
| GET | `/players/{id}` | Find one player |
| GET | `/franchises` | Count players per franchise, sorted by name |
| POST | `/teams` | Validate the request and create a record with a team ID |
| GET | `/teams` | List saved teams |
| GET | `/teams/{id}` | Retrieve one team, its selections and credits |
| POST | `/transfers/{outgoing_id}` | Suggest legal same-role swaps using the supplied XI |
| GET | `/matches` | Return four scorecards and each match's top three scorers |

A successful registration returns 201. Selection errors return 400, unknown IDs 404, malformed requests 422 and registry failures 503. The browser reads its defaults from an internal route at /builder-config.

## Code map

| File | What it does |
|---|---|
| data/my_team.csv | Starter, owner, ordered IDs and leaders |
| data/original_xi.csv | Eleven unchanged records from the upload |
| data/players.csv | Full course player pool |
| dugout/models.py | Player, FantasyTeam and League classes |
| dugout/loader.py | CSV and JSON parsing, player lookups and team construction |
| dugout/rules.py | Shared selection limits and error messages |
| dugout/errors.py | Domain-specific exceptions |
| dugout/transfers.py | Try candidates in a copy of the team and return valid swaps |
| dugout/registry.py | Pydantic contracts and protected JSON writes |
| dugout/api.py | FastAPI routes and error handling |
| dugout/static/ | Team builder, local styles, JavaScript and Swagger UI |
| dugout/matches.py | Read Cricsheet deliveries, wickets, runs and batting totals |
| tests/ | Automated checks for course data, transfers and API behaviour |

Use a single server process on localhost. The first successful POST creates data/teams.json. This local file is excluded from Git and all users of the same instance can read it. Preserve a backup before repairing a corrupt registry. Never upload passwords or private keys. The transfer finder passes leadership to the replacement if a leader is swapped. Transfers change only the working XI until you register it.

## Week 4 Session 15 — Auto-pick twist

The Auto-pick feature is available at `POST /teams/suggest`. It accepts a JSON object mapping player IDs to fantasy points. Example:

```json
{
  "points": {
    "P012": 42,
    "P027": 35,
    "P089": 38
  }
}
```

The response contains the selected eleven players, each player's points and points-per-credit ratio, total credits, expected points, captain and vice-captain. The selector respects the existing rules: exactly eleven different players, a maximum of 100 credits, role limits, a maximum of seven players from one franchise, and two different team leaders. It uses a greedy points-per-credit strategy: it fills each role's minimum first, then fills the remaining places with the highest-ranked affordable players.

**Scoring note:** this repository does not define an official fantasy-points formula. Therefore the endpoint accepts points from its caller and does not claim to calculate official fantasy points from match scorecards. Missing player IDs receive zero points. The algorithm is greedy and explainable, but it does not guarantee a mathematically optimal XI.

Try it in Swagger at `http://127.0.0.1:8000/docs` using `POST /teams/suggest`. To run the automated tests, install `requirements-dev.txt` and run `python -m unittest discover -v`.
