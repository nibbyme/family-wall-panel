# Family Day Overview — DEV notes / handoff

This file documents what was actually deployed to the HA DEV dashboard, what worked, what failed, and the real constraints. It is meant for other AIs (Grok/Claude/etc.) to continue the design without re-discovering the same issues.

## Target / environment

- Home Assistant 2026.11.2 (Home Assistant OS 18.3, raspberrypi4-64), timezone `Europe/Copenhagen`, language `en`, units °C/km.
- Wall panel: Samsung SM-X200 “køkken wall” (Fully Kiosk). Battery charger automation `wallboard_battery_charge` uses `switch.smart_usb_socket_socket_1` (20–80%).
- DEV dashboard: `dev-dashboard` view `tomorrow` (index 8, path `/dev-dashboard/tomorrow`). This is the test surface.
- Custom cards installed in `/config/www/community/` (served as `/local/community/...`): `card-mod.js`, `mushroom.js`, `calendar-card-pro/` (Calendar Card Pro **v3.0.0**; JS bundle contains `customElements.define("calendar-card-pro")`).
- Frontend loads custom modules via `configuration.yaml` `frontend.extra_module_url` (card-mod + mushroom + calendar-card-pro). After adding a module, the browser must clear cache / hard reload (Fully Kiosk web cache). A HA restart alone does not clear the tablet browser cache.

## Real integrations / entities to build on (already working)

- Weather: `weather.openweathermap` (state/forecast). Hourly forecast sensor: `sensor.family_hourly_forecast` (attributes.hourly: list of {t,temp,rain,prob,wind,gust,cond}).
- Aggregated day plan (the important one): `sensor.family_day_plan` (built by `packages/family_calendar.yaml`). Attributes:
  - `days`: list of day objects (today/tomorrow/...). Each has `key,label,weekday,date,tmin,tmax,events,allday,bands`.
  - `events`: timed events with `{title,cal,color,time,end,top,h}` (position/height precomputed for a 06:00–23:00 timeline).
  - `allday`: `{title,cal,color}`.
  - `bands`: weather bands with `{kind(from rain|wind),from,to,top,h,opacity,rgb,label}` (precomputed overlay for the same 06:00–23:00 timeline).
  - `actions`: “HUSK” items `{kid,initial,color,img,text}` (used by the existing overview; this is the real “Must remember” source).
- Family calendar: `calendar.sejlflodvej_50` (Google).
- Waste: `calendar.affalddk_sejlflodvej_50` and sensors like `sensor.affalddk_sejlflodvej_50_naeste_afhentning` (days until next pickup, attributes include `name`).
- Aula (HACS `scaarup/aula` v0.1.76): presence sensors `sensor.klarup_skole_william`, `sensor.daginstitutionen_hellebaelle_valde`, `sensor.daginstitutionen_hellebaelle_lilli` (attribute `profilePicture`). Birthday calendars `calendar.fodselsdage_william|valde|lilli`. School/lesson calendars `calendar.skoleskema_*` (intentionally excluded from wall view) and `calendar.ugeplan_*` (currently empty). `sensor.aula_madplan` and `sensor.aula_ferieanmodninger` are currently unavailable/restored.
- “HUSK” summaries also exist as `input_text.aula_summary_*` and `input_text.aula_summary`, but `sensor.family_day_plan.attributes.actions` is the structured source.
- No dinner/menu entity exists yet (no `input_text`/calendar for dinner). “Middag” is a placeholder.

## What was tried (and why)

1. **Calendar Card Pro (CCP) v3.0.0 day timeline** (fork direction) — renders, but weather is NOT “in the hour slots”.
   - CCP config used: `type: custom:calendar-card-pro`, `view: grid`, `days_to_show: 1/3`, `time_grid` 06:00–23:00, `show_now_line`, `weather_entity: weather.openweathermap`, `time_grid.weather.position: event`, `show_conditions/show_temp`.
   - Finding from the installed bundle: weather positions supported are basically `date` / `event` (and `none`); `time_grid.weather.position` defaults to `date`. “event” attaches weather to events; there is no per-empty-hour-slot/background weather rendering. So on sparse days weather looks missing. This is the core mismatch with “weather seamlessly part of the day timeframe”.
   - Also: the fork’s YAML placed the CCP card directly as a `sections:` item — HA sections views require each section to be `type: grid` with `cards:`. That caused a sections render problem until wrapped in a grid.
   - CCP also errored as “Custom element doesn't exist: calendar-card-pro” until the module was actually loaded (resource/config/cache issue) — now fixed.

2. **Native markdown timeline using `sensor.family_day_plan`** (the engine behind the existing “Kalender/try2” view) — data-correct, but the visual result “looks horrible” per user feedback (so design needs work).
   - This DOES render weather in the actual timeframe because `family_day_plan.days[].bands` already contains precomputed rain/wind bands positioned over 06:00–23:00 (and tmin/tmax). Events are also pre-positioned (`top/h`). It also has a “now” line.
   - Variants tried: (a) bands + per-hour temp/icon labels (cluttered/bad), (b) bands-only (cleaner data, still “looks bad” visually). User asked to publish bands-only for iteration.

## Current published draft

- `dashboards/family-day-overview.yaml` in this branch is replaced with the bands-only, 3-day, DEV-tested draft wired to real entities (see file header). It keeps the fork’s header + right column (Husk/Middag) idea but uses the `family_day_plan` timeline for the main pane so weather bands sit in the real timeframe.
- This is a **draft for iteration**, not a finished design. The user’s verdict: “still looks bad”.

## Key challenges / constraints for the next attempt

- The main UX goal: weather must feel **seamlessly integrated into the day’s time frame** (space-saving). A separate weather block wastes space; CCP’s event-attached weather is too sparse.
- Must be glanceable on a tablet wall panel (Samsung Tab A8 landscape, Fully Kiosk).
- Must handle “normal weekdays” (multiple timed events) — that’s why a 3-day view was requested for evaluation.
- Data is already solved: use `sensor.family_day_plan` (events/bands/actions, pre-positioned) and/or `sensor.family_hourly_forecast`; don’t invent new entities unless necessary.
- Keep HA sections-view structure valid (sections = grid containers). Keep card-mod/mushroom/CCP usage consistent with what’s installed.
- Don’t reintroduce the `calendar-card-pro` “custom element doesn’t exist” issue: the resource must be loaded and the browser cache cleared.
- Keep changes minimal and testable on `/dev-dashboard/tomorrow` before touching the “production” view.
