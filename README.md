# Python Panthers | The Dugout

**Wanisha · Advanced Python for AI · Deliverable 4**

Build a PSL fantasy cricket XI from 142 players across eight franchises. The original team costs **99.5 credits**. Saim Ayub (P012) is captain and Faheem Ashraf (P027) is vice-captain. The starters include one wicket-keeper, four batters, two all-rounders and four bowlers. Karachi Kings contribute five players.

[Week 2 starter guide](Python_Panthers_Guide.pdf) · [GitHub upload instructions](GITHUB_GUIDE.md) · [API screenshot](Dugout_API_Docs.png) · [Invalid requests](my_bad_teams.md) · [Data sources](SOURCES.md)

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

The standalone Week 1 program is retained for comparison. The dashboard and all other checks use the shared package and CSV files. The validator accepts the Panthers, two of six mixed examples and all three legal JSON teams. Each rejection file ends with **6 of 6 refused**. The 53 automated tests use temporary registries. The included GitHub Actions workflow runs on Windows and Linux when enabled.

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
| GET | `/teams/{team_id}/points` | Score a saved XI across 12 matches |
| GET | `/matches` | Return twelve scorecards and each match's top three scorers |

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

## Week 3 verification in VS Code

After installation stop the server with Ctrl+C. Run the following from the folder containing check_points.py. On macOS or Linux use python after activation.

```powershell
.\.venv\Scripts\python.exe check_points.py
.\.venv\Scripts\python.exe check_report.py
.\.venv\Scripts\python.exe -m dugout.season
.\.venv\Scripts\python.exe -m dugout.report
.\.venv\Scripts\python.exe score.py
.\.venv\Scripts\python.exe -m uvicorn dugout.api:app
```

Expected results include 42 scoring checks, 127 historical players, and all seven leaderboard entries matching. The 34 historical matches in deliveries.csv supply the report. The separate 12 JSON matches supply fantasy team totals.

In [Swagger](http://127.0.0.1:8000/docs), expand POST /teams, select Try it out, keep the Panthers example and select Execute. Copy the numeric team_id in the 201 response. Enter it in GET /teams/{team_id}/points and select Execute. Expect 1175.5 points for Wanisha. The players list covers the last match only. An unregistered ID returns 404.

[Points screenshot](Panthers_Points.png) · [Season report](report.csv)

## Week 4 Auto-pick and tests

Use Python 3.12 in the project root. After installing requirements.txt as above, run these commands in PowerShell with the server stopped.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests
.\.venv\Scripts\python.exe check_tests.py
.\.venv\Scripts\python.exe -m uvicorn dugout.api:app
```

The suite includes 24 earlier checks plus 29 top-level tests, six for Auto-pick. The supplied PDF's four rule changes are applied one at a time to temporary edits of the source and restored. A test client deprecation warning may appear.

In /docs, register the default Python Panthers XI with POST /teams and use its returned ID in GET /teams/{team_id}/suggest. Expect 1,175.5 points against 3,032 for Panthers Auto XI, a difference of 1,856.5. GET /twist returns an XI you can register and score separately. [Live response](Panthers_Week4_Swagger.png)

The optimiser selects 11 distinct players subject to role limits, the seven-player franchise cap and 100 credits. It also assigns the two leadership multipliers. This measures the best possible score over the 12 recorded games, not future performance.

For publication, use your own repository. After reviewing the final commit, tag it v1.0 and push the tag. Ask a classmate to clone that tag, follow the setup, and post a signed issue with their independent test results.

Known gaps: the fixture file and named test skeleton were recreated from the brief. The runner was adapted from the supplied PDF. Remote publication, review and demo attendance have not been verified.
