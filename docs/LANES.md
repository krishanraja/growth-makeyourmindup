# Lanes: what runs alone, what needs Krish

Every piece of work in this engine sits in one of three lanes: L0, L2
and L3. The lanes say who has to do something before it happens. The machine-checked list
is `lanes.json`; this page is the plain summary, and where the two differ,
`lanes.json` wins.

Checked on 21 December 2026: ten GitHub Actions workflows run in L0
(below); nine PC automations and the daily heartbeat were kept until W46,
which ended on 15 November (whether any still runs on Krish's PC is
unverified), and the weekly Substack read (`jobs/subscribers.md`) stands; the four
engine sessions (Acquisition, Engagement, Publishing, and Measurement and
Allocation) run only when Krish opens one ("The four engine
sessions" below); and Make Your Mind Up outreach and social engagement are
Krish's own hands in his Codex sessions (L3), never Control Center's.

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
| Release (`release.yml`): puts in Buffer's schedule exactly the posts Krish approved, checked byte for byte and on his own Buffer account, each about an hour before it is due (until then a No stops it). That is each day's go-live he approved (a go-live naming more than one New York day holds), and each post made from an idea and mock he approved in the week's mix plan, read back from Control Center (below). A post still scheduled after a No fails the run, so GitHub emails Krish. It holds a post whose words fail the copy lint or ask for the share, and every post on a Buffer route not yet recorded as passed: that route's one capability check goes through `run release` first. A route held after a provider rejection (today Buffer's TikTok short video, `social/tools/buffer.json`) gets no capability check until its recheck condition is met. Never LinkedIn | every 30 minutes | every 30 minutes |
| Measure (`measure.yml`): checks the keys, then reads how each post did and reports it to Control Center. Each post's verdict is the subscribers it brought: the GA4 sign-ups on its own tracked link over its first seven days; its engagement is kept beside it as supporting evidence only (Ruling, Krish, 2026-11-12). Its capabilities job rebuilds social/tools/buffer.json from Buffer's sent history (`growth.py run capabilities`: a route sent in the last 14 days is verified with that post's id and date, a route spam-flagged in them is held, a held route stays held); it commits only that file, and only once Krish signs decision 20 | every day 07:00, 13:00, 19:00 | 07:00, 13:00, 19:00 |
| Discoverability (`discoverability.yml`, [DISCOVERABILITY.md](DISCOVERABILITY.md)): reads how findable makeyourmindup.ai is and reports it to Control Center: the pages its sitemaps submit, read live; Google impressions and clicks by desk and the pages Google and Bing hold, once Control Center serves its search signals; AI citations by engine from answers-engine's research; and last week's new subscribers from search, AI assistants and the site, by Substack's own label. A part not served is unknown with its reason, never zero; the log never carries a number. It posts, submits, publishes and spends nothing | Mondays 07:41 | 07:41 |
| Learn (`learn.yml`): judges the posts of the latest week whose posts have all had their seven days by the subscribers they brought, joins each to its lane, runs `growth.py mix learn` and commits `lists/mix-learn/for-<next Monday>.json`, tallies and counts only, which next week's `mix plan` reads ([MIX.md](MIX.md), "Learning"). It posts, schedules and spends nothing | Sundays 10:30, before next week's plan is made | 10:30 |
| The handoff (`handoff.yml`): turns the Buffer drafts, week packet or week's mix plan a session or PC automation saved into one ask on Krish's list, after checking each draft against its hash, and records the review of each post made from an approved idea | when that maker wakes it | when that maker wakes it |
| The maker (`maker.yml`, [MAKER.md](MAKER.md)): turns the next New York day's posts from the ideas Krish approved in the week's mix plan into Buffer drafts with no due time, from the files content-engine made and the captions it wrote, word for word (Ruling, Krish, 2026-11-26: content-engine makes every asset), declares each caption's share and reviews it blind with the Anthropic API, and hands each off with its review, so release can schedule it. Only the approved files, checked by hash; one draft per idea, channel and week; never LinkedIn; it never writes a caption, schedules, publishes or deletes. With no approved mix for a week it makes nothing and asks Krish once that week (Ruling, Krish, 2026-11-12) | every day 04:30; by hand a dry run unless deliver is ticked | 04:30 |
| The ledger (`ledger.yml`): rebuilds `calendar/ledger.json` and `calendar/LEDGER.md`, one row per day per slot for the next 14 days, from content-engine's board and Buffer, read-only (`docs/OPERATING_MODEL.md` section 4). It keeps the two files as the run's artifact for 14 days and commits, posts, schedules and ticks nothing | every day 04:05, before the maker | 04:05 |
| The test suite (`check.yml`), which on main also folds each closeout note (`now-notes/`) into `NOW.md` and removes it (`engine/closeout.py`), moving NOW.md's oldest lines to `docs/history/LOG.md` to keep it under its byte cap | on every push and pull request; the fold on every push to main | on every push and pull request |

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

Release trusts only what it reads back from Control Center, each record by
its exact address and digest, Buffer itself and, for the week's mix press,
content-engine's board. It never trusts a file on the runner, a dispatch
payload or anything on Krish's PC.

- **A go-live.** His decision, then the go-live and its plan read back from
  their own reports by the digest he decided on.
- **The week's mix plan** (Krish, 29 Oct 2026: approve the idea and the
  mock). The handoff reports the plan as one ask, or in parts in order when
  a week passes 8,000 characters, each part with its ideas, claims and mock
  hashes, plus a record of which version is in force. Release reads them
  back, rebuilds every idea's hash, and applies his yes, his changed version
  or his No with the same code the Control Center runner uses. His No on any
  part stops the week; a newer plan he has not answered withdraws an older
  yes.
- **The board's mix press** (Krish, 30 Oct 2026: "approve the week's mix
  once, let Growth fill it"; R124). For the derived (filler) lane, his
  "Approve this week's mix" press on content-engine's Sunday board is the
  approval, read with `GROWTH_WRITEBACK_TOKEN`, and only on the hash of the
  mix Growth itself proposes (`docs/MIX.md`). No press holds quietly; his
  Control Center No still stops the week. Series go-lives are unchanged.
- **A post made from an approved idea.** The handoff records its review
  under the post's own hash. Release reads that record back by the exact
  hash, rebuilds the post from its Buffer draft, and schedules it only when
  it matches its idea (one of its channels and formats, only its mock files,
  its claim word for word), its review passes at that exact hash, and the
  channel's New York day still has room (four a day on Instagram, YouTube,
  TikTok and X, counting every post already scheduled in Buffer and each
  post he signed for that day). While the plan cannot be trusted or a No
  cannot be matched to its plan, every such post holds and the run fails,
  so GitHub emails Krish.
- **What it already did.** When every post of a go-live is done, release
  records that in Control Center, so the next run, on a clean machine, never
  acts on it again; it only checks that what is scheduled is still what he
  approved.

The North Star line in `NOW.md` is not made here. The "Growth: numbers"
automation on Krish's PC reads the Substack Growth sources page in his
browser, and `growth.py run northstar` turns that capture into the line.
GitHub Actions never reads Substack.

## There are no Claude routines (Krish, 29 Oct 2026)

Krish: "I want zero Claude routines. No Claude schedules of any kind in
this architecture". There is no L1 lane. A new schedule is a GitHub
Actions job in L0, never a Claude routine. The existing Codex automations on
Krish's PC (below) are kept as they are.

**The one exception** (Krish, 2026-10-29): "make an exception for
makeyourmindup". Exactly one Claude scheduled session is allowed, "Spend Make
Your Mind Up's prepaid credit share". Once a day it spends inside this
engine's prepaid credit share, reserving and settling each spend through
Control Center's connector, and it publishes, posts and sends nothing. Its
brief is `docs/CREDITS.md`. It is named in `lanes.json` (`claude_sessions`),
and `check_lanes` fails any other Claude session or routine.

## Who makes

Making is not a lane of its own, and since 26 November 2026 no asset or caption is made here: content-engine
makes them all. Buffer drafts of its finished assets and the week's packet are made by interactive sessions and by
the existing jobs on Krish's PC, under the same walls. The one other exception is the maker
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

The jobs on Krish's PC run only while his PC is on: the ten automations in
`automations.json` (their times are in `README.md`; the channel audit is
Saturday 12:00 London) and the 09:00 London daily heartbeat. Nine were kept
until W46, which ended on 15 November 2026; `lanes.json` names the L0 job that takes over each one, where
there is one. The tenth, the weekly Substack read (`jobs/subscribers.md`,
Mondays 06:15 New York), is `standing`: Substack has no public API, so only
his signed-in browser can read it, and no L0 job takes it over (Ruling,
Krish, 2026-11-12).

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
  2026-11-05). Outreach for this show (shows, newsletters, creators,
  editorial features, swaps and partners) is the Acquisition engine's, and
  social engagement is the Engagement engine's. Krish enacts both himself,
  in his own Codex sessions, in the browser or through connectors, and
  sends only after he approves the exact payload (sender, recipient,
  channel, subject, body and links). Scheduled jobs and sessions he is not
  driving only draft. None of it goes to Control Center; only Mindmake's own
  outreach, visibility, networking, events and partners stay there.

- **LinkedIn.** His own posts are his hands: he presses publish himself.
  Since 13 November 2026 growth-mindmake prepares them, not this engine
  (Ruling, Krish, 2026-11-13): this engine leaves no LinkedIn draft in
  Buffer or anywhere else.
- **The Buffer plan.** Buying, keeping or stopping a paid Buffer plan is
  spending, so it is his.
- **One-time set-up.** Keys, step by step in
  [SETUP-ONCE.md](SETUP-ONCE.md).
