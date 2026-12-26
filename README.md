# growth-makeyourmindup

**The outcome: people who subscribe to makeyourmindup because of something this
engine posted or got shared.** The number is new publication subscribers a week
from organic posts and shares, with nothing paid. Its target and weekly ladder
are in [`docs/NORTH_STAR.md`](docs/NORTH_STAR.md); the latest reading, the one
next step and every hold are in [`NOW.md`](NOW.md). A green run that posted
nothing has not moved it. Start every session with that next step.

The social media manager and distribution engine for makeyourmindup and
Krish's named personal accounts. It owns posting strategy, amplification,
authorised automatic posting, engagement preparation, live audits and
channel performance. It makes no asset and writes no caption.

**What the evidence shows.** Growth checks delivery and associates each
eligible placement with its own GA4 signup signals. The publication confirms
new subscribers. A scheduled post, a click and a signup signal each answer a
different question. The [referral guide](docs/REFERRAL-EVIDENCE.md) explains
the seven-day verdict, missing data and the limits of channel attribution.

| If you need to know… | Start here |
|---|---|
| What to check after the ideas pass review | [Weekly handoff](jobs/mix.md) and [maker holds](docs/MAKER.md#with-no-approved-mix) |
| Which placements can proceed | [Channel rules](docs/PUBLISHING-AUTHORITY.md#current-channel-rules) and [board decisions](docs/CONCEPT-MANIFEST.md#on-github-actions) |
| Whether a signup signal deserves credit | [Referral checks](docs/REFERRAL-EVIDENCE.md#how-a-post-earns-a-verdict) |
| What counts toward the weekly target | [Measurement](jobs/measurement.md) and [Substack source read](jobs/subscribers.md) |
| How to run the synthetic checks | [Offline reproduction](docs/REFERRAL-EVIDENCE.md#reproduce-without-credentials) |
| How to verify a merge and its closeout | [Checks before and after merging](docs/VALIDATION.md) |
| What good looks like for each part, and what to change next | [Quality manual](docs/QUALITY_MANUAL.md), before you change something to make it better |

Every other current document is in [Every current document](#every-current-document), below.

[The ownership and handoff contract](docs/ENGINE-BOUNDARY.md)
keeps those responsibilities separate. Growth preserves evidence, tracks
each placement and fits human review into 20 minutes a day, 30 on Sunday. Krish
approves creative, positioning, bio and pinned-content changes. Weekly live
browser audits may repair existing metadata and subscription links under
the explicit scoped authority in AGENTS.md. Other publication stays gated.

**26 November 2026 (Ruling, Krish; `CHANGES.md`).** "I believe that growth should move all asset production to
Content Engine." Content-engine makes every asset (hero pieces, carousels, memes, Substack Notes images and copy, captions and titles per channel, covers, thumbnails, cuts and the weekly edition package) and hands Growth finished, approved assets with captions in the piece manifest; growth-makeyourmindup grows the channel: posting, scheduling in Buffer, the edition's Substack placement, distribution, the subscribe route, measurement, learning, mix.json and experiments, and reports performance back. Production runs in content-engine's v5 Library
(`python scripts/covers/make_covers.py <piece> --out <folder>` for covers and thumbnails,
`python scripts/library/make_piece.py <piece> --set <set>` for carousels). The Canva lane (27 October) and this
repository's renderer, piece kits (13 November, R126) and caption writer (19 November) are retired and deleted;
`tests/test_production_boundary.py` fails if one comes back (`docs/ENGINE-BOUNDARY.md`, "26 November 2026").

**The four engines (since 5 November 2026).** The work runs one engine per
session: Acquisition, Engagement, Publishing, and Measurement and
Allocation ([Four engines](#four-engines) below; AGENTS.md, "Four engines").
Make Your Mind Up outreach (shows, newsletters, creators, editorial
features, swaps and partners) is this engine's, owned by Acquisition, and
social engagement is Engagement's. Krish enacts both in his own Codex
sessions on the exact payload he approves; only Mindmake's outreach stays
with Control Center (AGENTS.md, "Outreach for Make Your Mind Up"). They
started beside the PC automations, the daily heartbeat
([jobs/daily-growth.md](jobs/daily-growth.md)) and the GitHub workflows, and no
date for ending that overlap is recorded.

## What this engine gives Krish

- **Approval for the exact placement.** Match the current plan, the board’s
  approved options and the finished files. Verify the New York day, account
  and format again before release. A weekly plan cannot lift a channel hold.
- **A weekly reading of signup signals.** The [Sunday learner](engine/run/learn.py)
  uses the latest mature New York week. It applies the same GA4 rule as
  Measurement and keeps engagement as supporting evidence. Only sufficiently
  measured mix posts can change a lane’s weight through the existing
  [learning rule](docs/MIX.md#learning).
- **What it should do with that every Sunday:** tell content-engine and Krish which kind of idea to chase next,
  from that learn file and the latest `docs/reviews/*-what-works.md` review.

## Four engines

Krish opens a Codex session with "Run Acquisition", "Run Engagement", "Run
Publishing" or "Run Measurement". That session is that engine only and
follows its job file: [jobs/acquisition.md](jobs/acquisition.md),
[jobs/engagement.md](jobs/engagement.md),
[jobs/publishing.md](jobs/publishing.md) or
[jobs/measurement.md](jobs/measurement.md). Each engine's contract is
`engines/<name>.json`; its committed, privacy-safe records are
`engines/records/<name>.jsonl`; exact words, recipients, post URLs and
session links stay in the ignored `.scratch/engines/`. The spec is
[docs/reviews/2026-11-05-growth-engine-review.md](docs/reviews/2026-11-05-growth-engine-review.md).

```powershell
python growth.py engine start NAME [--session LINK]
python growth.py engine check
python growth.py engine show NAME [ID]
python growth.py engine history NAME ID
python growth.py engine handoff FROM TO --what TEXT --why TEXT [--link ID]
python growth.py engine done NAME ID --note TEXT [--next TEXT]
python growth.py engine close NAME --learnings FILE
python growth.py engine session set|show|clear ENGINE [LINK]
```

`start` shows Krish's open instruction first (`krish_instruction`, below),
then recovers the queue, inbound handoffs and the last sessions' learnings;
with `--session` it also records this session's own link.
`handoff` prints the question for Krish ("Do you have a session running for
the X engine? ...") and the exact message for that session. `done` on a
handoff prints the report-back for the session that sent it. `close`
refuses to close without specific "better next time" learnings, and takes
an `instruction_ack` when the session acted on his instruction.

## Lanes: what runs alone and what needs Krish

[docs/LANES.md](docs/LANES.md) says, in plain words, what runs on its own
(L0 GitHub Actions), what waits for one press in Control Center (L2) and
what waits for Krish's hands (L3: LinkedIn, the Buffer plan, one-time set-up
in [docs/SETUP-ONCE.md](docs/SETUP-ONCE.md)). GitHub Actions runs eleven
engine workflows: control-center, release, measure, keys, handoff, check,
mix-plan ([docs/MIX.md](docs/MIX.md), "Built by a job"), maker ([docs/MAKER.md](docs/MAKER.md)), ledger, learn
([docs/MIX.md](docs/MIX.md), "Learning") and discoverability (Mondays,
`engine/run/discoverability.py`), plus three housekeeping workflows:
auto-merge, branch-sweep and stray-guard (AGENTS.md, "No branch is ever left
unmerged"). There
are no Claude routines and no Claude schedules of any kind (Krish, 29 Oct
2026): a new schedule is a GitHub Actions job. His one exception that day is
the daily credits session in `lanes.json` (`claude_sessions`,
[docs/CREDITS.md](docs/CREDITS.md)). Making Buffer drafts from content-engine's
finished assets and captions is done by the maker, sessions and the automations on Krish's PC
(below) under the same walls; every asset and caption is content-engine's, and follows
[docs/TASTE.md](docs/TASTE.md). Only the GitHub
runner (a repository secret) and Krish's PC (a file, for Codex workspace
runs) hold the Control Center engine key ([docs/KEY.md](docs/KEY.md)); a
Claude session reads Control Center through its connector.

## Weekly channel audit

[docs/CHANNEL-AUDIT.md](docs/CHANNEL-AUDIT.md) records the accepted brief,
authority and browser workflow. [jobs/channel-audit.md](jobs/channel-audit.md)
is the executable agent job. Initial coverage is profiles, pins and 30 days
of posts; subsequent runs use per-account complete checkpoints and revisit
older work still getting attention. `growth.py audit` guards edit scope and
journals browser intent/readback; it does not itself drive a browser.
The weekly slot is Saturday 12:00 Europe/London, following this Codex chat.
It needs the host online and account access in its available browser.

The growth-repository upgrade is complete. Control Center's brief for this
engine is [docs/CONTROL-CENTER-BRIEF.md](docs/CONTROL-CENTER-BRIEF.md), which
supersedes [docs/CONTROL_CENTER_HANDOFF.md](docs/CONTROL_CENTER_HANDOFF.md).
The channel audit and exact next actions are in
[docs/CHANNEL_PLAYBOOK.md](docs/CHANNEL_PLAYBOOK.md). Validation evidence and
access limits are in [docs/VALIDATION.md](docs/VALIDATION.md).

Start with `AGENTS.md`, then `PLAYBOOK.md`, `BROWSER.md` and the named job.
`channels.json` inventories the surfaces, `journeys.json` maps the useful
paths, `hooks.json` contains testable house hypotheses, and
`experiments.json` holds unstarted experiment templates.

## Verify locally

Python 3.9 or newer. Standard library only. These commands work in Windows
PowerShell and need no key, social login or external write:

```powershell
python growth.py doctor --offline
python growth.py --self-test
python growth.py dry-run
python growth.py closeout check
```

Read the public feed through the same acceptance flow:

```powershell
python growth.py dry-run --live --out .scratch/public-check
python growth.py pieces --days 21 --full
python growth.py discover --days 21
```

Local records go in ignored `.scratch/`. Fixtures are visibly test data.
No live campaign is generated or published by the acceptance flow.

## Every current document

| Read | For |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Krish's rulings and the rules for any session. It wins over every page below |
| [`BROWSER.md`](BROWSER.md), [`PLAYBOOK.md`](PLAYBOOK.md) | What may be done in a signed-in browser; how growth is planned |
| [`docs/V5-REBRAND.md`](docs/V5-REBRAND.md) | The publication's promise, look and names. It wins on all three |
| [`docs/PUBLISHING-AUTHORITY.md`](docs/PUBLISHING-AUTHORITY.md) | What may be drafted, scheduled or posted on each channel today |
| [`docs/ACCOUNT-VOICE.md`](docs/ACCOUNT-VOICE.md), [`docs/PERSONAL-ACCOUNTS-GATE.md`](docs/PERSONAL-ACCOUNTS-GATE.md) | Who is speaking on each account; who drafts for Krish's own |
| [`docs/ENGINE.md`](docs/ENGINE.md), [`docs/LANES.md`](docs/LANES.md), [`docs/RUN.md`](docs/RUN.md) | How the engine works; what runs alone and when; what a run session reads first |
| [`docs/MIX.md`](docs/MIX.md), [`docs/MAKER.md`](docs/MAKER.md), [`docs/CONCEPT-MANIFEST.md`](docs/CONCEPT-MANIFEST.md) | The week's plan; how it becomes drafts; how an approval is read |
| [`docs/REFERRAL-EVIDENCE.md`](docs/REFERRAL-EVIDENCE.md), [`docs/VALIDATION.md`](docs/VALIDATION.md) | When a post earns credit for a subscriber; the checks around a merge |
| [`docs/SUBSCRIBE-ROUTE-TEST.md`](docs/SUBSCRIBE-ROUTE-TEST.md) | The ten-minute walk the counted subscribe link must pass before it is switched on |
| [`docs/ENGAGEMENT-LOOP.md`](docs/ENGAGEMENT-LOOP.md), [`docs/FOLLOWER-GROWTH.md`](docs/FOLLOWER-GROWTH.md) | Replies and comments; the daily channel routine |
| [`docs/CHANNEL-AUDIT.md`](docs/CHANNEL-AUDIT.md), [`docs/CHANNEL-TASKS.md`](docs/CHANNEL-TASKS.md), [`docs/CHANNEL_PLAYBOOK.md`](docs/CHANNEL_PLAYBOOK.md) | The weekly profile audit; which specialist does what; a checklist for each channel, search and AI answers |
| [`docs/DISCOVERABILITY.md`](docs/DISCOVERABILITY.md) | How findable the site is, and the site fixes Growth may propose |
| [`docs/ENGINE-BOUNDARY.md`](docs/ENGINE-BOUNDARY.md), [`docs/OPERATING_MODEL.md`](docs/OPERATING_MODEL.md) | What content-engine owns; the pipeline and the ledger (its sections 4 to 6 are dated) |
| [`docs/ASSET-STORAGE.md`](docs/ASSET-STORAGE.md), [`docs/SESSION-HANDOVER.md`](docs/SESSION-HANDOVER.md), [`docs/TASTE.md`](docs/TASTE.md) | Where finished posts are filed; how a fresh session picks up; what to read before writing |
| [`docs/GET-GOING.md`](docs/GET-GOING.md) | The build list behind "Get going" |
| [`docs/KEY.md`](docs/KEY.md), [`docs/SETUP-ONCE.md`](docs/SETUP-ONCE.md), [`docs/CREDITS.md`](docs/CREDITS.md) | Which key is where; the steps only Krish can do; the daily credits session |
| [`docs/CONTROL-CENTER-BRIEF.md`](docs/CONTROL-CENTER-BRIEF.md), [the protocol](docs/control-center/ENGINE-PROTOCOL.md) | What Control Center asks of this engine, and its own copy of the protocol |
| [`docs/BRAND-KIT.md`](docs/BRAND-KIT.md), [`docs/CAROUSEL-STANDARD.md`](docs/CAROUSEL-STANDARD.md) | Pointers: both belong to content-engine |
| `jobs/`, `crew/registry.json`, [`social/README.md`](social/README.md), [`knowledge/README.md`](knowledge/README.md) | One brief for each job; the specialists and their cards; channels, formats and lessons; the growth doctrine |
| `invariants/failures.json` | Every fault that got through, with the test that stops it now or a status that says none does |

Records, for how things came to be: `CHANGES.md`, `docs/history/`, `docs/plans/`, `docs/reviews/`, `docs/briefs/`,
`docs/research/`, `docs/ai-answers/`, `docs/CHANNEL-AUDIT-VALIDATION.md` and `research.md`. Superseded:
`docs/CONTROL_CENTER_HANDOFF.md`.

## Prepare work

See [docs/ENGINE.md](docs/ENGINE.md) for the input shape and workflow.
`prepare` requires evidence and review metadata; `check` catches source
reference errors, literal quote mismatches, house rules and platform limits.
It cannot prove a paraphrase is true. Compare the claims with the source.

```powershell
python growth.py prepare .scratch/input.json --out .scratch/envelope.json
python growth.py check .scratch/envelope.json
python growth.py queue .scratch/envelope.json --out .scratch/queue.json
python growth.py export .scratch/envelope.json --out .scratch/legacy-pack.json
python growth.py post .scratch/envelope.json
```

The last command is a dry run. No Control Center write happens without
`--deliver`, which is reserved for a separately authorised scheduled run.
An interactive session never delivers packs or changes Control Center.
The supported legacy API drops rich metadata, so full records stay local
until the handoff is implemented. No database fallback exists.

## Reporting to Control Center

Every scheduled job starts with `python growth.py cc start --job KIND --deliver`
and ends with `python growth.py cc finish --job KIND ... --deliver`: the growth
engine protocol loop (attempt, directive, report with a digest readback,
decisions, attempt end). Each selected post or comment draft goes to Krish as
a proposal with its exact words. Pitches, partners and swaps never go to
Control Center: `cc finish` holds them, because Make Your Mind Up outreach is
this engine's own. The loop itself never posts or sends; only an approved
go-live does, through the go-live step. Without `--deliver` both are
local dry runs. Control Center also wakes `.github/workflows/control-center.yml`
every morning; that runner checks the engine offline and reports what it can
see. Details: [docs/ENGINE.md](docs/ENGINE.md), "Reporting to Control Center",
and [docs/CONTROL-CENTER-BRIEF.md](docs/CONTROL-CENTER-BRIEF.md).

**Krish's instruction** (protocol 1.20.0). Krish can give this engine his
next best action from Control Center (the Engine drawer's Instruct). It comes
in the directive as `krish_instruction` and is never an approval: the walls
stay where they are. The runner acks it `received` by id; when it wakes the
runner a second time in a day, that run reports under its own `--wake`
run_id and is named "control-center instruction wake", which the 05:40 UTC
backup never mistakes for the morning push. `cc start` prints it first and
keeps it in the ignored `.scratch/cc/`; the job acts on it first and ends
with `cc finish --ack started|done|blocked --ack-line "..."`. The four engine
sessions see the same local copy at `engine start` and record what they did
with it at `engine close` (`instruction_ack`), and the next workspace job's
`cc finish` reports that ack. His words never reach a commit, a public log or
a report. Every report that pulls the directive also carries this engine's
state (priorities, obsessions and next steps), each left out when empty.
Details: AGENTS.md, "His instruction", and docs/ENGINE.md, "Krish's
instruction and the engine's state".

```powershell
python growth.py cc finish --job daily --envelope .scratch/daily.json --queue .scratch/queue.json
python growth.py cc runner
```

## Existing runtime

There are eleven scheduled job definitions in `automations.json`. Ten run on
Krish's PC (`lanes.json`); the eleventh, the weekly
[market watch](jobs/market-watch.md), runs on the worker (Ruling, Krish,
2026-12-26). Of the ten, nine were kept until W46, which ended on 15
November 2026; whether any of them still runs on that PC was not verified on 21
December. The tenth, the weekly
Substack read ([jobs/subscribers.md](jobs/subscribers.md)), was added on 12
November 2026 and stands, because only his signed-in browser can read
Substack (Ruling, Krish, 2026-11-12: the engine reads subscribers every week
and judges posts by subscribers, not engagement). The ninth, the weekly
answer piece, was added on 21 October 2026. Krish creates a new one in
Codex by saying "create the automations" again, which updates the existing
ones and adds the new one. The weekly conversion slot now runs the channel
audit at Saturday 12:00 `Europe/London`; all other times are in
`America/New_York`; use the scheduler's named timezone so daylight-saving
changes follow New York, rather than storing a one-time local conversion.

| Job | Time (New York unless stated) | Prompt |
|---|---|---|
| Numbers | daily 06:00 | `Run jobs/numbers.md as AGENTS.md says.` |
| Radar | daily 06:30 | `Run jobs/radar.md as AGENTS.md says.` |
| Subscribers (weekly Substack read) | Mon 06:15 | `Run jobs/subscribers.md as AGENTS.md says.` |
| Day pack | Mon/Wed/Fri 13:30 | `Run jobs/daily-pack.md as AGENTS.md says.` |
| Pitches | Tue 07:00 | `Run jobs/pitches.md as AGENTS.md says.` |
| Partners | Wed 07:00 | `Run jobs/partners.md as AGENTS.md says.` |
| Recommendations | Thu 07:00 | `Run jobs/swaps.md as AGENTS.md says.` |
| Answer piece | not scheduled on the PC since 26 December 2026: the daily runner names the question on Saturdays and content-engine writes the page | `Run jobs/answer.md as AGENTS.md says.` |
| Weekly channel audit / front door | Sat 12:00 Europe/London | `Run jobs/conversion.md as AGENTS.md says, starting with jobs/channel-audit.md.` |
| Report | Sun 07:00 | `Run jobs/report.md as AGENTS.md says.` |
| Market watch (on the worker) | Fri 09:00 | `Run jobs/market-watch.md as AGENTS.md says.` |

`python growth.py doctor` separately checks public-feed and authenticated
Control Center read access. It does not prove signed-in social insights are
available. Those access states are captured per observation. Existing
`GROWTH_ENGINE_TOKEN` setup is described in `docs/KEY.md`; do not regenerate
an already configured secret. GitHub secrets cannot be read back.

content-engine and answers-engine (the AI-answers specialist, formerly
AEO-Engine) stay separate repositories. No WhatsApp, paid boosts or automated
outreach. Only the scoped existing-field audit repairs above may change social
content without a fresh approval.

A signed payload still has to pass the [current channel rules](docs/PUBLISHING-AUTHORITY.md#current-channel-rules).
X takes unscheduled drafts only. TikTok stays native. Threads and Notes
require separate approvals. A run session reads
`docs/RUN.md`.
