# DEV deploy note (OpenCode)

- **DEV reset + deploy (2026-12-06):** `dev-dashboard` view `tomorrow` (index 8, path `tomorrow`) reset to a single sections/grid view containing the Claude `dashboards/family-day-card.yaml` Manual markdown card. Card content unchanged (byte-for-byte from this branch); only wrapped in a valid `type: sections` / `type: grid` view for HA.
- **Package installed (Step 2):** `packages/family_day.yaml` copied byte-for-byte to `/homeassistant/packages/family_day.yaml` (new file; no prior file/backup). Config check: `valid`. Reloaded templates only via `template.reload` (NO HA restart).
- **Why:** follow AGENTS.md / "reset and use what Claude says" on DEV for fast iteration with minimal interaction.
- **Step 1 entity check (all found, no replacements):** `weather.openweathermap` (wind_speed_unit=km/h, handled), `calendar.sejlflodvej_50`, `binary_sensor.skybrud_varsel`, `binary_sensor.storm_varsel`, `input_text.skybrud_alert_summary`, `input_text.storm_alert_summary`, `input_text.aula_summary_william`, `input_text.aula_summary_valde`, `input_text.aula_summary_lilli`.
- **Sensor verification (after reload):**
  - `sensor.family_day_hourly` state `2026-12-06T22:23:59+00:00`, hourly count 48. First 3: `2026-12-06T22:00:00+00:00 -1.3C rain=0 wind=2.8 gust=4.4`; `2026-12-06T23:00:00+00:00 -1.3C rain=0 wind=3.2 gust=5.1`; `2026-12-07T00:00:00+00:00 -0.9C rain=0 wind=3.1 gust=5.2`.
  - `sensor.family_day_calendar` state `2026-12-06T22:23:59+00:00`, events count 1. First: `2026-12-07T11:00:00+01:00`-`2026-12-07T13:00:00+01:00` "K: Psykolog".
- **Notes:** DEV dashboard change only (no `family-today.yaml` touched, no HA restart). Visual confirmation not possible from this runtime (screenshot tool disabled) — confirm on tablet.

## 2026-12-07 Claude (design changes)
- Day card redrawn with large text (viewBox 560x360). Aula moved to its own card. Added AI summariser for ultra-short Husk items (script.family_day_husk_generate). Not yet tested on the live HA.
