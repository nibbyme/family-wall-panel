# OpenCode: DEV autonomy mode (read this first)

**Always `git pull` the branch BEFORE you read the rest of this file.** Last time an old copy was followed.

## Hard rule: you deploy, you do not design
Cards in `dashboards/` are finished designs made and tested by Claude. Deploy them byte for byte with the script.
Never write your own version of a card, never "simplify" one, never turn one into a text list, never add AI text cards.
The expected look is in `previews/today_card_*.png`, `previews/row_card_*.png`, `previews/flow_card_*.png` and `previews/stack_card_*.png`. If the tablet looks different, that is a bug to
report, not something to redesign. Each card shows a small version tag bottom right (e.g. `today-v3`).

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
2. Touching any dashboard other than `dev-dashboard` (production `lovelace`/Overview, `family-today`, the tablet's start page).
   The user decides what goes to production and tells you in chat. The loop never deploys to production.
3. Changing or deleting anything not created from this repo: other automations, scripts, integrations, devices.
4. Anything physical or security related (locks, alarms, cameras, garage, heating).
5. Committing a token, password or `secrets.yaml` to the repo. Never. (Exception: if the user gives you a GitHub token in chat,
   store it with `git config credential.helper store` outside the repo without asking, and never commit or echo it back.
   Same for a Home Assistant long-lived access token: save it to `~/.ha_token` with chmod 600. The deploy script reads it.)

Everything else: just do it.

## The loop (run all of it every time, in order, no pauses)

1. `git pull` the branch.
2. Copy `packages/*.yaml` to `/homeassistant/packages/` (back up the old file first).
   Copy `themes/*.yaml` to `/homeassistant/themes/`. `configuration.yaml` must load that folder:
   `frontend:` → `themes: !include_dir_merge_named themes`. If `frontend:` has no `themes:` key, add that line.
   If it already loads themes from another file or folder, put `family-wall` there instead (merge, never replace
   existing themes). After the config check (step 3), call `frontend.reload_themes` (no restart).
3. Run the config check. If it fails: read the error, fix our file, re-run. Up to 2 attempts.
   If still failing: restore the backup, reload, and report the exact error.
4. Reload templates, scripts, automations and input_text (`input_text.reload`). Wait 60 seconds.
5. Check the data sensors (print the first items of each, in your report only if something is empty):
   - `sensor.family_day_hourly` attribute `hourly` (about 48 items)
   - `sensor.family_day_daily` attribute `daily` (about 6 items)
   - `sensor.family_day_calendar` attribute `events`, `sensor.family_day_trash` attribute `events`
   - `sensor.family_day_model` attribute `days`: must be a list of 5 days. Save it to `debug/model.json`.
   - `sensor.family_warnings` (state = number of valid warnings, attribute `warnings`). Save it to `debug/warnings.json`,
     together with the states of `input_boolean.*_alert` and `input_text.*_alert_summary` and their last_changed.
   - Export the automation(s) that turn on `input_boolean.skybrud_alert` / `storm_alert` / `snestorm_alert` and write the
     summaries to `debug/warning_automations.yaml` (read only; do not change them).
   Then run `script.family_day_husk_generate` once, wait up to 60 seconds and read `sensor.family_day_husk`
   (attribute `husk`, a list of kid/text/date). It needs an `ai_task.*` entity: the script picks the first one.
   If none exists or the AI call fails, save the error to `debug/husk_error.txt` and carry on with the rest.
   Save the husk list to `debug/husk.json`. Wait ~30 seconds after the husk event, then re-read the model sensor.
6. **Deploy the cards with the script, nothing else** (run all four):
   `python3 tools/deploy_today.py`  (today card -> view `today`)
   `python3 tools/deploy_today.py --card dashboards/family-row-card.yaml --view row --title Uge`  (row card -> view `row`)
   `python3 tools/deploy_today.py --card dashboards/family-flow-card.yaml --view flow --title Overblik`  (flow card -> view `flow`)
   `python3 tools/deploy_today.py --card dashboards/family-stack-card.yaml --view wall --title Væg --wall-from wall --base-file dashboards/overview-production-wall-view.json --max-columns 3 --theme family-wall --fix-aula dashboards/aula-section.json --fix-warnings dashboards/family-warn-card.yaml`
   (DEV `Væg`/wall: ONLY section 1, the day card, is replaced. Sections 2 and 3 are the user's: they are synced from the
   production export `dashboards/overview-production-wall-view.json` only when that file changed since the last sync
   (tracked in `debug/wall_base.sha`, commit it); otherwise they are left exactly as the user arranged them on DEV.
   `--fix-aula`: replaces the Aula column (its Markdown cards could not be tapped) with `dashboards/aula-section.json`:
   per child a Mushroom card (status + message, blue badge while unread, "Læst af <navn> kl. hh:mm" after reading) and,
   while a message is unread, two buttons "✓ Michael" / "✓ Kristina" calling `script.aula_mark_read`
   (from `packages/family_aula_read.yaml`, which also adds `input_text.aula_read_*`). Applied only while the column
   lacks those buttons.
   `--fix-warnings`: replaces the three old warning cards (skybrud/storm/snestorm conditionals) in column 2 with ONE banner
   at the top (`dashboards/family-warn-card.yaml`), visible only while `sensor.family_warnings` > 0
   (`packages/family_warnings.yaml`: hides warnings whose time window has passed, and empty/unknown texts).
   Once fixed it is left alone. Never use `--wall-from tomorrow` again. 3 columns, view theme `family-wall` = 8px gaps, day card without padding.)
   It renders the card through HA, writes `debug/card_today.md` + `debug/card_today.svg`, creates or replaces the
   panel view `today` in `dev-dashboard` with exactly that card, reads it back and verifies it. Each run must end with
   `OK: /dev-dashboard/<view> shows <version> (verified)`. If it prints `FAILED: ...`, do not work around it by hand:
   put the full output in `debug/deploy_error.txt`, commit, and report it. If it says there is no token, say so in your
   report: the user will give you a Home Assistant token to save in `~/.ha_token`. Do NOT deploy by hand with `hab`.
   Leave the `tomorrow` view as the user arranged it. Do not rebuild it.
7. **Find the old AI briefing card.** The user saw an old text card titled with the date, AI chips like
   "15:00 · 5° · regn Let jakke...", a "Husk:" line and "Opdateret dd/mm kl. hh:mm" (it reads `sensor.family_overview`).
   Search ALL dashboards (`.storage/lovelace*`) for `family_overview` and list dashboard + view path in
   `debug/old_cards.md`. Remove it only if it is in `dev-dashboard`. Do NOT touch it on other dashboards: report it.
8. Append a dated entry to `DEV_DEPLOY_NOTES.md`: what changed, why, what to look at on the tablet.
9. Commit and push (`git add -A && git commit && git push`). Commit message: one line saying what changed.
   Push uses git's credential store. If the user gave you a token, save it once:
   `git config credential.helper store` and write `https://nibbyme:<token>@github.com` to `~/.git-credentials`
   (or use `/homeassistant/git-credentials-familywall` with `store --file=...` if the user created that file instead).
   `git config user.name OpenCode && git config user.email opencode@local`
   Never commit the credential file or print the token in reports or commits.
   If the push fails with an authentication error, write "push auth failed" in your report and stop there.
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
- The cards are embedded SVG in a Markdown card. If `debug/card_today.svg` looks right but the tablet shows
  a broken image, report it. Do not replace the approach on your own.
- Warnings: the day of a warning is taken from when its summary text was last changed. After an HA restart that time
  can be reset, so an old warning might show again until its window passes. Report it if you see that.

## Style of your reports

Short. Facts only. No questions unless one of the "Ask FIRST" items applies. No "I haven't changed anything yet".
