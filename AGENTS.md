# Instructions for OpenCode (read this first)

You are adapting finished files to this Home Assistant. Do NOT redesign anything.
Do NOT rewrite, reformat or "improve" the YAML. Only change entity IDs when told to below.
If something fails, show me the exact error text and STOP. Do not try to fix it yourself.

## Files in this repo

| File | Goes to | What it is |
|---|---|---|
| `packages/family_day.yaml` | `/config/packages/family_day.yaml` | Two template sensors (hourly forecast, calendar) |
| `dashboards/family-day-card.yaml` | A dashboard view, as a Manual card | The "I dag / I morgen" card (timeline, tøj, aftaler, Husk) |
| `dashboards/family-today.yaml` | Already in use | Older dashboard. Do not touch. |

## Step 1: check the entity IDs exist

These IDs are used in the two new files. Check each one in Home Assistant (Developer Tools, States, or the REST API
if HA_URL and HA_TOKEN are set). Print a table: ID, found yes/no.

Already confirmed by the old dashboard: `weather.openweathermap`, `calendar.sejlflodvej_50`.

NOT confirmed, must be checked:
- `binary_sensor.skybrud_varsel`
- `binary_sensor.storm_varsel`
- `input_text.skybrud_alert_summary`
- `input_text.storm_alert_summary`
- `input_text.aula_summary_william`
- `input_text.aula_summary_valde`
- `input_text.aula_summary_lilli`

If one is missing, search for the closest real entity (for example by searching the entity list for "skybrud",
"storm", "aula"). Then replace that ID, and only that ID, in BOTH new files with a plain search and replace.
List every replacement you made in your final report. If you are not sure which entity is right, ask me.

Also check that `weather.openweathermap` reports `wind_speed_unit`. The package converts km/h to m/s by itself.

## Step 2: install

1. Back up first: copy any existing `/config/packages/family_day.yaml` to `/config/packages/family_day.yaml.bak`.
2. Check `/config/configuration.yaml` has, under `homeassistant:`, the line
   `packages: !include_dir_named packages`. If not, add exactly that line and nothing else.
3. Copy `packages/family_day.yaml` to `/config/packages/family_day.yaml`. Byte for byte.
4. Run the config check (`ha core check`, or POST `/api/config/core/check_config`). It must pass.
5. Reload template entities (`template.reload`). Do NOT restart Home Assistant.
6. Wait one minute. Then read the states of `sensor.family_day_hourly` (attribute `hourly`) and
   `sensor.family_day_calendar` (attribute `events`). Print the first 3 items of each.
   If they are empty or `unknown`, show me the error text from the Home Assistant log and stop.

## Step 3: add the card

Do not edit the old dashboard file. Tell me to do this by hand in the UI:
open the dashboard, Edit, Add card, Manual, paste the content of `dashboards/family-day-card.yaml`.

(If you have write access to the dashboard storage and I asked you to, add it as a new card at the top of the
first view in the YAML dashboard `family-today.yaml` instead, and show me the diff before saving.)

## Step 4: report back

Short report only:
- the entity table from step 1 and any replacements
- config check result
- first items of the two sensors
- anything you skipped

## Known limits (do not try to fix these)

- The Aula summaries are `input_text` entities, which Home Assistant cuts at 255 characters. Long Husk text will end abruptly.
  This comes from the automation that writes them, not from these files.
- The timeline is an embedded SVG image inside a Markdown card. If it shows as a broken image, tell me. Do not replace it.
- The skybrud warning only appears as text, not as a band on the timeline.

## Rules

- Never print, store or commit tokens, passwords or `secrets.yaml`.
- Never restart Home Assistant. Use reload services only.
- Never edit files outside `/config/packages/family_day.yaml` unless a step above says so.
