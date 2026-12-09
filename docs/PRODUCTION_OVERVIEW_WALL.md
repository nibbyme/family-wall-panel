# Production Overview (lovelace) — Væg panel

Exact production dashboard/view configuration snapshot pushed for traceability.

## Target
- Home Assistant dashboard: `lovelace` (title: **Overview**, storage mode)
- Replaced Overview layout with **1 view** mirrored from `dev-dashboard` view `Væg` (`path: wall`, index 12 on Dev at time of mirror)
- Mirror date: 2026-12-09
- Local pre-replace backup (on HA host, not in repo): `/data/v2/cache/opencode/overview_backup_20261209_101925.json`

## View (exact)
- File: `dashboards/overview-production-wall-view.json` (exported via HAB `dashboard get`, saved as the applied view config)
- `title`: `Væg`
- `path`: `wall`
- `type`: `sections`
- `max_columns`: 4
- `sections`: 3 (grid sections)

## Main components / cards
- Section 1 (grid, full): Markdown/SVG “family day” wall card (`stack-v2`) rendering `sensor.family_day_model` (days/hourly/events/chips/clothing) + `weather.openweathermap` temperature; uses time-based day switch (`SWITCH_HOUR=20`).
- Section 2 (grid): Indkøbslisten markdown (`sensor.madplan_forslag`, `sensor.indkob_senest_tilfojet`, navigates `/indkob-dashboard/madplan`); camera `picture-elements` (`camera.latest_detection`, `input_text.seneste_detektion`); affald `mushroom-template-card` (`sensor.affalddk_sejlflodvej_50_naeste_afhentning`, `input_boolean.affald_reminder_acknowledge`, `input_boolean.affald_blink`); conditional weather alerts (`input_boolean.skybrud_alert`/`storm_alert`/`snestorm_alert` + summaries).
- Section 3 (grid): Aula per-child vertical stacks (William/Valde/Lilli) using `sensor.klarup_skole_william`, `sensor.daginstitutionen_hellebaelle_valde/lilli`, `sensor.aula_madplan` (today_meal attr), `input_text.aula_summary_*` (tap clears).

## Card/custom element types used
- `markdown`, `grid`, `picture-elements`, `conditional`, `vertical-stack`, `custom:mushroom-template-card`, `custom:hui-markdown-card`, `card_mod`.

## Entity dependencies (referenced)
- `camera.latest_detection`
- `input_boolean.affald_blink`, `input_boolean.affald_reminder_acknowledge`
- `input_boolean.skybrud_alert`, `input_boolean.storm_alert`, `input_boolean.snestorm_alert`
- `input_text.aula_summary_william`, `input_text.aula_summary_valde`, `input_text.aula_summary_lilli`
- `input_text.seneste_detektion`, `input_text.skybrud_alert_summary`, `input_text.storm_alert_summary`, `input_text.snestorm_alert_summary`
- `sensor.affalddk_sejlflodvej_50_naeste_afhentning`
- `sensor.aula_madplan`
- `sensor.daginstitutionen_hellebaelle_lilli`, `sensor.daginstitutionen_hellebaelle_valde`, `sensor.klarup_skole_william`
- `sensor.family_day_model`
- `sensor.indkob_senest_tilfojet`, `sensor.madplan_forslag`
- `weather.openweathermap`

## Notes
- This is a storage-dashboard view snapshot (applied to Overview). Dev dashboard remains the source copy (`dev-dashboard`, view “Væg”).
- No secrets/tokens included.
