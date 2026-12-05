# Family Wall Panel

Landscape "I dag" (Today) dashboard for a Samsung Galaxy Tab A8 running Fully Kiosk Browser, connected to Home Assistant.

Designed for a Danish family household. Focus is on glanceable "must not forget" information: waste collection (especially evening-before reminders), family calendar events, and child presence/HUSK items from Aula.

## Features

- Prominent waste warning when next pickup is today or tomorrow
- Child cards (William, Valde, Lilli) with presence status and short HUSK text
- Calendar Card Pro showing today's family + waste + birthday events
- Explicitly excludes detailed school timetables (`skoleskema_*`)
- Danish labels, Europe/Copenhagen timezone
- Easy to expand later to 2–4 days

## Requirements

- Home Assistant with HACS / Marketplace
- [Calendar Card Pro](https://github.com/alexpfau/calendar-card-pro)
- Mushroom Cards (recommended)
- Affaldshåndtering DK integration (or equivalent waste calendar)
- Aula integration (scaarup/aula)
- Google Calendar integration

## Installation

1. Install the required custom cards via HACS/Marketplace.
2. Copy `dashboards/family-today.yaml` content into a new Lovelace dashboard view (YAML mode) or use the UI card editor.
3. Adjust entity IDs if needed (see comments in the file).
4. Point Fully Kiosk start URL to the new dashboard/view.
5. Optional: test profile pictures with:
   ```
   {{ state_attr('sensor.klarup_skole_william', 'profilePicture') }}
   ```

## Repository usage with OpenCode

This repo is intended to be the shared source of truth between Grok and the OpenCode add-on running inside Home Assistant.

Suggested workflow:
- Clone or pull this repo into `/config/wallpanel` (or use the official Git Pull add-on).
- OpenCode can edit the YAML files locally and push improvements back.
- Grok can update the remote files directly.

## License

MIT
