# DEV Tomorrow view (production-ready draft)

Source of truth: Home Assistant `dev-dashboard` view `tomorrow` (index 8), exported 2026-12-07.
This is the layout the user arranged in DEV and asked to publish.

## Layout (sections view, `max_columns: 4`)

- **Row 1 (grid):** 2-day hourly timeline card + 3-day summary card
  - `dashboards/family-2day-card.yaml` (left/top)
  - `dashboards/family-3day-card.yaml` (right)
- **Row 2 (grid):** Indkøb overview card + camera
  - Indkøb markdown card (card_mod styled, green): shows `sensor.madplan_forslag` + last 3 added items from `sensor.indkob_senest_tilfojet` (`entries` attr); tap navigates to `/indkob-dashboard/madplan`
  - `picture-entity` camera `camera.latest_detection` (name "Seneste detektion", `camera_view: auto`)
- **Row 3 (grid):** 3 child Aula status cards (production cards, copied as-is)
  - William: `sensor.klarup_skole_william` + `input_text.aula_summary_william` (mushroom-template + markdown)
  - Valde: `sensor.daginstitutionen_hellebaelle_valde` + `input_text.aula_summary_valde` + meal secondary from `sensor.aula_madplan.today_meal`
  - Lilli: `sensor.daginstitutionen_hellebaelle_lilli` + `input_text.aula_summary_lilli` + meal secondary from `sensor.aula_madplan.today_meal`

Design intent: quick family overview in a few seconds with very little noise.

## Integrations / config used

### Day overview (this repo)
- `packages/family_day.yaml` — template sensors + script:
  - `sensor.family_day_hourly` (48h hourly forecast from `weather.openweathermap` attributes: temp/rain/prob/wind/gust/cond)
  - `sensor.family_day_daily` (daily forecast)
  - `sensor.family_day_calendar` (events from `calendar.sejlflodvej_50`)
  - `sensor.family_day_trash` (affald)
  - `sensor.family_day_model` (built model consumed by SVG cards: `days[]` with rows/events/spans/chips/clothing)
  - `script.family_day_husk_generate` (AI husk -> `sensor.family_day_husk`)
- Cards: `dashboards/family-2day-card.yaml`, `dashboards/family-3day-card.yaml` (manual markdown + inline SVG/Jinja, no custom card required).

### Indkøb
- `todo.indkobslisten` (local todo / shopping list)
- `sensor.madplan_forslag` (suggested meal/offer)
- `sensor.indkob_senest_tilfojet` (attribute `entries`, parsed for last 3 items)
- `sensor.indkob_tilbudsforslag` / scripts `forslag_tilbud.py`, `fetch_madplan.py` (offer suggestions, separate dashboard)
- `card_mod` (HACS frontend mod) for card styling.

### Aula
- Aula integration sensors: `sensor.klarup_skole_william`, `sensor.daginstitutionen_hellebaelle_valde`, `sensor.daginstitutionen_hellebaelle_lilli`, `sensor.aula_madplan` (`today_meal`), `binary_sensor.aula_aulamessage`, `sensor.aula_besked`, `sensor.aula_ferieanmodninger`
- Summaries: `input_text.aula_summary_william|valde|lilli` (+ `binary_sensor.aula_summary_*_active` in `packages/aula.yaml`, 7-day window)
- `scripts/aula_notifications.py` fetches Aula notifications, creates calendar events, AI-summarizes posts into per-child `input_text` summaries (dedup via `www/aula/notifications_seen.json`)
- UI: `custom:mushroom-template-card` (Mushroom, HACS) + markdown.

### Camera
- `camera.latest_detection` (snapshot/latest detection camera entity; automation `Camera - Snapshot latest detection`). Prod also references `camera.indkorsel_sub`/`camera.hojre_indkorsel_sub` which do not exist on this HA instance.

### Other runtime deps
- `weather.openweathermap` (hourly/daily forecasts)
- `calendar.sejlflodvej_50`
- `ai_task.openai_ai_task` (husk generation / aula summarization)

## Notes / known issues
- Aula summaries can be too long/noisy (255-char input_text; AI prompt currently verbose) and tap clears them. Planned improvement: short summary + "Vis mere" + Mark-as-read (Michael/Kristina) with 3h suppression after either reads. (Not implemented.)
- Prod camera entity names (`indkorsel_sub`/`hojre_indkorsel_sub`) differ from this instance; DEV uses `camera.latest_detection`.
- `sensor.family_day_husk` may return empty when no actionable items.
- Dashboard is a HA storage view (`dev-dashboard`/`tomorrow`); the YAML files here are the card/config source to reproduce it.

## Understanding-issue note (for handoff)
Earlier agent mistake: invented a minimal todo-list card (causing long cross-off list) and a simplified Aula markdown card instead of copying the exact production cards; also guessed non-existent camera entities. Lesson: reuse exact prod card YAML/config for known-good cards, only adapting entity IDs that truly don't exist, and keep layout minimal/noise-free per the stated goal.
