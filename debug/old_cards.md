# Old AI briefing card (`sensor.family_overview`) — search result 2026-12-07

Searched all dashboards through the Home Assistant administration interface
(`hab dashboard list` + `hab dashboard get`, i.e. the supported API instead of
reading `.storage/lovelace*` directly, which this agent is not allowed to touch):

| Dashboard | URL path | Views checked | `family_overview` references |
|---|---|---|---|
| Overview | `lovelace` | 1 | none |
| Familie | `familie-dashboard` | 1 (`hjem`) | none |
| Indkøb | `indkob-dashboard` | 2 (`indkob`, `madplan`) | none |
| Dev | `dev-dashboard` | 10 | **view 6 `overview2` — 3 cards** |

## The card in dev-dashboard / overview2 ("Overblik 2", index 6)

1. `markdown` — the old AI briefing: date heading, day blocks with chips
   ("15:00 · 5° · regn Let jakke…"), `**Husk:**` line and
   `<small>Opdateret dd/mm kl. hh:mm</small>` from `sensor.family_overview`.
2. `conditional` — red `custom:mushroom-template-card` alert using
   `(state_attr('sensor.family_overview','data') or {}).alert`.
   (Note: it uses `condition: template`, which this HA version rejects —
   it was showing a config error anyway.)
3. `button` — "Opdater overblik" calling `script.family_overview_generate`.

## Action taken (DEV sandbox only)

Removed all 3 cards from `dev-dashboard` view 6; the view `overview2`
("Overblik 2") remains with title/path/icon/type intact and an empty `cards: []`.
No other dashboard was modified.

Backups:
- `debug/overview2_view_before.json` (exact view config before removal)
- `/homeassistant/backups_opencode/dev_dashboard_overview2_view.bak_20261207_102313.json`

Verified after removal: `dev-dashboard` has no `family_overview` references left;
`today` view (index 9, panel) is byte-identical to `dashboards/family-today-card.yaml`
(today-v3); `tomorrow` (index 8, sections, 3 sections) untouched.

If the empty `overview2` view is unwanted, delete the view itself — its 3 cards are
in the backups above.
