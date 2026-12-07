# OpenCode: DEV autonomy mode (read this first)

You work on the DEV dashboard of this Home Assistant. DEV is a sandbox: breaking it costs nothing and is
fixed in minutes. So **act, don't ask.** Do not ask for approval, do not show a plan and wait, do not
ask which option to pick. Pick the most reasonable option, do it, write down what you did, and report.

The user wants fast iteration with very little interaction. Being too careful is the failure here.

## Environment (already verified)

- Live HA config path is `/homeassistant` (not `/config`). Use it.
- `packages: !include_dir_named packages` is already in configuration.yaml.
- Sandbox dashboard: `dev-dashboard`. Views `tomorrow` (index 8, user-arranged) and `today` (panel, today card). Deploy and redeploy here freely.
- All entity IDs in this repo are confirmed to exist. No need to re-check them each time.
  Re-check only if a template renders empty or errors.
- Repo: `nibbyme/family-wall-panel`, branch `claude/family-day-overview`. Push there. No PR needed.

## You may do WITHOUT asking (DEV)

- Copy files from this repo into `/homeassistant/packages/` and overwrite earlier versions of them.
- Reload with `template.reload`, `script.reload`, `automation.reload`.
- Create, rewrite or rebuild the `today` view of `dev-dashboard`. Only touch `tomorrow` when a step says so.
- Small fixes to our own files when something breaks (entity ID, unit conversion, quoting, view wrapper,
  a Jinja error). Commit every fix to the repo so Claude can see it.
- Create backup copies of anything you overwrite (`*.bak_<timestamp>`), silently.
- Commit and push to `claude/family-day-overview`.
- Add small test cards or debug sensors to DEV.

## Ask FIRST only for these

1. Restarting Home Assistant. Use reload services only. A restart is the one thing to ask for.
2. Touching any dashboard other than `dev-dashboard` (production, `family-today`, the tablet's start page).
3. Changing or deleting anything not created from this repo: other automations, scripts, integrations, devices.
4. Anything physical or security related (locks, alarms, cameras, garage, heating).
5. Printing, storing or committing a token, password or `secrets.yaml`. Never.

Everything else: just do it.

## The loop (run all of it every time, in order, no pauses)

1. `git pull` the branch.
2. Copy `packages/*.yaml` to `/homeassistant/packages/` (back up the old file first).
3. Run the config check. If it fails: read the error, fix our file, re-run. Up to 2 attempts.
   If still failing: restore the backup, reload, and report the exact error.
4. Reload templates, scripts and automations. Wait 60 seconds.
5. Check the data sensors (print the first items of each, in your report only if something is empty):
   - `sensor.family_day_hourly` attribute `hourly` (about 48 items)
   - `sensor.family_day_daily` attribute `daily` (about 6 items)
   - `sensor.family_day_calendar` attribute `events`, `sensor.family_day_trash` attribute `events`
   - `sensor.family_day_model` attribute `days`: must be a list of 5 days. Save it to `debug/model.json`.
   Then run `script.family_day_husk_generate` once, wait up to 60 seconds and read `sensor.family_day_husk`
   (attribute `husk`, a list of kid/text/date). It needs an `ai_task.*` entity: the script picks the first one.
   If none exists or the AI call fails, save the error to `debug/husk_error.txt` and carry on with the rest.
   Save the husk list to `debug/husk.json`. Wait ~30 seconds after the husk event, then re-read the model sensor.
6. Deploy in DEV (`dev-dashboard`):
   - **NEW view `today`** (title "I dag", path `today`, `type: panel`): exactly ONE card, the Manual markdown card from
     `dashboards/family-today-card.yaml` (content unchanged). Panel type makes it full width, which is the point:
     the card's text is sized for full width. Create the view if it does not exist, otherwise replace its card.
   - Leave the `tomorrow` view as the user arranged it (2day, 3day, Indkøb, camera, Aula). Do not rebuild it.
7. **Render proof (you cannot take screenshots, so do this instead):**
   - POST the today card's `content:` text to the HA template API (`/api/template`). Save the response to
     `debug/card_today.md` and decode the `data:image/svg+xml;base64,...` part into `debug/card_today.svg`.
   - If the template API returns an error, save the error text to `debug/card_render_error.txt`.
8. Append a dated entry to `DEV_DEPLOY_NOTES.md`: what changed, why, what to look at on the tablet.
9. Commit and push (`git add -A && git commit && git push`). Commit message: one line saying what changed.
10. Report back in at most 8 lines: what you did, what worked, anything that failed with the exact error.

Claude reads the repo to see your result, so the commit and the `debug/` files are how you communicate.
Do not wait for confirmation between steps.

## When Claude's files and your system disagree

You may adapt locally without asking: paths, entity IDs, units, view/section wrappers, quoting, indentation.
Keep the logic and layout of the card as it is, and tell me in the note what you changed and why.
If you change a repo file to make it work, commit the change so the repo stays the source of truth.

## Known limits (do not try to fix these)

- Aula summaries are `input_text` (255 character limit), so the full Aula card can show cut-off text. The cause is the
  automation that writes them, not these files. The short Husk chips on the day cards are made from the same text by the AI Task.
- The timeline is an embedded SVG in a Markdown card. If `debug/timeline.svg` looks right but the tablet shows
  a broken image, report it. Do not replace the approach on your own.
- The skybrud warning shows as text only, not as a band on the timeline.

## Style of your reports

Short. Facts only. No questions unless one of the "Ask FIRST" items applies. No "I haven't changed anything yet".
