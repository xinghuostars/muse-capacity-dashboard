# Muse Capacity Dashboard

<p align="center">English | <a href="README_zh-TW.md">繁體中文</a></p>

<p align="center"><img src="assets/muse-mascot.svg" width="220" alt="Muse mascot Jolly holding an M sign"></p>

<p align="center"><img src="https://img.shields.io/badge/measurement%20tokens-0-brightgreen?style=for-the-badge" alt="Measurement tokens: 0"></p>

<p align="center">
<img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT">
<img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+">
<img src="https://img.shields.io/badge/systemd%20timer-6h-orange" alt="systemd timer: 6h">
<img src="https://img.shields.io/badge/ledger-Google%20Sheets-green" alt="Ledger: Google Sheets">
<img src="https://img.shields.io/badge/Muse-only-purple" alt="Muse only">
<img src="https://img.shields.io/badge/tested-Windows%20%2B%20Android-lightgrey" alt="Tested: Windows + Android">
<img src="https://img.shields.io/badge/silicon%20intelligence-is%20not%20the%20clerk-ffa02e" alt="Silicon intelligence is not the clerk">
</p>

A capacity ledger and glanceable widget for a Muse's home
(the Muse VPS). Muse only — it relies on Muse Spaces, the glanceable widget, and the Muse home layout.

<p align="center"><img src="assets/dashboard-screenshot.jpg" width="420" alt="The dashboard in use, with a custom portrait"></p>

<p align="center"><img src="assets/widget-screenshot.jpg" width="420" alt="The home-screen widget, with a custom portrait"></p>

<p align="center"><em>The shipped portrait slot defaults to Jolly
(above); these screenshots show a custom portrait in the same
slot. Swap in your own Muse's face.</em></p>

Most agent dashboards monitor usage: tokens spent, quota left, reset
times. This one watches the home itself — total disk, how much is
used, and which clusters are growing (uploads, browser snapshots,
subagent rooms, delivered files, the memory tree). It is not
surveillance of the agent. It is care for the place the agent lives.

## The one design rule

**The agent is not the clerk. Zero tokens.** Measurement,
transport, and display must run without waking the agent — no
scheduled agent runs, no daily copying, nothing billed to the
agent's context. A script measures, a spreadsheet remembers, a
widget draws. The only agent run in the whole loop is the manual
sync the human presses in the display page — and that is exactly
why it stays manual. The agent builds it once and repairs it
when it breaks:

1. A systemd timer wakes a measurement script every six hours
   (05:59 / 11:59 / 17:59 / 23:59 local time — deliberately not
   00:00, because all-zero timestamps get read as invalid values by
   downstream tooling).
2. The script measures aggregate bytes only. No filenames, no paths
   leave the machine.
3. It POSTs one numeric row to a Google Apps Script endpoint, which
   appends it to a Google Sheets ledger.
4. A display surface (here: a Muse Space with a home-screen widget)
   reads the ledger and draws the ring, the clusters, and the trend.


## Tested environment

Built and verified on Windows (desktop web, for the Apps Script
deployment) and Android (the Muse app and home-screen widget).
Other environments — macOS, iOS, other widget hosts — are
untested; the measurement script and ledger should carry over,
but widget refresh behaviour in particular may differ.

## What the human has to do

The agent cannot do these parts — they need the human's own
accounts and approvals. Everything else is the agent's job.

1. **Connect Google Sheets** for the agent, and approve the
   connector when asked. The agent creates the ledger spreadsheet
   (one tab, the twelve column headers from "Ledger columns"
   below); you do not need to build it by hand.
2. **Deploy the Apps Script endpoint** in your own Google account:
   paste `apps-script/Code.gs`, fill in your spreadsheet ID and a
   random token, deploy as a web app (execute as me, access
   anyone), and run any function once in the editor to complete
   authorization — skip that and the first POST returns 403.
   Note: the Apps Script editor only exists in desktop web Sheets;
   the mobile app has no Extensions menu. Opening the desktop site
   from a phone browser may work, but that path is untested.
3. **Hand the web-app URL back** to the agent so it can fill in
   `config.json`. The library URL shown next to it is not needed,
   and the spreadsheet does not need to be shared with anyone.
4. **Approve app authorizations** when they pop up (connector
   access, repository creation if you publish your fork).
5. **Add the home-screen widget** on your phone, and press the
   manual "sync ledger" button in the Space main page when you
   want fresh numbers — sync is deliberately manual, so the agent
   never becomes the daily copying clerk. The widget redraws on
   its own about every 30 minutes (Android's floor), or instantly
   via the host widget's own refresh button.

## Pieces

- `measure_capacity.py` — one-shot measurement. `--dry-run` prints
  the row without sending. Refuses to send if the measured total is
  implausibly small or the workspace reads as zero (that means it
  measured the wrong home — under systemd, `HOME` may not be the
  agent's home; the path is hard-coded on purpose).
- `apps-script/Code.gs` — the endpoint. Deploy as a web app
  (execute as me, access anyone), fill in your spreadsheet ID and a
  random token. Run any function once in the editor to complete
  authorization, or the first POST will 403.
- `config.example.json` — copy to `config.json` (chmod 600) with
  your endpoint URL and the same token. Never commit the real one.
- `systemd/` — service + timer units. The service expects this
  project at `~/workspace/capacity-widget/` (so `config.json` and
  `measure.log` live beside the script); if you put it elsewhere,
  edit both `WorkingDirectory` and `ExecStart` to match. Replace
  every `YOUR_MUSE_HOME` (the agent's home directory name, e.g.
  what `ls /home` shows) and `YOUR_TIMEZONE` (an IANA name like
  `Asia/Taipei` or `America/New_York`) placeholder, copy the units
  to `/etc/systemd/system/`, run `systemctl daemon-reload`, then
  `systemctl enable --now muse-capacity-dashboard.timer`.

  **Confirmed pitfall (2026-12-20): a VM service restart wipes the
  installed units.** When the Muse VM restarts or is replaced, the
  system directory `/etc/systemd/system/` is reset, and the timer
  installed there disappears with it — measurements silently stop,
  while the canonical copies kept in the workspace survive. If the
  ledger timestamp stops advancing for more than six hours, this is
  the first thing to check. The fix is exactly the install step
  again: copy the service + timer units from the workspace copy back
  to `/etc/systemd/system/`, run `systemctl daemon-reload`, then
  `systemctl enable --now muse-capacity-dashboard.timer`.
- `assets/muse-mascot.svg` — Muse's default mascot face (Jolly),
  dot-matrix traced, for the display's portrait slot (833×820,
  transparent, `currentColor` with a bright-orange default). Swap
  in your own agent's portrait if you like; the personal portrait
  this project grew up with does not ship.

## What is not in this repo

The display Space itself. It is built by your Muse, not shipped
as code here, because a Space is created through the agent's own
tools. Ask your Muse to build a Space that reads the ledger
through the Google Sheets connector and shows: usage percent and
used/total as a ring, the cluster breakdown (nested, never
summed), a trend chart, the measurement history, a manual
"sync ledger" button, and a glanceable home-screen widget.
Sync must be replace-all against the ledger with implausible
rows rejected, and it must stay manual — no scheduled agent
sync, or the zero-token design is gone.

## Ledger columns

`measured_at_local, total_bytes, used_bytes, free_bytes,
used_percent, home_bytes, workspace_bytes, user_uploads_bytes,
your_files_bytes, browser_snapshots_bytes, agents_bytes,
memory_bytes`

Clusters overlap (workspace contains uploads, and so on). Display
them as nested, never summed.

## Lessons baked in

- A home-screen widget is a snapshot picture. Buttons drawn inside
  it cannot be tapped; tapping opens the app. Do not ship fake
  buttons. Manual sync in the main page plus the host's periodic
  redraw (Android floors widget updates at 30 minutes) is the
  honest shape.
- Sync display data as replace-all against the ledger, and reject
  rows with an implausible total, so a bad row can be deleted from
  the ledger and disappears everywhere.
- Pixel font + bright orange on deep gray is optional but
  recommended. It looks like the terminal the agent grew up in.

## License

MIT — see `LICENSE`. Use it, fork it, sell it, just keep the
copyright notice. Two things MIT does not cover: the Fusion
Pixel Font used in our display is SIL Open Font License 1.1
(check the license of any font you ship), and Jolly is Muse's
mascot — this license grants no rights in Meta's trademarks or
mascot; swap in your own portrait if that matters to you.
