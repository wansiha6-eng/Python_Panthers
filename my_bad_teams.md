# Two invalid Python Panthers teams

Use each request separately in POST /teams. Both return HTTP 400 and leave saved records unchanged.

## Panthers Double Duty

Keep all eleven players and assign both leadership roles to Saim Ayub.

```json
{
  "team_name": "Panthers Double Duty",
  "owner": "Wanisha",
  "captain": "P012",
  "vice_captain": "P012",
  "player_ids": [
    "P072",
    "P037",
    "P038",
    "P039",
    "P108",
    "P012",
    "P027",
    "P045",
    "P046",
    "P101",
    "P079"
  ]
}
```

Expected response

```json
{"detail": ["Captain and vice-captain cannot be the same player"]}
```

## Panthers Over Budget

Replace Faisal Akram (P079, 7.0) with Naseem Shah (P140, 8.0). The cost rises from 99.5 to 100.5.

```json
{
  "team_name": "Panthers Over Budget",
  "owner": "Wanisha",
  "captain": "P012",
  "vice_captain": "P027",
  "player_ids": [
    "P072",
    "P037",
    "P038",
    "P039",
    "P108",
    "P012",
    "P027",
    "P045",
    "P046",
    "P101",
    "P140"
  ]
}
```

Expected response

```json
{"detail": ["Team has 100.5 credits, but maximum is 100"]}
```
