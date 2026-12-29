# Lanes: what runs alone, what needs Krish

Every piece of work in this engine sits in one of three lanes: L0, L2
and L3. The lanes say who has to do something before it happens. The machine-checked list
is `lanes.json`; this page is the plain summary, and where the two differ,
`lanes.json` wins.

Checked on 26 December 2026: eleven GitHub Actions workflows run in L0
(below); eleven automations are defined and none is created on Krish's PC any more
("The automations" below); the four
engine sessions (Acquisition, Engagement, Publishing, and Measurement and
Allocation) run only when Krish opens one ("The four engine
sessions" below); weekly Make Your Mind Up outreach candidates are sent to
Control Center for tracking and management (Ruling, Krish, 2026-12-29);
and outreach messages and social engagement stay Krish's own hands (L3).

## Times

London and UTC are the same clock from 25 October 2026 to 28 March 2027.
In British Summer Time (from 28 March 2027) London is one hour ahead, so
every London time below moves one hour later.

## L0: runs alone, as code in GitHub Actions

Nobody has to be awake or online for these.

| What | When (UTC) | When (London, winter) |
|---|---|---|
| The Control Center runner (`control-center.yml`): reads the day's instructions, checks the engine, sends the report, reads Krish's answers | every day 05:10, when Control Center wakes it; a backup at 05:40 runs only if that run has not worked today | 05:10, backup 05:40 |
| The key check (`keys.yml`): checks that both keys still work. A refused or missing key fails the run, so GitHub emails Krish | every day 06:50 | 06:50 |
| Release (`release.yml`) checks the exact board decision, current version, account, format, due time, review and [channel limits](PUBLISHING-AUTHORITY.md#current-channel-rules) before scheduling. A scheduled post that survives a decline fails the run. | every 30 minutes | every 30 minutes |
| Measure (`measure.yml`) reports [seven-day signup signals](REFERRAL-EVIDENCE.md) to Control Center. The publication confirms actual subscribers. The capabilities job checks the last 14 days of Buffer history and can update `social/tools/buffer.json`. A past success cannot lift a channel restriction. | every day 07:11, 13:11, 19:11 | 07:11, 13:11, 19:11 |
| Discoverability (`discoverability.yml`, [DISCOVERABILITY.md](DISCOVERABILITY.md)): reads how findable makeyourmindup.ai is and reports it to Control Center: the pages its sitemaps submit, read live; Google impressions and clicks by desk and the pages Google and Bing hold, once Control Center serves its search signals; AI citations by engine from answers-engine's research; and last week's new subscribers from search, AI assistants and the site, by Substack's own label. A part not served is unknown with its reason, never zero; the log never carries a number. Its second job fails when the newest subscriber reading is over fourteen days old, so GitHub emails Krish. It posts, submits, publishes and spends nothing | Mondays 07:41 | 07:41 |
| Learn (`learn.yml`) applies the same evidence rules to the latest mature week, joins qualifying posts to their mix lanes and saves counts in `lists/mix-learn/for-<next Monday>.json` for the [next mix](MIX.md#learning). An empty week gives no verdict. | Sundays 10:30, before next week's plan is made | 10:30 |
| The weekly plan (`mix-plan.yml`): reads content-engine's weekly package from its board, builds the week's plan with no model and puts it on Krish's list. On Mondays it reads the same week once more. On Sundays, with no package and no plan, or with no finished asset, it posts one hold naming content-engine and fails, so GitHub emails Krish | Sundays at 14:23, Mondays at 19:23, and when a package is sent to it | 14:23 |
| The handoff (`handoff.yml`): turns the Buffer drafts, week packet or week's mix plan a session or PC automation saved into one ask on Krish's list, after checking each draft against its hash, and records the review of each post made from an approved idea | when that maker wakes it | when that maker wakes it |
| The [maker](MAKER.md) checks eligible slots today and tomorrow in New York. It uses Content Engine’s approved files and captions, checks sharing and blind review, then hands off each eligible draft without a due time. With no approved mix it drafts nothing. [Notices depend on the week](MAKER.md#with-no-approved-mix). | every day 04:30, when Control Center wakes it, with a backup at 04:33; dry by default on manual runs | 04:30, backup 04:33 |
| The ledger (`ledger.yml`): rebuilds `calendar/ledger.json` and `calendar/LEDGER.md`, one row per day per slot for the next 14 days, from content-engine's board and Buffer, read-only (`docs/OPERATING_MODEL.md` section 4). It keeps the two files as the run's artifact for 14 days and commits, posts, schedules and ticks nothing | every day 04:05, before the maker | 04:05 |
| The test suite (`check.yml`), which on main also folds each closeout note (`now-notes/`) into `NOW.md` and removes it (`engine/closeout.py`), moving NOW.md's oldest lines to `docs/history/LOG.md` to keep it under its byte cap | on every push and pull request; the fold on every push to main and every hour at :23 | the same |

No job or session here makes a carousel, a meme, a Notes image or any other asset: content-engine makes every one
(Ruling, Krish, 2026-11-26: content-engine makes every asset; content-engine's v5 Library (`python scripts/covers/make_covers.py <piece> --out <folder>` for covers and thumbnails, `python scripts/library/make_piece.py <piece> --set <set>` for carousels)). The Saturday art-direction workflow, which ran Codex on an API key,
is retired.

Of the lanes, only this one holds the Control Center engine key, as a
GitHub repository secret. The one other copy is the file on Krish's PC that
the PC automations use for Codex workspace runs (`docs/KEY.md`). No Claude
session holds it.

Art direction, the L0 job that ran Codex to write piece kits, is retired with the kits (13 and 26 November 2026);
no job here holds `OPEN_AI_API_KEY`.

### How release reads what Krish approved

Read the exact Control Center reports, the board decision and the Buffer
draft. A dispatch or local file cannot substitute for those records.

- **A go-live.** Match the go-live and its parent plan to the decisions by digest.
- **The weekly mix.** Check the version in force, all parts, slots, claims,
  mock hashes and stops. A decline on any part stops the week. Check
  [individual approvals and any earlier weekly decision](CONCEPT-MANIFEST.md#on-github-actions)
  against the options actually proposed. Use the board’s current day for a moved item.
- **A derived post.** Rebuild it from the draft and check the exact review,
  approved concept, day, format, files, claim and remaining daily capacity.
  The [channel rules](PUBLISHING-AUTHORITY.md#current-channel-rules) still apply.
  The separate `week_schedule` path remains off in [autorelease](../engine/run/autorelease.py).
- **What it already did.** When every post of a go-live is done, release
  records that in Control Center, so the next run, on a clean machine, never
  acts on it again; it only checks that what is scheduled is still what he
  approved.

For the weekly target, use [the Substack source read](../jobs/subscribers.md).
Keep a Control Center count of notification emails labelled separately.
Never add the two or convert GA4 signals into confirmed subscribers.

## There are no Claude routines (Krish, 29 Oct 2026)

Krish: "I want zero Claude routines. No Claude schedules of any kind in
this architecture". There is no L1 lane. A new schedule is a GitHub
Actions job in L0, never a Claude routine. What is left of the older Codex automations
is below, under "The automations".

**The one exception** (Krish, 2026-10-29): "make an exception for
makeyourmindup". Exactly one Claude scheduled session is allowed, "Spend Make
Your Mind Up's prepaid credit share". Once a day it runs the Apify research a
decision needs inside this engine's prepaid credit share, reserving and
settling each run through Control Center's connector, and it may put one costed
idea for a paid shot on a piece before content-engine makes that piece's
production plan. It makes nothing for the channel (Ruling, Krish, 2026-11-26),
and it publishes, posts and sends nothing. Its
brief is `docs/CREDITS.md`. It is named in `lanes.json` (`claude_sessions`),
and `check_lanes` fails any other Claude session or routine.

## Who makes

Making is not a lane of its own, and since 26 November 2026 no asset or caption is made here: content-engine
makes them all. Buffer drafts of its finished assets and the week's packet are made by interactive sessions, under
the same walls. The one other exception is the maker
(`maker.yml`, `docs/MAKER.md`): an L0 job that drafts each day's posts from
ideas he already approved, with content-engine's files and captions, and hands them off in the same
run. It is the one L0 job that calls a model (the Anthropic API, for each caption's share declaration and its
blind review, never to write words; Krish kept model jobs in L0, 29 October). It keeps the walls below, except that, as L0
code, it reads Control Center with the engine key and records its drafts
through the handoff's own code instead of a dispatch:

- Making leaves drafts and proposals only: it never publishes, schedules,
  sends, deletes or spends. A Buffer post is saved with `saveToDraft: true`
  and no due time; only `release.yml` schedules, and only what Krish
  approved. The weekly audit's scoped repairs are in `AGENTS.md`.
- No session holds the Control Center engine key. A maker reads Control
  Center through its connector, and calls no Control Center write tool but
  `report_to_taste_engine` (`docs/TASTE.md`). Every taste read follows
  `docs/TASTE.md`.
- No figures, words or ids in this public repository.
- To propose what it saved, a maker wakes the handoff with a
  `repository_dispatch` (`growth-go-live-manifest`, `growth-week-packet`,
  `growth-make-piece` or `growth-mix-plan`; the payloads are in
  `engine/run/handoff.py`). The runner checks every draft against its hash
  before Krish sees it. A post made from an approved idea goes in the
  go-live manifest with its idea and its review; it is never asked again.

### The automations

`automations.json` holds eleven job definitions; their times are in `README.md`. No
session creates one on Krish's PC: the Codex app there uses Heartside's accounts
(Ruling, Krish, 2026-11-16).

- **Two belong on the worker** and are `standing`. The market watch
  (`jobs/market-watch.md`, Fridays 09:00 New York) reads public pages and drafts nothing.
  The weekly Substack read (`jobs/subscribers.md`, Mondays 06:15 New York) needs a
  signed-in browser, because Substack has no public API (Ruling, Krish, 2026-11-12).
  Neither has a schedule yet.
- **Nine were kept until 15 November 2026** and have had no ruling since. On 26 December
  2026 no commit to `lists/` since 16 November came from any of them, and Control Center's
  activity log for 19 to 21 and 24 to 26 December names none. That does not prove their
  tasks are gone from the PC. Newer jobs do the main work of two: `measure.yml` the
  numbers, and the daily runner with content-engine the answer piece. One duty has no
  newer job: the numbers job was also to file Krish's kept chat lines with the key on the
  PC (`engine/backstop.py`).
- **The daily heartbeat still runs** (`jobs/daily-growth.md`, 09:00 London). The activity
  log shows it in the Codex app on 26 December 2026, looking for editors to approach.
  Whether to stop it and the nine is Krish's decision.

### The four engine sessions (built 5 November 2026)

Four Codex sessions run on request, never on a schedule. Each is in
`lanes.json` `automations` with `source` `engine-session` and `status`
`on-request`, checked by `engine/run/invariants.py`. A session Krish opens
with one of these requests is that engine and nothing else (`AGENTS.md`,
"Four engines"):

| Krish says | Job | First command |
|---|---|---|
| Run Acquisition | `jobs/acquisition.md` | `python growth.py engine start acquisition` |
| Run Engagement | `jobs/engagement.md` | `python growth.py engine start engagement` |
| Run Publishing | `jobs/publishing.md` | `python growth.py engine start publishing` |
| Run Measurement | `jobs/measurement.md` | `python growth.py engine start measurement` |

Work another engine owns goes through `growth.py engine handoff FROM TO`;
`engine done` closes a record; `engine session set|show|clear` keeps
Krish's session links in the ignored `.scratch/engines/sessions.json`; and
every session ends with `growth.py engine close NAME --learnings FILE`. They
make under the same walls as every other maker. They started in a
shadow week beside the PC automations, the heartbeat and every L0 job, and no
end to it is recorded.

### Next week's mix plan (21 December 2026)

`jobs/mix.md` is the written step that builds next week's mix plan and sends it through the handoff, so Krish has a
mix to approve. A publication session runs it on request, by Sunday; it is in `lanes.json` with `source`
`engine-session` and `status` `on-request`, because there are no Claude schedules here. When a week has no plan the
maker says so and names this job (`docs/MAKER.md`, "With no plan at all").

### The weekly edition's Substack step (25 November 2026)

`jobs/edition.md` is a Codex job on the worker (Ruling, Krish, 2026-11-25:
Codex keeps only the weekly edition's Substack editor step; Claude schedules
in Buffer). It is written and switched off. `automations.json` has no field
that holds an entry off, so the job is in `lanes.json` `automations` with
`source` `worker` and `status` `off-until-krish`, checked by
`engine/run/invariants.py`, and in no `automations.json` entry until Krish
turns it on.

## L2: waits for Krish's eyes (one press in Control Center)

These wait on his one list in Control Center. Each is one press: yes, change
it first, or no. They wait until he opens the list.

- **The Sunday sign-off.** The week's packet, from whoever plans the week.
- **A piece's publish board.** The article, its pictures and its video
  recordings. Once he approves the board, the smaller posts made from that
  piece (Substack Notes, Threads, X, Instagram, Facebook, YouTube, TikTok,
  Stories) go out without asking him post by post (Ruling, Krish, 27 Oct
  2026). For the first four weeks, until 29 November 2026, each batch of
  those posts is still shown to him first.
- **New kinds of post.** Carousels, memes and any kind he has not approved
  before. He sees each one. Their words are plain English, human and humble.
- **A quick idea.** Each idea he drops in Buffer Ideas comes back as a
  preview for one press.

## L3: waits for Krish's hands

Only he can do these. Nothing in L0 or L2, and no session he is not driving,
does them for him.

- **Make Your Mind Up outreach and social engagement** (Ruling, Krish,
  2026-12-29 for outreach routing; social engagement still 2026-11-05).
  Outreach for this show (shows, newsletters, creators, editorial features,
  swaps and partners) is still drafted by the Acquisition engine, and
  weekly outreach candidates are sent to Control Center for tracking and
  management. Social engagement is the Engagement engine's. Outreach
  messages are drafts that Krish sends himself, after he approves the exact
  payload (sender, recipient, channel, subject, body and links). Scheduled
  jobs and sessions he is not driving only draft.

- **LinkedIn.** His own posts are his hands: he presses publish himself.
  Since 13 November 2026 growth-mindmake prepares them, not this engine
  (Ruling, Krish, 2026-11-13): this engine leaves no LinkedIn draft in
  Buffer or anywhere else.
- **The Buffer plan.** Buying, keeping or stopping a paid Buffer plan is
  spending, so it is his.
- **One-time set-up.** Keys, step by step in
  [SETUP-ONCE.md](SETUP-ONCE.md).
