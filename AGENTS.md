# The makeyourmindup growth engine

<!-- north-star:start -->
## North Star: read it first, every session

This repository's North Star is [`docs/NORTH_STAR.md`](docs/NORTH_STAR.md): an ambition Krish set that is not reached yet.

- Read it before any work, every session.
- Before you start, say which part of it the task moves. If it moves nothing, say so first and let Krish decide.
- Prefer the work that moves it furthest, and close by noting what moved.
- Check the North Star number and its urgency (U1 to U5) on the first line under "Where it is right now" in `NOW.md`, and push at the intensity [the harness contract](https://github.com/krishanraja/ai-harness/blob/main/contract/north-star-metric.md) sets for that level. Update it whenever you can measure it; a number nobody measures is U4.
- Only Krish changes it.
<!-- north-star:end -->

**What every session is for:** more new subscribers from posts and shares. Start
with the Next line in `NOW.md`: do it, or clear what blocks it. When the block is
Krish's, name the exact press and the proof that closes it. Work that only keeps
the engine green comes second. Finish with what moved the number, or say that
nothing did.

Before you change something to make it better, read its part in [`docs/QUALITY_MANUAL.md`](docs/QUALITY_MANUAL.md).
When something gets through, add it to `invariants/failures.json` with the test that stops it.

## No branch is ever left unmerged (Ruling, Krish, 2026-11-26)

Krish, 26 Nov 2026: "ensure stray branches may NEVER ever be left unmerged". Every session reads the open pull
requests before it starts (`gh pr list --state open`), so it never works blind to unmerged work, and ends with its
branch either merged (a ready pull request, never a draft left behind) or deleted. The stray guard
(`.github/workflows/stray-guard.yml`, every hour) enforces it: it deletes merged branches and branches whose pull
request was closed, opens a pull request for any branch idle six hours without one, marks drafts idle a day ready,
merges every ready pull request once every check on its head commit is green, whatever its name, and lists whatever it
cannot land in one issue, "Stray branches and pull requests". A red pull request on that list is fixed or closed the same day.

## makeyourmindup v5: read `docs/V5-REBRAND.md` first (Rulings, Krish, 25 and 26 November 2026)

Krish locked the v5 look on 25 Nov ("s3h is great, lock v5") and asked that this engine carry all of the rebrand's work. `docs/V5-REBRAND.md` says what changed: the look and what is retired, the promise ("AI news for the creative industries, every morning."), no series names on new surfaces, the Saturday edition going to all subscribers ("substack weekly should be sent to ALL subscribers"), nothing sending until the Substack branding is v5, content-engine making every asset, and the social profiles and ManyChat work in flight. Where an older section below disagrees on the look, the copy or who makes what, that file wins.

**Current (5 November 2026).** The work runs as four engines, one per session: read "Four engines" below before anything else. Make Your Mind Up outreach is this engine's and social engagement is the Engagement engine's; Krish enacts both in his own Codex sessions on the exact payload he approves, and only Mindmake's outreach stays with Control Center ("Outreach for Make Your Mind Up" below). The existing automations, `jobs/daily-growth.md` and the GitHub workflows started beside the engines, and no date for ending that overlap is recorded. Krish's personal LinkedIn is growth-mindmake's since 13 November 2026, not this engine's ("Krish's personal LinkedIn is growth-mindmake's" below). Older sections below stay as dated evidence; where an older section says otherwise, this section and `docs/V5-REBRAND.md` win.

## Content-engine makes every asset; Growth grows the channel (Ruling, Krish, 2026-11-26)

His words: "I believe that growth should move all asset production to Content Engine. I see no point in having a
separate repository produce specific assets. How can you accomplish this and ensure that this is updated absolutely
everywhere and that there can be no confusion moving forward? This would leave growth in charge of simply growing the
channel." And: "I want everything to be one harmonious engine." On Canva: "Canva is crap so we don't use that anymore."

Content-engine makes every asset (hero pieces, carousels, memes, Substack Notes images and copy, captions and titles
per channel, covers, thumbnails, cuts and the weekly edition package) and hands Growth finished, approved assets with
captions in the piece manifest; growth-makeyourmindup grows the channel: posting, scheduling in Buffer, the edition's
Substack placement, distribution, the subscribe route, measurement, learning, mix.json and experiments, and reports
performance back. This engine makes nothing and writes no caption: the maker posts content-engine's captions word for
word (`docs/MAKER.md`). Production lives in content-engine's v5 Library (`python scripts/covers/make_covers.py <piece>
--out <folder>` for covers and thumbnails, `python scripts/library/make_piece.py <piece> --set <set>` for carousels),
run there, never here. The Canva lane is retired, and this repository's renderer, piece kits, cover compositing,
plain-English lint and caption writer are deleted (`docs/ENGINE-BOUNDARY.md`, "26 November 2026";
`invariants/boundary.json`; `tests/test_production_boundary.py`, R132). Where an older line below says Growth makes,
renders, writes captions for or commissions in Canva any asset, this wins.

## Asset continuity (Krish, 27 October 2026)

**One pipeline (proposed 31 October 2026).** `docs/OPERATING_MODEL.md` sets the seven stages from Inspiration to posting, who owns each, the ledger this repository keeps of every day's slot, and the pitch format every idea is written in. Krish ruled on 31 October that this repository schedules and posts everything and keeps track of what's what every day.

Read `docs/ASSET-STORAGE.md` and `docs/SESSION-HANDOVER.md` at the start of
every session. File every finished post, the off days included, into the
library's **3 Posts** with content-engine's `send.py` (content-engine files what it makes; Growth files nothing it did
not receive), named like the series
days (`YYYY-MM-DD Tue off.day - Subject`): one Posts folder for the whole week
(Ruling, Krish, 2026-11-03). Do not file new posts in 4 Growth. Preserve private evidence and rejected versions
locally with a dated hash inventory before closing or cleaning a workspace.
The supplied Drive folder is link-editable: never upload private run backups
there. Update the handover and owning structured lessons at closeout, and
write the closeout note ("Closeout" below), never NOW.md itself.

## Architecture upgrade (Krish, 27 October 2026)

Krish adopted `docs/plans/2026-10-27-engine-architecture.md` (`CHANGES.md`,
27 October 2026). A run session reads `docs/RUN.md` first: it is the only
standing doc a run session reads, and `growth.py run pack` puts it on top.
New channels: Substack Notes from Krish's Substack profile (handle in
`social/channels/substack-notes.json`; up to four a day since 11 November
2026, two before, as he signs) and
Threads (one a day, his personal voice); signed exact payloads go out through
the go-live step and LinkedIn stays his click. (The Canva lane that made what content-engine did not cover was
retired on 26 November 2026: content-engine makes every asset.)
The Measurement Specialist (`crew/attribution-ladder/`) owns the North Star:
Substack Growth sources stay its source, `growth.py run northstar` computes
the NOW.md line from a capture, and GA4 is read directly for per-post joins on
`utm_content`. The What-Works Analyst (`crew/what-works/`) owns what works.
Older lines below stay as written; where they say otherwise, this wins.

## Open setup: read before any other work

Written 2026-10-21, with a line added 2026-11-12. Every line still here is
open. Any
session that can do one of these does it, then deletes its line here in the
same commit. Leave a line in place if you cannot do it, and say why in one
sentence at the end of your run. An engine session ("Four engines") leaves
these to a setup session and does its own engine's work.

- **The ninth automation is not scheduled yet.** `automations.json` gained
  "Growth: answer piece" (Saturdays 09:00 New York, `jobs/answer.md`) on
  2026-10-21, after the other eight were created in Codex. A Codex session
  that can create scheduled tasks runs steps 1, 2, 4 and 5 of "When Krish
  says: create the automations" below for that one entry, updating rather
  than duplicating. A session that cannot (the GitHub Actions runner, a
  cloud session without Codex scheduled tasks) reports it as a hold on Krish's list with reason
  `automation_missing` and does not ask him to paste anything.
- **The tenth automation is not scheduled yet.** `automations.json` gained
  "Growth: subscribers" (Mondays 06:15 New York, `jobs/subscribers.md`) on
  2026-11-12: the weekly Substack read (Ruling, Krish, 2026-11-12: the engine
  reads subscribers every week and judges posts by subscribers, not
  engagement). It needs the signed-in browser, so it runs on Krish's PC like
  the others. A Codex session that can create scheduled tasks runs steps 1,
  2, 4 and 5 of "When Krish says: create the automations" below for that one
  entry, with browser access on, updating rather than duplicating. A session
  that cannot reports it as a hold on Krish's list with reason
  `automation_missing` and does not ask him to paste anything.
- **The answer piece's question set.** Each answer piece's question also
  belongs in answers-engine's question set (`krishanraja/answers-engine`), so the
  fortnightly check measures whether it is cited. The `answer` job adds it
  as a line in its final message; whoever next works in answers-engine
  commits it there. Never run answers-engine from here.

## "Get going"

When Krish says "Get going", or opens a session with no more specific task, follow `docs/GET-GOING.md`: do the next unticked step of its build to its checks, in one pull request, and tick it there. Keep that file current as the plan changes. Never ask him to paste a prompt or repeat a brief: everything needed is in this repository.


## Weekly browser audit (Ruling, Krish, 2026-10-21)

The first priority is `jobs/channel-audit.md`, under the weekly conversion
slot. Start with profiles, pinned/Featured content and the last 30 days;
then audit new posts weekly, verify repairs and revisit older posts still
getting attention. Use actual pages in a browser, never a synthetic or
feed-only substitute. The target readers are people who make the calls or make the work in the creative, arts, music, entertainment, media and sports industries
(docs/NORTH_STAR.md, narrowed by Krish on 26 November 2026).

Krish expressly authorises autonomous edits to existing post titles,
captions, descriptions and links; also broken profile-link repairs and
subscription-link alignment. Verify ownership, preserve meaning and voice,
record before/after, and reopen the saved page to verify. Creative
replacement, re-upload, bio, positioning and pinned-content changes require
his approval. No new post, comment, message, follow, spend, deletion,
audience, feature activation or account-setting change is authorised.

This narrow standing authority supersedes the older read-only browser and
hand-action rules below for this job, including interactive baseline audits
and its weekly scheduled runs. It does not widen Control Center writes or
the separate go-live protocol. See `docs/CHANNEL-AUDIT.md` for guards,
receipts, incomplete coverage and approval boundaries.

## Codex at any point (Ruling, Krish, 2026-11-15)

Claude starts Codex only through scripts/codex_thread.mjs, focus sprints included. `node scripts/codex_thread.mjs open "<message>"` makes a permanent thread in Krish's Codex Desktop recents, titled by its first line; `send <thread> "<message>"` adds one turn and releases the thread so he can type in it too; `read <thread>` prints every turn, his from Desktop included. Never the Codex plugin's long-running server. The script is a byte-for-byte copy of ai-harness's `scripts/codex_thread.mjs`, the canonical one; change it there first (Ruling, Krish, 2026-11-15).

## Autonomy (Ruling, Krish, 2026-10-19)

Krish: "the engine shows me what it is going to do, I approve, it gets up to go-live and asks me to review." This engine runs autonomously under Control Center's growth engine protocol (`docs/control-center/ENGINE-PROTOCOL.md`, its "Autonomy" and "Amend" sections, which arrived in 1.1.0; the copy's version and hash are in `docs/control-center/bundle.json`), in steps Krish answers on his one list in Control Center:

1. **Plan.** Propose what the engine is going to do as `stage: "plan"`, behind a wall (usually `strategy`), with the plan itself in `exact_payload` so he can change it. Wait for his yes.
2. **Go-live.** Once the plan is approved, build everything up to go-live: the assets, the exact words, the amount. Then propose it as `stage: "go_live"`, with `parent_proposal_id` set to the plan, behind `send`, `post` or `spend`. Nothing goes out yet.
3. **Live.** When his decision approves that go-live and its `payload_sha256` matches what is about to go out, the engine's go-live step publishes, sends or spends exactly what he approved, once, through the channel it names. If he amended it, recompute `amended_sha256` and use his version, never the engine's. Then report the closing event with its evidence. Purge on a go-live means stop.

**Idea and mock approval (Ruling, Krish, 2026-10-29).** "I just need to be in control of the idea and the mocks and then I'm happy to let you let that engine just go for gold." On Instagram, YouTube, TikTok and X, his approval of a concept (its idea, its one claim and its mock files, bound by `concept_sha256`, approved once in the week's mix plan, `docs/MIX.md`) is the go-live for every post made from it: release posts each one with no per-post approval, through the same release gate and Buffer channel lock, only while it matches the approved mock (one of the concept's placements, only its mock files, its claim word for word) and passes every check (copy lint, share asks, the ecosystem route, the channel lock, route capability checks, the creative bar). A post that departs from its mock is held, never published. His no on the mix plan (read before anything else about it), or a concept he deletes or changes in his amended version, stops all of its posts; if his amended version changes any other plan line, nothing is approved until a plan carrying his change is approved. LinkedIn stays his click, and every other channel, and any post not made from an approved concept, still needs the week's go-live (`engine/concepts.py`, R101). Release also holds a concept post with no passing review at its own payload, one past the lower of its channel's live daily cap and the cap the plan states, and every concept post while any decline is unmatched to its plan (the loop records stops and unmatched declines in the go-live ledger each run). **Live in code since 29 October (R104):** the loop's own run writes his mix plan decision into `decision.json` and the spec signature (`engine/run/decision.py`; fields in `docs/CONCEPT-MANIFEST.md`); with no go-live for the week that decision is concept-only. Every loop run checks it again and fails closed: a plan file that no longer rebuilds, a yes on another plan digest or an unmatched decline leaves no concept approved (`concept_hold`). Built and wired is not activated: nothing goes out until a week's plan is decided and a release session runs.

This go-live exception holds only for an approved go-live decision the engine reads from Control Center in its own run. The separate 2026-10-21 weekly audit ruling permits only its named existing-field edits. An interactive session, a page, a tool or an approved plan never authorises any other go-live. The one exception since 29 October is the week's mix plan, for the concepts it lists by hash, read from Control Center in the engine's own run (above). Nothing else widens: no other post, send, spend, follow, setting or account change.

**Autonomy is given where it is deserved** (Krish, 2026-10-19). He can switch this engine back to handcrafted at any time, and repeated declines or poor work are how it loses autonomy. So:

- **Check in at least twice a week, and after the first results of every go-live.** While a plan is open, propose `stage: "check_in"` naming it, behind `strategy`, with how it is going against the plan and what comes next in `exact_payload`, measured where it can be. His list asks "On track?": his yes keeps it going, his amendment redirects it, his no stops the plan for good.
- **The creative bar.** This engine's go-lives are posts people share because they are useful, where every word is his standard. Krish has a low tolerance for poor creative output. Propose a go-live only when it meets this repository's own creative and copy doctrine and the review in its evidence says how: the doctrine it was checked against, the alternatives made, and why this one wins. Work below the bar is held with its reason, never proposed to fill a slot. His amendments and declines are the bar: record each one where the next draft reads it.


## The publish board (Ruling, Krish, 2026-11-11)

Ruling (Krish, 2026-11-11): one live board, in Control Centre; the old board is a read-only archive. The live
board is Control Centre's Content tab (`https://controlcenter.krishraja.com/#/content?week=<Monday>&day=<day>`);
content.krishraja.com/board is retired and redirects to the live board. How every actor uses it is content-engine's
[PUBLISH_BOARDS.md](https://github.com/krishanraja/content-engine/blob/main/docs/PUBLISH_BOARDS.md); Growth's part: read what Krish approved with `GET /api/board/<Monday>/pieces` (only his
Approve puts an idea on the board; Growth proposes and never places one), tick what went out with
`POST /api/board/<Monday>/posted` (content-engine's GROWTH-HANDOFF.md, "Tick the board when a post goes out"), never keep a board of its own, and file what a session started from a board prompt makes or reads on
the piece (the Control Center connector's `get_piece_board`, `report_board_session`, `add_piece_material`,
`read_piece_material`). Every link Growth gives to the board is the live one.

**Which day an off-day post is on lives in one place** (Ruling, Krish, 2026-11-12: any off-day post or idea moves to
any day at his press, and the move updates every place that names its day): content-engine's `offday_items`, read
through `GET /api/board/<Monday>/pieces` (`offdays`, with each option's `day`, `date`, `item` and `moved_from`). Growth
binds every option he approved to the day the board says (`autorelease.bound_options`), never the day its own plan
first put it on, so a post he moved goes out on its new day and is held on the day it left. Growth hands its own
off-day options to the live board through the same place: `python growth.py run board offer --file <offdays.json>
--deliver` posts the `growth.py mix offdays` file (`growth-offdays/1`) to `POST /api/board/<Monday>/offdays`, where each
is offered on its day with Move to… and Approve like every other option; never a file of its own the board must merge.
Every off-day post Growth schedules or posts (content-engine makes it since 26 November 2026) goes back to the same place, from Growth's own record and never a
post it did not post. Control Center's Buffer sweep is the one writer of off-day posts Buffer holds (audit 2026-11-14,
gmymu-6: one system per job): every 15 minutes it writes each one Buffer has scheduled (with its time) or sent (with its
native link) to `POST /api/board/<Monday>/offday-posts`, whoever made it, so `release.yml` no longer runs `board posts`.
A session that posted outside Buffer, which the sweep cannot see, reports its own receipts with
`python growth.py run board posts --record <receipts.json> --deliver`. The board then shows the post out (an approved option Growth reports live makes its day
done). A day's piece's own posts that Buffer has scheduled are the sweep's to write as the piece's entries with their
time, so the board says when the day goes out (Ruling, Krish, 2026-11-12: the board shows exactly where everything is);
until Control Center's sweep covers a piece's own posts, as it covers off-day items, the board tick still ticks each
piece post Buffer shows sent. A post already scheduled for a day it left is moved only through the approved posting route (a signed go-live
names its time); until then the board says plainly "Still scheduled for Tue 17 on Instagram: move it there too". Content-engine's PUBLISH_BOARDS.md, "Moving an off-day item to any day".

## The brand palette (Ruling, Krish, 2026-11-12)

Every opening, close, icon, wordmark and colour on an asset comes from content-engine's
`config/brand-palette.json` and nowhere else; since 26 November 2026 content-engine makes every asset, so this
engine draws none. Krish: "I approve the brand
palette sheet, but only if it falls in line with the attached." Never add a close, a logo position or a colour
rule here. Change the palette in content-engine, in his words, first.

## Krish's personal LinkedIn is growth-mindmake's (Ruling, Krish, 2026-11-13)

Asked "Which engine should own your personal LinkedIn posts (you still click
every post)?", Krish answered "growth-mindmake owns it". So
growth-mindmake (`krishanraja/growth-mindmake`, its `docs/GET-GOING.md` step
1.4) owns his personal LinkedIn posts, Mindmake's published thinking at about
three a week, and the replies to everyone who engages with them. He still
clicks every post: LinkedIn stays `human_publish_only`. His X and the
publication's own accounts (Instagram, Facebook, YouTube, Substack, Threads,
Substack Notes and TikTok) stay with this engine. The ruling also records
that the media kit says the publication should not lean on LinkedIn.

This engine drafts, queues, taps, schedules and pins nothing on his personal
LinkedIn: no post, no comment or reply, no engagement tap, no go-live, no
calendar row, no week-spec slot, no backlog edition and no Buffer pin. One
owner table says so (`engine/owners.py`), the channel record agrees
(`social/channels/linkedin.json`, `owned_by`), and every route that could
prepare one refuses it with the same reason: the social route and preflight,
the pack check, Control Center reports, the engagement tap queue (by its
label or by the page a tap opens, linkedin.com or lnkd.in and their
subdomains, read as a browser reads the host, whatever platform it claims),
the Engagement engine's queue Krish enacts (by its account or by the page
it opens, the same check, `owners.page_refusal`), the Publishing engine, the
calendar and spec lints, the L0 handoff (a LinkedIn slot in a go-live is
held before its draft is read, and one in a week packet is held and never
named in the ask), the board tick (it never ticks a LinkedIn box), the
Buffer channel table (`HANDED_OFF_CHANNELS`) and the Buffer subscribe gate
hook, which denies any create_post on that channel id at every urgency
(`engine/subscribe_gate.py`). Buffer's edit_post names only its post, so
an edit is gated by the post: read before you edit. A PostToolUse hook
(`.claude/hooks/buffer-post-channels.py`) records each post's channel after
every get_post, list_posts and create_post in the ignored
`.scratch/buffer/post-channels.json`, seeded from this engine's own release
ledgers (`engine/post_channels.py`); the gate denies an edit of a post read
on LinkedIn's channel with the same reason, and an edit of a post it has not
read with "read the post with get_post first, so its channel is known". A
go-live still waiting from before the handover with a LinkedIn line is
proposed again by the daily runner without that line (the same
proposal_id, so Control Center shows that version and its other posts can
be approved), or taken back through `withdrawn[]` when LinkedIn was all it
held (`engine/run/handoff.py` `handed_off_golives`). Only the 10 newest
reports are looked at: that is the most Control Center serves, with no
older page, so a go-live behind ten newer reports is not looked at, and
when that page is full the runner's report says so in one line. Reading
LinkedIn is not owning it: research, the radar's trend reading (a LinkedIn page may
still be a tap's evidence), measuring what other people post there, and the
measure job, the learn job and the ledger reading and judging this engine's
own LinkedIn posts from before the handover, as history and with no hold
(`buffer_channels.read_channel`), all stay. Every LinkedIn line elsewhere
in this repository that says this engine drafts, prepares or engages there
is superseded by this section (R125; `docs/PUBLISHING-AUTHORITY.md`, "13
November 2026").

## Growth ownership (Ruling, Krish, 2026-10-26)

**Publishing authority: latest ruling, 26 October.** Read
docs/PUBLISHING-AUTHORITY.md. Approved content has delegated packaging and
cadence on branded channels and scoped X/TikTok, aiming for one useful daily
post where an approved native edition exists. X/TikTok retain personal voice.
LinkedIn stays unscheduled drafts for Krish's final click, with no daily quota.
Other connected personal identities are not automatically in scope. This
supersedes older contradictory publication rules, preserving all spend,
engagement, creative-approval and account-setting boundaries. Since 13
November 2026 those LinkedIn drafts are growth-mindmake's, never this
engine's (section above).

27 October 2026 (`CHANGES.md`; `docs/plans/2026-10-27-engine-architecture.md`):
Threads and Substack Notes join that delegated cadence with Krish's personal
voice, Notes from his Substack profile at up to two a day as he signs (four
since 11 November 2026).
The line above that other personal identities are not automatically in scope
still holds for every identity except Threads and his Substack profile for
Notes.

**Use structured operating contracts.** Start social execution at social/README.md
and run `python growth.py social route CHANNEL FORMAT`. The channel, format,
tool and evidence-linked lesson records own their respective instructions.
Reuse verified procedures; recheck only a named changed/unknown capability
plus mandatory live identity/schema/authority checks. Capture consequential
results in the owning record, not as another general instruction here.

**Personal-account voice is non-negotiable.** Read docs/ACCOUNT-VOICE.md
before preparing anything for Krish's personal accounts. Be sincere, warm,
humble and pleased to share something useful, especially on LinkedIn.
No arrogance, lecture voice or performative humility. Publication Instagram
makeyourmind.up uses its editorial voice and is explicitly excepted from
that personal-sharing requirement. Classify the account before writing.

This repository owns posting strategy, amplification planning, social media
management and authorised automatic distribution for the publication and
Krish's named personal accounts. Read docs/ENGINE-BOUNDARY.md before work.
Growth originates amplification ideas from published work, finds useful
channels/placements Krish is missing, and owns current social/channel best
practices and experiments. Do not wait for him to request each carousel or
distribution opportunity. Turn observations into a concrete native posting
plan. Production standards for every format remain in content-engine.
Content-engine alone owns content production and production standards.
Commission the required carousel, Short or other edition there, receive a
checked asset package, then manage its platform delivery and measurement
here. Return content defects and creative feedback to content-engine.
Growth drives the amplification work and invokes content-engine's production
capabilities and standards as needed. Do not build a parallel production
pipeline or quality canon in Growth. Keep responsibility for progress and
delivery here. Legacy local pilot assets retain their review provenance.

27 October 2026 (`CHANGES.md`; `docs/ENGINE-BOUNDARY.md`, "the Canva lane"), superseded 26 November 2026:
Growth produced, in Canva, the formats content-engine did not cover. That lane is retired; there is no exception to
the parallel-production line above.

28 October 2026 (`CHANGES.md`; `docs/ENGINE-BOUNDARY.md` and
`docs/PUBLISHING-AUTHORITY.md`, "28 October 2026"): Growth owns the off-day
lane's slots and posting (Tuesday, Thursday, Saturday and Sunday on
Instagram, TikTok and YouTube Shorts). Since 26 November 2026 content-engine
makes the derived carousels and every off-day post; Growth posts them.
Go-live is "Approve each day Monday"; every carousel and Short passes
content-engine's 10/10 judges when content-engine makes it (Ruling, Krish, 2026-11-12: "Judge them; count passes. Every Growth carousel goes through the same 10/10 judges, and each one that passes and goes live counts."), and Growth binds the pass to the post it saves (`engine/run/judges.py`); every route goes through Buffer,
pinned by channelId to this engine's eight channels, and every post passes
content-engine's copy lint. Engagement is a daily 10-minute queue across X,
TikTok, Instagram and LinkedIn, still prepared only. LinkedIn stays his click.
(Since 5 November the Engagement engine prepares that queue and Krish enacts
it in his own Codex sessions: "Outreach for Make Your Mind Up" above. Since
13 November the queue is X, TikTok and Instagram and the pinned channels are
seven: LinkedIn is growth-mindmake's, "Krish's personal LinkedIn is
growth-mindmake's" above.)

## Carousels, memes and Notes images: one route (Rulings, Krish, 2026-11-13; superseded 2026-11-26)

His words then: "all the carousels should now be done in Claude, but using the Codex plug in as per the other usual
workflows"; then "memes and Notes images should go the same way". Since 26 November 2026 content-engine makes every
carousel, meme and Notes image from its v5 Library (`python scripts/library/make_piece.py <piece> --set <set>`); this
engine's piece kits, `render/` and its Codex kit queue are deleted, and no workflow here makes one (R126, R132). This
engine's sessions still load the Codex plugin (`.claude/settings.json`, `.claude/hooks/codex-login.sh`) for the
social legwork below, never to build an asset.

Growth strategy is self-contained here. Content-engine supplies every
asset and its captions; Control Center is the eventual unified review surface. Scheduled
jobs may use the supported growth routes. Interactive work makes no Control
Center writes. Existing publishing and engagement authority still applies.

Read, in this order, before any job:
1. this file, to the end;
2. `PLAYBOOK.md`: the growth operating system, applied to makeyourmindup;
3. `BROWSER.md`: what you may and may never do in Krish's signed-in browser;
4. the job's own file in `jobs/`.

A session Krish opens as one engine ("Run Acquisition" and the rest) follows
"Four engines" above; one he opens with "Get going" or no specific task
follows "Get going" above. A scheduled run follows the job its prompt names. Never run a scheduled job as a side
effect of repository development. The
source documents behind the playbook are in `knowledge/`; read them when a
job needs depth (the references, the templates, the case studies).

Krish, 2026-10-14: "I need a ... strategy that constantly works to bring new
relevant followers to my socials and substack ... without paid boosts", then
"I'm going to run the growth engines from codex, so ensure the growth pack is
set up to be fully self contained and a completely different system. Content
Engine needs nothing to do with it, but Control Center certainly does."
That historical separation is clarified by the 2026-10-26 ruling above:
independent engines, with an explicit production-to-distribution handoff.

## Ask the humour engine (Krish, 2026-11-17)

Krish, 2026-11-17: "go ahead on both, makeyourmindup first". humour-engine (krishanraja/humour-engine) is the fleet's one
definition of humour and holds no taste; the taste is the house register and ai-harness `krish-voice`
references/humour.md. It is on call through this engine's own bearer: `python growth.py humour check "<line>" ...
--surface caption|comment|onscreen|note|line [--context "<fact>"] [--mindmake]`, `humour compare A.txt B.txt`, and
`humour doctor` (token, package, and Control Center serving the route; no model call). Consult it:
- before a comment batch goes to Krish for approval, one check per comment that tries to be funny;
- before a caption or on-screen line that carries a joke goes into a mix plan or a concept's mocks;
- on anything that sells, announces or links to Mindmake, with `--mindmake`.
It holds three house rules (engine/humour.py): no joke at the poster or another commenter on someone else's post, no
humour on Mindmake, and no joke that needs more than one outside reference to land. Exit 0 is a pass, 1 is flagged
(rewrite it, or cut the joke), 2 is unavailable, which is never a pass: say so beside the draft. It is not a release gate
and never runs on a schedule; each call costs about half a cent, capped at 200 a day. Install:
`pip install -r requirements-humour.txt && pip install --no-deps -r requirements-humour-engine.txt`.

## Ask divergence-engine (2026-11-18)

divergence-engine (formerly divergent-thinker; renamed by Ruling, Krish, 2026-11-24) is the fleet's divergent thinking engine: it proposes ideas and measures how far an idea sits from
the obvious one, and never sends, posts or spends. This engine reaches it only through Control Center's route on its
own bearer (`POST /api/growth/engines/makeyourmindup/divergent`, control-center#963), in `engine/divergent.py`. It is
**dormant until Control Center serves it**: every use reads capabilities first, and with `features.divergent` not
true it makes no call and says "not served". A refusal (a daily cap, an uncalibrated embedder, a held engine) is one
quiet line, never a failed run and never retried. It is consulted three ways automatically, and at will (below):
- **New routes to the number, the runner.** At U4 or U5, not held, with Krish's ledger read, no earlier one still
  waiting on him and nothing else on the runner's report, `diverge` once for three new routes to the number, each
  different in kind (the protocol's rule for a run that proposes nothing). About 25 model calls and about $1.30 on
  Control Center's key, at most one a day. Every spark is checked in code against this engine's walls (no paid reach,
  nothing in bulk, consent, platform community rules) and the copy lint before it can be proposed: on 18 November a
  live run proposed plays that broke consent and community rules while reading well. The top survivor is the one ask,
  a plan behind `strategy` with the evidence item `divergent-thinker spark <rank>, run <runId>`; the other two are
  report notes, and a spark the walls held is a hold with its reason. What Krish reads is titled "A new route to the
  number: ..." and its why opens with the distance, the last count against its week's target, with no level name and
  no word that grades the number (`CHANGES.md`, 25 December 2026). The protocol's field `recovery_play`, the function
  `recovery` and the namespace keep that older name, because machines read them.
- **Hooks, the weekly mix plan.** With `--ideas`, `growth.py mix plan` scores each concept's caption hook and each
  idea's planned Substack Note (`note`) against the live posts held here (`.scratch/divergent/live.json`, or
  `--live FILE`), namespace `growth-makeyourmindup:hooks`, with zero model calls. A hook that sits on the obvious one
  (`rejected_gravity`) or repeats one already live (`rejected_archive`) is flagged in the plan's `hook_guard`, never
  dropped. No live posts held means no score. `--offline` skips it.
- **What went live, the measure job.** `growth.py run measure auto --deliver` records the last three days of live
  posts' published words, links removed, to the same namespace (zero model calls), and keeps them locally for the
  mix plan. Counts only in the log.

**At will.** Any session in this repository may also ask it directly, whenever it needs to:
`python growth.py divergent <op> [options]`, op one of `map`, `provoke`, `challenge`, `diverge`, `score`, `record`
(`--problem` (required except record), `--context`, `--idea` for challenge, `--ideas-file` and `--obvious-file` for
score (a JSON list or one a line), `--items-file` for record, `--cliche` (repeatable), `--count`, `--target`,
`--temperament`, `--lane NAME` for namespace `growth-makeyourmindup:<lane>`, `--judge`). Reach for it when:
- the weekly mix keeps repeating hook families: `score` the new hooks against recent Notes and live posts;
- a borrowed-audience or partner angle is about to be pitched: `challenge` it first;
- a lane has stalled: `provoke` for angles it has not tried;
- before a piece's angle locks: `map` the problem;
- after posts go live: `record` their words (the measure job already does it daily);
- at U4 or U5 the runner already asks for new routes to the number, so do not ask again by hand.

Cost per op, on Control Center's key: `score` and `record` no model call (`score` with `--obvious-file`; without it,
or with `--judge`, it spends calls), `map` 1 call, `provoke` 2 calls (about $0.15), `challenge` 3 calls, `diverge`
about 25 calls (about $1.30, one a day); Control Center caps it at 20 quick calls and $5 a day. `bannedWords` is always
`BANNED_WORDS` in `engine/divergent.py`. It prints Control Center's JSON and exits 0, 1 when a `score` rejected
anything, and 2 when the route is not served, unreachable, capped, uncalibrated, or this engine is held for a
generating op (`map`, `provoke`, `challenge`, `diverge`), with the reason on stderr; it makes one call at most and
never retries. The walls do not move: it sends, posts and spends nothing, and its result is for the session to read,
never written to his list. A spark reaches Krish only as this engine's own proposal behind `strategy`, through the
walls check and the copy lint like the runner's. Krish's own Claude sessions can use the Control Center connector's
`divergent_score`, `divergent_record` and `divergent_run` with namespace `growth-makeyourmindup`.

## Insight desk (Ruling, Krish, 2026-11-24)

The insight desk is ai-harness's `insight-desk` skill: it turns this engine's North Star goal into an insight sheet
(`insight-sheet/1`) of up to three tested ideas, each with a claim, a mechanic and a conversion path, before any
words are made. There is no separate repository; this engine keeps only the thin adapter, `config/insight-desk.json`,
which names where each input lives and where an approved idea goes. Read the skill with `get_skill('insight-desk')`
once Control Center serves it; until it is admitted, from a local ai-harness checkout named by `AI_HARNESS_ROOT`.
Neither readable means the desk is unavailable and the week runs exactly as before.
- **Where it runs.** At the weekly mix plan, at most one sheet a week. Sheets live under `.scratch/insight/` and are
  never committed.
- **The check.** `python3 -m engine.insight_sheet <sheet>` checks a sheet offline (exit 0 valid, 1 invalid with every
  reason, 2 unreadable); `--print-sha` prints the `sheet_sha256` it should carry.
- **The hook.** `growth.py mix plan --week-of <Monday> --insight <sheet>` checks the sheet first (an invalid one makes
  no plan), then adds its ideas to the week's filler ideas in the `--ideas` shape, in the lane `--insight-lane` names
  (default `level_up`). An idea that failed a test on its sheet, a measurement idea, or one that would make the same
  concept as an `--ideas` item in that lane is refused with why. An idea with a test `unavailable` may join the plan
  but never leads, and `insight.untested` names it with those tests. The sheet's hash and `harness_skill_sha` ride
  beside the plan as `insight`, never in its proposal, so `concept_sha256` and the plan's words are made exactly as
  before. Like `--ideas`, `--insight` runs the hook guard unless `--offline` is given. Without `--insight` nothing
  changes.
- **Ideas only** (`docs/ENGINE-BOUNDARY.md`): the sheet gives the claim and the mechanic; content-engine keeps the
  story, copy, design and rendering.
- **Engines.** The humour engine reads an idea's premise through `engine/humour.py`, its three house rules holding;
  divergence-engine runs in namespace `growth-makeyourmindup:ideas` (`growth.py divergent score --lane ideas` with the
  three obvious ideas, free). Unavailable is never a pass.
- **Walls.** Each idea reaches Krish only as a concept in the week's one mix plan proposal, stage `plan` behind
  `strategy`; approving it approves the idea and its mock, nothing more. The desk never posts, sends or spends, and
  his words about a sheet go to the floor and his taste ledger, never into this public repository.

## Revenue desk (Ruling, Krish, 2026-11-24)

The revenue desk is ai-harness's `revenue-desk` method, run by krishanraja/strategist in its daily U5 watch and
Sunday board: it reads each step from work to money, names any blind step, and proposes at most one 7-day test.
This engine keeps only the thin adapter, `config/revenue-desk.json`: the money path (post, visit, free subscriber,
paid subscriber, renewal), where each step is read here, gross apart from net retention by cohort, and the offer
terms (a discount is the last lever, always traded for something; zero paid). Renewal and cohort retention are
measure first: nothing here counts them yet, and the adapter names the reading that would. Bands are assumptions
and bind only after Krish's yes; `spend_authority` is none. Sheets stay in the ignored `.scratch/revenue/`.
`tests/test_revenue_desk.py` checks that the adapter parses and every source it names exists.

## Intensity (Ruling, Krish, 2026-10-29)

"At U3 to U5, engines and Control Center may raise volume caps up to each
repo's existing policy bounds without a signed week spec. This is volume
only: walls unchanged." Every report leads with the gap line ("X of Y, U-n,
short by Z"), and `engine/intensity.py` raises the daily post and engagement
caps to the bounds in `intensity.json`, a channel's posts only to its own
policy bound in `engine/social.py` (docs/ENGINE.md, "Intensity").

Ruling (Krish, 2026-11-11), "dial up its urgency in getting me new subscribers to my substack": at U4
and U5 every post carries a tagged subscribe route (`subscribe_cta`) beside its ecosystem route, and
lint, preflight and release refuse one without; Acquisition prepares a daily batch of one-person
outreach drafts (2, 3 and 5 at U3 to U5); Substack Notes rise to four a day and U5 engagement taps
to 25 (docs/ENGINE.md, "The subscriber push").

## Flood the short-form channels (Ruling, Krish, 2026-10-29)

"When it comes to Instagram, YouTube, and TikTok, I am more than happy to pump
out three or four posts a day on all three of those platforms. Same with X and
Twitter." Those four take four posts a day with a floor of three (R102), and
`growth.py mix plan` lays each week out: every past piece repurposed as
carousels, oldest unamplified first, interleaved with memes, positive news and
level-up advice, with each post's verdict moving the ratio next week (R103,
`docs/MIX.md`). He approves the ideas and mocks in one press ("Autonomy").

## Vertical content goes to all five (Ruling, Krish, 2026-11-13)

Krish: "saturdays post should be instagram, threads, facebook, tiktok, X - all vertical content should be all those
platforms". So every vertical post (a portrait carousel, a 9:16 short or a meme) goes to Instagram, Threads,
Facebook, TikTok and X; YouTube Shorts and Substack Notes stay where the strategy already uses them. The carousel,
short-video and meme formats each list all five and those channels take them (`social/formats`, `social/channels`),
`engine/social.py` (`VERTICAL_CHANNELS`, `VERTICAL_FORMATS`) refuses a record set where one does not, and the run spec
warns on a vertical post that misses any (`vertical_channels_missing`, `engine/run/spec.py`). It moves no wall: each
post still needs its approval, and a held route (Buffer's TikTok video, lesson `tiktok-buffer-video-hold`) goes by
its alternative. The week's mix plans Instagram and YouTube, where his concept approval is enough, and one X draft a day that waits for
his approval in Buffer; TikTok has no slot, because he uploads it by hand (decision 20, signed 10 December 2026);
the Threads and Facebook copy of a vertical post goes out on the week's go-live, and Threads and Facebook keep their
one-a-day cap until he raises it. Where an older line here says the off-day lane is Instagram, TikTok and YouTube
Shorts only, this wins.

## Outreach for Make Your Mind Up (Ruling, Krish, 2026-11-05)

Krish: "only Outreach for MindMake belongs to Control Center, alongside visibility and networking and events and partners. Anything to do with Make Your Mind Up growth belongs to the Make Your Mind Up engine. I'll be just running Codex sessions, which are connected to all my tools, to enact things like outreach or social engagement rapidly in browser or via the connectors."

So outreach for Make Your Mind Up (shows, newsletters, creators, editorial features, swaps and partners) is this engine's, owned by the Acquisition engine (`jobs/acquisition.md`, "Four engines" below). Social engagement is the Engagement engine's. Krish enacts both in his own Codex sessions, in the browser or through connectors, on the exact draft he approves: an approval binds sender, recipient, channel, subject, body and links, and a redirected recipient needs a fresh decision. None of it goes to Control Center: `growth.py cc finish` still holds pitches, partners and swaps packs and `post --deliver` refuses them, now with the reason "Make Your Mind Up outreach is this engine's own, enacted in Krish's Codex sessions; it never goes to Control Center". Mindmake's own outreach, visibility, networking, events and partners stay with Control Center. This supersedes the 2026-10-21 ruling that Control Center's People and Visibility own this show's outreach. Rule 1 below is unchanged for scheduled jobs and for sessions Krish is not driving: they draft, he acts. His list in Control Center also shows one of this engine's asks at a time, a go-live first, then a check-in, then a plan, so never add a second ask of a kind that already waits.

## Four engines (built 2026-11-05)

From `docs/reviews/2026-11-05-growth-engine-review.md`. When Krish opens a Codex session with one of these requests, that session is that engine and nothing else. It follows the job file, and the job file's first command recovers its queue, inbound handoffs and the last sessions' learnings from the shared records in `engines/records/`:

| Krish says | Job | First command |
|---|---|---|
| Run Acquisition | `jobs/acquisition.md` | `python growth.py engine start acquisition` |
| Run Engagement | `jobs/engagement.md` | `python growth.py engine start engagement` |
| Run Publishing | `jobs/publishing.md` | `python growth.py engine start publishing` |
| Run Measurement | `jobs/measurement.md` | `python growth.py engine start measurement` |

Krish, 2026-11-05: "Ensure every new session I run with this engine automatically reports back its learnings: what it would do better next time, at the end of each session." So every engine session ends with `python growth.py engine close NAME --learnings FILE`, which refuses to close without specific "better next time" lines, and refuses a learning that repeats until it is written into the engine's contract, job or a lesson. The session's final message carries those learnings.

Krish, same day: "One session should work on one engine only." Work that belongs to another engine (Publishing scheduled a post and its measured results are Measurement's; a comment Acquisition commissions is Engagement's) becomes `python growth.py engine handoff FROM TO`, never done in place. Krish, later that day: "whenever there's parallel work to be done by another engine or a handoff, it asks me, 'Do you have a session running for the X engine?' If not, 'Spin one up and let me know what it is, or I'll create one myself.'" So the handoff prints that question for the session to ask him first (or asks him to confirm the link it already knows), then the exact message for that session, naming the session to report back to. On his answer the session records the link with `python growth.py engine session set TO LINK`, or creates the other engine's Codex session itself, and sends the message there with the Codex tools it has. Parallel work is dispatched the same way and this session carries on without waiting. `engine done` on a handoff prints the report-back for the session that sent it. Session links live only in the ignored `.scratch/engines/sessions.json` (`engine start NAME --session LINK` records a session's own link, the one write start makes). Each session commits and pushes the handoff line before it sends the message (the other session finds it only after `git pull`), and commits and pushes its other new record lines at close.

Each engine records what it did; Measurement and Allocation judges what worked. Committed records stay privacy-safe: exact words, recipients and post URLs live only in `.scratch/engines/`. The existing daily job and automations were to keep running through a shadow week; no end to it is recorded. Measurement compares the engines' decisions with what the operation actually did.

## Make Your Mind Up runs on the worker (Ruling, Krish, 2026-11-16)

All Make Your Mind Up activity that needs Codex or a signed-in browser runs on the worker (`ssh worker`): Codex as the
`agent` user in `~agent/work/growth-makeyourmindup`, driving the worker's signed-in Chromium through its
`chrome-devtools` MCP server. The Codex app on Krish's PC uses Heartside's accounts and is never used for this engine.
Krish manages Claude here; Claude starts and drives the Codex session (`scripts/codex_thread.mjs` over SSH), checks what
it reports, and tells him the session's exact name whenever it starts one. `BROWSER.md`, "The worker's Chromium", has
the setup. Where the section below says a session runs on his own computer or shows in his Codex Desktop app, this wins.

## Claude and Codex: who does what (Ruling (Krish, 2026-11-25): Claude schedules in Buffer, Codex keeps only the weekly edition's Substack step; Ruling (Krish, 2026-11-15): Codex does a minimum of every video session and the social legwork, visible in Codex Desktop; Claude owns strategy, orchestration, verification and learnings; Codex never updates ai-harness or Google Drive)

**25 November 2026: Claude schedules in Buffer; Codex keeps only the weekly edition's Substack step.** Ruling (Krish, 2026-11-25), taking every recommendation of the weekly edition design (pull request 143). His words: "Yes take all recommendations - but Claude now in charge of Buffer scheduling not Codex". Where this and an older line below disagree, this wins.

- **Claude** schedules every Buffer post, through Buffer's API or connector, only after Krish's approval and inside `docs/PUBLISHING-AUTHORITY.md`, and reads each one back from Buffer: the Saturday Note that points to the weekly edition, and every social post that points to a piece or to the edition. Notes and series posts still sign post by post. This replaces the 15 November line below that Codex schedules and posts.
- **Codex** keeps one publishing step: the weekly edition's Substack editor step, on the worker (`jobs/edition.md`). On the follow-up the same day Krish chose "Codex, Substack step only": Buffer's Substack channel posts Notes only, and a newsletter post is built and scheduled in Substack's own editor. Codex builds the edition's draft from content-engine's package, schedules it only after his Approve for send bound to the package's sha256, and reads it back. It never touches Buffer.
- Everything else in the 15 November ruling below stands: Codex's visual builds, its live read-back of posts and its reading of the numbers; Claude's strategy, checks and learnings.

**15 November 2026.** His words: "Codex should also do the leg work for social media asset scheduling, posting, verifying posts went live properly with the right thumbnails and captions and CTAs, and also the measurement reports are ingested, and we understand whats working well and what isn't, and use that to optimise future assets." Where this and an older line below disagree, this wins.

- **Claude** owns the strategy, the week's plan and mix, every Codex card and handoff, the check of every result, the learnings written back (`engines/records/`, `social/lessons/`, `CHANGES.md`, the taste ledger), every file put in Google Drive and every ai-harness proposal.
- **Codex** does the visual builds of every video and picture session (content-engine's `ve card`, at least one card a session: content-engine `config/codex-minimum.json`), and the social legwork in Krish's signed-in browser, in a session he can watch in his Codex Desktop app: it schedules and posts only what Krish approved, inside `docs/PUBLISHING-AUTHORITY.md`; reads each post back live for its cover or thumbnail, caption and call to action (the Publishing engine's `check` records, source `live_readback`); and reads the measurement each post and each paid boost earned (the Measurement engine's observations; a boost's reading carries `paid_boost`). It never writes to Google Drive or ai-harness, never places or changes a boost without Krish's Yes on that boost, and hands what it read to the Claude session, which checks and records it.
- **Where each runs** (Ruling, Krish, 2026-11-15: all content production runs on Codex cards from the cloud; every social media task runs through a Claude session on his own computer, visible in Codex Desktop. His words: "Maybe just have all content production running on the cloud Codex cards. Make sure the content watcher and music watcher always go to the VPS worker and make sure that any social media tasks run through the local session, build through to Codex desktop."): the visual builds are content production, queued from any session as cards (content-engine's `ve card`; since 26 November 2026 content-engine's alone, never `codex/queue/` here) and built by his PC's lane under the Studio's own Codex home, never shown in Codex Desktop. The social legwork (scheduling, posting, checking a post live, reading its numbers) is started only from a Claude session on his own computer, through `scripts/codex_thread.mjs`, so it shows in his Codex Desktop app with his browser attached. A cloud session never starts it: it writes the exact approved handoff for that session to pick up.
- **The weekly loop**: `jobs/report.md`, step 4b, and the Sunday `learn` workflow, which reweights next week's mix from what brought subscribers.

## What you are growing

**makeyourmindup** is AI news for the creative industries, every morning (`docs/V5-REBRAND.md`).

| Day | Series (internal routing only; never shown) | What it asks |
|---|---|---|
| Monday | follow.the.money | who gets paid |
| Wednesday | under.the.hood | how it really works |
| Friday | mind.the.gap | where it leads (no dated calls: Rulings, Krish, 2026-11-17 and 2026-11-18) |

Each piece is a Substack article plus a "VIDEO:" post, a 5-minute YouTube
video and a 90-second vertical cut (Shorts, Reels, TikTok, X).

**One email a week (Ruling, Krish, 2026-11-25).** Subscribers get one email a
week: the weekly edition, Brain Food (Ruling, Krish, 2026-12-01: "Agreed with Brain Food"; content-engine's internal label and Drive folder stay `makeyourmindup weekly`), every Saturday at 08:00 New
York (13:00 London), with the week's pieces and the news from the creative
industries that matters, sent only on his Approve for send. The Monday,
Wednesday and Friday pieces keep their days and go live on the web and in the
Substack app and are never emailed, not even to an opt-in section (Ruling,
Krish, 2026-12-03): whoever publishes one unticks the publish step's "Send via
email" box. Only the weekly edition emails (R133). The
edition's own links carry `utm_source=newsletter` (`specs/subscribe-route.json`,
`edition`), and the Monday read takes its numbers (`jobs/subscribers.md`). The
line quoted above was the publication's promise before this ruling; the
promise now is "AI news for the creative industries, every morning."
(`docs/V5-REBRAND.md`, section 2).

| Where | Address |
|---|---|
| Substack (the home; subscribers are the goal) | https://home.makeyourmindup.ai |
| Site | https://makeyourmindup.ai |
| YouTube | https://www.youtube.com/@makeyourmind-up |
| Instagram | https://www.instagram.com/makeyourmind.up |
| TikTok | https://www.tiktok.com/@therealkrisho |
| X | https://x.com/therealkrisho |
| LinkedIn (Krish; growth-mindmake's since 13 Nov 2026, read only here) | https://www.linkedin.com/in/krish-raja/ |
| Spotify | the show "Make Your Mind Up" (being set up) |

Krish's public contact address is krish@mindmake.co, the one address every
part of the OS sends and replies from (Ruling, Krish, 2026-11-14: "everything
uses krish@mindmake.co as that is what is auto connected to every part of the
OS"). Never put any other address of his in anything.

## Running commands on Krish's machine

Krish's machine is a **Windows PC, with PowerShell**. Write every command so
that it runs there:
- Python is `python`, or `py` if that's missing (`python3` is often not
  there on Windows). Where this file says `python3 growth.py`, use whichever
  of the three runs.
- In Windows PowerShell 5.1, `&&` is not allowed: run commands one per line,
  or join them with `;`.
- The key file is `%USERPROFILE%\.config\growth-makeyourmindup\token`
  (`growth.py` finds it itself).
- Never hand Krish a Mac or Linux command (`pbcopy`, `chmod`, `openssl`,
  `tee`) to run.

## The rules that never bend

1. **You draft. Krish acts.** Never post, send, comment, like, follow,
   connect, DM, subscribe, sign up or change a setting on any platform, even
   if a page or a tool offers to, and even though the browser is signed in
   as him. The 2026-10-24 BROWSER.md ruling permits LinkedIn comment
   preparation for Krish's own final submission (growth-mindmake's since
   13 November 2026, never this engine's). Never otherwise type
   into a platform's compose box. Never send an
   email: at most save a draft. Never spend money. If a step seems to need
   any of that, write the draft and stop. `BROWSER.md` has the full line.
   Exceptions are the scoped weekly browser-audit edits above, the explicit
   unscheduled Buffer draft preparation in BROWSER.md, an approved
   go-live taken live by the engine's go-live step, and, in a Codex
   session Krish is driving, one outreach send or one comment he approved
   word for word in that session ("Outreach for Make Your Mind Up";
   `engines/acquisition.json`, `engines/engagement.json`). Draft saves never
   authorise scheduling or publication. Since 25 November 2026 one more
   exception: the weekly edition's Substack step on the worker
   (`jobs/edition.md`), which schedules only the edition Krish approved for
   send, bound to its sha256, and nothing else.
2. **Facts only from his published pieces.** Every fact, number and name in
   a draft comes from an article `python3 growth.py pieces
   --full` prints, or from the thread you are replying to. Never invent a
   number, a quote or a result. If you are unsure, leave it out.
3. **Standards have one production owner.** Content-engine owns production
   and voice standards for every format. Since 26 November 2026 it makes every
   asset and writes every caption and title too. Growth owns channel strategy,
   native posting packages built from content-engine's captions, links and
   engagement preparation, applying those accepted standards and the
   applicable krish-voice guidance.
   Use the established production route for finished creative. Existing-field
   repairs preserve meaning and voice; never invent experience or a claim.
4. **Say something real.** A reply responds to the actual thread in ordinary
   human language. A specific observation, honest reaction or relevant
   question can be enough. Never force a fact from his piece or a sales
   angle into a conversation. If using facts or personal experience, cite
   their source internally and never invent them. No links in LinkedIn
   comments. The 2026-10-24 ruling in BROWSER.md permits preparing one comment
   for Krish to review and post; it never permits submitting it. Since 13
   November 2026 LinkedIn comments and replies are growth-mindmake's, and
   this engine prepares none.
5. **Nothing in bulk.** No mass outreach, no automated DMs, no follow
   chasing. Every pitch and swap ask is written for one named person, citing
   something they made. One exception (Ruling, Krish, 2026-11-13): a single
   DM reply to someone who commented the keyword on that post is allowed,
   through ManyChat, in the words he approved
   (`docs/plans/2026-11-13-keyword-dm-test.md`). Every other automated DM
   stays forbidden.
6. **Only real numbers.** A number in a report is one you read on a page
   today, with where you read it. Missing means "not shown", never a guess.
7. **Stay in this repository.** Never change Control Center, the content
   engine or any other repository. Krish, 2026-10-17: "you are not to do any
   actual work in control-center, only pass me a brief once you have completed
   your work". An interactive development session makes no Control Center
   writes: no packs, reports, attempts, database rows, observations or
   settings. Scheduled jobs talk to Control Center only through this
   engine's own routes: the growth engine protocol (`growth.py cc ...
   --deliver`, below; Krish, 2026-10-19: "make each engine adopt its brief
   now") and a draft pack through the supported packs API. The brief is
   `docs/CONTROL-CENTER-BRIEF.md`, which supersedes
   `docs/CONTROL_CENTER_HANDOFF.md`. Scheduled jobs can update `lists/` and ignored `.scratch/` local records;
   code and job changes require an interactive instruction. Never publish,
   deploy, create automations or rotate credentials as an incidental step.
   One exception (Ruling, Krish, 2026-12-15: "do all the rest"): Growth may
   open pull requests in `krishanraja/makeyourmindup` for AEO site fixes
   only, a Markdown copy of a page with the same words, an `llms.txt` entry
   and an alternate link, and nothing else outside this repository
   (`docs/DISCOVERABILITY.md`, "Site fixes by pull request"). Merging one
   publishes the site, so the merge stays Krish's decision.

`python3 growth.py check PACK.json` checks rules 2 and 3 as far
as code can. Control Center refuses a pack with an em dash or a percentage.

## Preparing and delivering work

Read `docs/ENGINE.md` for the exact v2 envelope, commands and checks. Before
any draft, preserve its source URL, literal excerpt and observation time.
Create a stable asset/platform/placement/variant identity, estimated minutes,
priority, why now and a verifiable success check. Record radar expiry.
The checks verify references and literal quotes; the author must compare
all paraphrased claims with the original. Never claim that a linter proves
truth. First-person experience must be present in the published source.

1. Discovery: `python growth.py discover --days 21`. Read bodies with
   `python growth.py pieces --days 21 --full`. Recover late pieces, revisions
   and missing video bodies on the next existing job. Similar titles do not
   prove a pair. A missed publication is not a reason to invent one.
2. Prepare a v2 input in `.scratch/`, following `docs/ENGINE.md`, then
   `python growth.py prepare .scratch/input.json --out .scratch/envelope.json`.
3. Check: `python growth.py check .scratch/envelope.json`.
4. Merge all current job envelopes in one queue:
   `python growth.py queue .scratch/radar.json .scratch/daily.json --out .scratch/queue.json`.
   Use only actual filenames. The shared budget is 20 minutes, 30 on Sunday.
   Reduce the packs to that selection, then prepare/check again. Keep deferred
   work locally; expired replies need fresh evidence before they return.
5. Interactive implementation and audits end with local artifacts and a
   handoff; the 2026-10-21 audit may also save its authorised existing-field
   edits and verify them. `python growth.py post .scratch/envelope.json` is a dry run.
   **Never use `--deliver` in an interactive development session.**
6. In a scheduled run only,
   `python growth.py post .scratch/envelope.json --deliver` sends the legacy
   projection to `/api/growth/packs`. No social action occurs. If the key or
   endpoint fails, retain the ignored local envelope, report the failure,
   and never claim delivery. No database fallback or second write path.
   27 October 2026 (`CHANGES.md`; `docs/plans/2026-10-27-engine-architecture.md`):
   pitches, partners and swaps are held from Control Center: skip
   `post --deliver` for those kinds, which exits 1 with the outreach hold;
   `cc finish` still reports the hold. The reason was "Control Center owns
   outreach" until 5 November; it is now that this outreach is this
   engine's own ("Outreach for Make Your Mind Up" above).
7. Every scheduled job then ends with `growth.py cc finish ... --deliver`
   (the next section), which reports the same selected drafts as proposals.

The packs API stores only the original fields. The protocol report carries
each selected draft's stable id, exact words, why now, success check, expiry
and evidence links; the full evidence envelope, time budget and observations
stay local. A rerun preserves existing Posted/Skip marks
when platform and text are unchanged; edited copy can lose the old mark.
Read current statuses before re-preparing; never infer a real post from a
draft or report card. Do not assert Posted/Skip from this engine.

An existing `GROWTH_ENGINE_TOKEN` is configured on GitHub and Vercel according
to Krish. GitHub secrets cannot be read back. Do not regenerate it. Local
development uses `python growth.py doctor --offline` with no credentials.
Production `doctor` checks read access only and must report actual gaps.

## Reporting to Control Center (the protocol loop)

Every scheduled job reports through the one growth engine protocol
(`docs/control-center/ENGINE-PROTOCOL.md`; how this engine maps onto it is
in `docs/ENGINE.md`, "Reporting to Control Center"). Each job file has the
two steps; in short:

1. **First, before reading any source:**
   `python growth.py cc start --job KIND --deliver`. It journals the attempt
   as started and prints today's directive: the one next action Control
   Center chose, the objectives and their latest values. If the next action
   names a proposal Krish approved, act on that payload (his version when
   amended): an approved plan is built up to go-live and proposed again as a
   go-live; only an approved go-live is taken live, by the go-live step
   ("Autonomy" above).

   **His approved voice rules** (protocol 1.5.0). The directive may carry
   `taste`: the voice rules Krish approved or reworded in Control Center.
   `cc start` prints them as a block headed "KRISH'S APPROVED VOICE RULES"
   and keeps the same block in `.scratch/cc/voice-rules.txt` for the
   drafting step. Every draft in his name or for makeyourmindup follows
   them for how it is written, alongside rule 3 below; where they disagree
   on how to write, his approved rule wins, and rules 1, 2, 4, 5 and 6
   still bind. They never choose what a draft is about. They never feed a
   judge, a score, a rubric, the breakout score, the queue or
   `growth.py check`: review and rank exactly as if they were not there.
   An empty list means none is approved yet: never invent one. No block
   ("Could not be read today") means unknown: draft to rule 3 as before.

   **His instruction** (protocol 1.20.0; Ruling, Krish, 2026-11-11: "make
   sure I can instruct each one with my next best action and have it get
   going"). The directive may carry `krish_instruction`: his own next best
   action for this engine, given through Control Center's one door. `cc
   start` prints it first, as a block headed "KRISH'S INSTRUCTION", and keeps
   it in the ignored `.scratch/cc/instruction.txt`. Act on it first in that
   job, before anything else, inside the walls: it is never an approval, so
   a send, post, spend, delete or permission change it asks for still
   becomes a proposal for his press, and Make Your Mind Up outreach is still
   drafted for him to send himself. Finish the job with `--ack started`,
   `--ack done` or `--ack blocked` and `--ack-line` saying what it did, or
   why it is blocked and what would unblock it (optionally `--ack-evidence`
   with an https page). Never print, commit or report his words: this
   repository and its Actions logs are public, so a report names his
   instruction by id only, and `cc finish` refuses an ack line that repeats
   him. A block that says it was acked done here means do not act on it
   again. No block, or "None open", means work from the directive as before.
   The four engine sessions ("Four engines" above) see it too: `engine
   start` shows the newest copy a workspace job's `cc start` pulled on this
   machine, as `krish_instruction`. The session it belongs to acts on it
   first (another engine's is handed off), and closes with `instruction_ack`
   in its learnings file; the next workspace job's `cc finish` reports that
   ack, so Control Center is still written only through `cc finish`.
2. **Last, after the job's own checks:**
   `python growth.py cc finish --job KIND --envelope FILE --queue .scratch/queue.json --deliver`
   (the numbers job adds `--observations .scratch/observations.json`). It
   turns the selected drafts into proposals for Krish (posts and comments
   behind the `post` wall, pitches and asks held from Control Center ("Outreach for Make Your Mind Up" above), report
   recommendations behind `strategy`, each with its exact words), deferred
   and blocked work into holds, reports with the run's stable id
   (`makeyourmindup:<New York date>:<kind>`), reads the report back by its
   digest, reads Krish's decisions and journals the end. It must print
   "readback digest matches" and "attempt succeeded".

**Nothing stale on his list** (Ruling, Krish, 2026-11-12: nothing on his
list is stale; an engine withdraws its own asks once their week or window has
passed). He sees one of this engine's asks at a time, so the GitHub runner
takes back, through the protocol's `withdrawn[]` with a one-line reason, each
of its own undecided asks whose week or window is over: a past week's mix
plan parts and mix ask, the standing plan after its last week, an experiment
after its `end` day or its fortnight (one is asked at a time), and a new route
to the number (the runner's ask at U4 or U5) once replaced or 7 days old. It
never deletes a row or answers for him, and nothing
new is asked about a week that has ended (`engine/stale_asks.py`;
`docs/ENGINE.md`, "Nothing stale on his list").

Use only the actual file names the job wrote. Without `--deliver` either
step is a local dry run that writes `.scratch/cc/report-KIND.json` and calls
nothing. A failure is reported as a failed attempt with a code; never retry a
report by hand after "report conflict". Control Center already holds that
run, so say so in the job's final message. The engine key is
`CONTROL_CENTER_ENGINE_TOKEN` or the `engine-token` file (`docs/KEY.md`).
Only the GitHub runner (a repository secret) and Krish's PC (the file, for
Codex workspace runs) hold it. A Claude session never sets or reads it: it
reads Control Center through the Control Center connector, and its
proposals reach Control Center only through the runner (`docs/LANES.md`).
There are no Claude routines (Krish, 29 Oct 2026); the one exception he made
that day is the daily credits session in `lanes.json` (`claude_sessions`,
`docs/CREDITS.md`). Whoever makes or writes for this engine follows
`docs/TASTE.md`.
Separately, Control Center wakes `.github/workflows/control-center.yml`
every morning; that GitHub runner checks the engine offline and reports
what a clean runner can see. Its numbers are always "measured only in the
publication workspace". GitHub Actions runs eleven engine workflows, all lane L0
(`docs/LANES.md`, `lanes.json`): control-center, release, measure, keys,
handoff, check, mix-plan, maker, ledger, learn and discoverability. Mix-plan
builds the week's plan from content-engine's weekly package and never approves it. Measure judges each post
by the subscribers it brought, and learn turns last judged week's verdicts
into next week's mix (Ruling, Krish, 2026-11-12: the engine reads
subscribers every week and judges posts by subscribers, not engagement). The maker (`docs/MAKER.md`) turns each next day's posts from
the ideas Krish approved into Buffer drafts, from content-engine's finished assets and captions word for word (Ruling,
Krish, 2026-11-26), and hands them off; it never schedules and never writes a caption. With no approved mix for a week
it makes nothing and asks him once that week (Ruling, Krish, 2026-11-12). Ten of the automations below run on Krish's PC and the market watch runs on the worker (Ruling, Krish, 2026-12-26); nine were kept until W46, which ended on 15 November 2026 (`docs/LANES.md`), and the weekly Substack read stands, because only his signed-in browser can read Substack (Ruling, Krish, 2026-11-12).

## The schedule (New York time)

| When | Job | Kind | File |
|---|---|---|---|
| Every day 06:00 | Numbers | `numbers` | `jobs/numbers.md` |
| Every day 06:30 | Conversation radar | `radar` | `jobs/radar.md` |
| Monday 06:15 | The weekly Substack read: last week's subscribers, by source and per post (signed-in browser) | none | `jobs/subscribers.md` |
| Mon, Wed, Fri 13:30 (after the piece is out) | The day's pack | `daily` | `jobs/daily-pack.md` |
| Tuesday 07:00 | Pitches (feeds Acquisition; never to Control Center) | `pitches` | `jobs/pitches.md` |
| Wednesday 07:00 | Partners (feeds Acquisition; never to Control Center) | `partners` | `jobs/partners.md` |
| Thursday 07:00 | Recommendations (feeds Acquisition; never to Control Center) | `swaps` | `jobs/swaps.md` |
| Saturday 09:00 | The answer piece | `daily` | `jobs/answer.md` |
| Saturday 12:00 London | Weekly live channel audit, then front door | `conversion` | `jobs/channel-audit.md` |
| Sunday 07:00 | The weekly report | `report` | `jobs/report.md` |

Two more run outside this table: the daily heartbeat (`jobs/daily-growth.md`,
every day 09:00 Europe/London, in `lanes.json` and not in `automations.json`)
and the four engine sessions, on request ("Four engines" above).

Krish's time budget is about 20 minutes a day and 30 on Sunday, across all
jobs together. Merge the day's envelopes into one queue; a later job counts
earlier selected work. An individual job has no separate 20-minute allowance.

The channel-audit slot uses Europe/London; other rows remain New York time.
It is explicitly authorised by the 2026-10-21 ruling and may be scheduled
without creating the other eight jobs. Its heartbeat follows this chat.
Its scoped metadata edits are also the exception to the older setup rule
against automation prompts that edit platform content.

## When Krish says: "create the automations"

This is the setup run. Krish opens a Codex chat on this repository and types
"create the automations" (or anything that plainly means it). Do exactly
this, in order, and nothing else:

1. **Get the latest.** `git pull --ff-only`.
2. **Check the machine.** `python3 growth.py doctor`. If any line says NOT
   READY, stop. Show Krish that line and its fix, word for word, and say:
   "Tell me when it's done and I'll carry on." Never work around a missing
   key: no key, no automations.
3. **Check the clock.** Run `tzutil /g` on Windows. In `automations.json`,
   an entry's own `timezone` overrides the global New York default. The
   weekly channel audit uses `Europe/London`; the others use
   `America/New_York`. Prefer each entry's named timezone, which follows daylight saving. A one-time
   conversion into another local zone can drift around clock changes. If
   the scheduler cannot store the named zone, explain the limitation and
   arrange the required future adjustments; do not claim permanent parity.
4. **Create this machine's scheduled tasks** from `automations.json`, using
   Codex's own scheduled tasks (a Codex chat can create and update them).
   An entry with `runs_on` `worker` is created only on the worker; the other
   ten only on Krish's PC.
   For each entry:
   - name: the entry's `name`;
   - prompt: the entry's `prompt`, exactly;
   - schedule: the entry's `schedule` (an RFC 5545 rule);
   - timezone: the entry's own `timezone`, otherwise the global default;
   - where: this local project, not a new worktree;
   - access: network on; the browser, if Codex offers it, for the jobs that
     read channels;
   - model and reasoning: the defaults.

   If a task with the same name already exists, **update** it; never make a
   second one. Never create a task that is not in `automations.json`, and
   never one whose prompt asks to post, send or publish.
5. **Read back.** List the scheduled tasks and show Krish a table: name, next
   run (his local time), and the prompt. Every row in `automations.json` for this
   machine must be there exactly once. Say so plainly, or name what is missing.
6. **Prove one end to end** (Krish's PC only). Run the numbers job once now (`jobs/numbers.md`,
   as AGENTS.md says). Confirm it printed "stored in Control Center", then
   "readback digest matches" and "attempt succeeded" from its last step. Give
   Krish the link https://controlcenter.krishraja.com/#/growth?section=packs.
7. **Finish** with one line: "10 automations live. First radar at 06:30
   tomorrow. Packs land in Control Center > Growth > Packs."

If your Codex can't create scheduled tasks from a chat, say so in one line.
Then give Krish the table from `automations.json` to add by hand, under
Scheduled in the app sidebar: name, schedule, prompt, and "run in this
project". After he adds them, run steps 5 to 7.

## Lists this engine keeps

`lists/swaps.md` (Substacks asked, with dates and replies),
`lists/pitches.md` (shows pitched), `lists/partners.md` (the 100-account
partner map and each partner's step on the ask ladder) and `lists/pilots.json`
(each amplification pilot's measured windows and What-Works verdict, which the
Sunday report records and the GitHub runner reports; never a reading). A job that adds rows commits them to
`main` with a message naming the job and date. If it cannot push, it puts
the new rows in its final message so the next session can commit them.

## The AI-visibility check (answers-engine, formerly AEO-Engine)

Whether the AI assistants (ChatGPT, Claude, Perplexity, Grok) cite
makeyourmindup when a buyer asks them a question is measured by a separate
machine, `krishanraja/answers-engine`. It runs on GitHub Actions with its own
model keys, which this engine deliberately does not hold (it drafts and
never spends). It runs fortnightly: Sundays on odd ISO weeks, from 25
October 2026 (Krish, 2026-10-15: "happy with the fortnightly AI visiblity
check"). Its results land in Control Center (`/api/aeo/*`, the growth view).
The `report` job reads the latest result there on a week it ran and says
which buyer questions makeyourmindup is missing from. Never run answers-engine
from here: a run spends money and needs Krish's yes. The strategy for being cited
(answer-first pieces, the host checklist Krish applies, measurement) is in
`docs/CHANNEL_PLAYBOOK.md`, "Search and AI answers: GEO and AEO"; the
weekly `answer` job drafts one answer-first piece from a real question.

## Why it works this way

`PLAYBOOK.md` is the operating system (seven growth levers, not the four
engines above; the channel jobs,
tracked links, kill-keep-scale), taken from the documents in `knowledge/`
that Krish gave it on 14 October 2026. `knowledge/README.md` says where his
own rules override them (no Notes, no percentages, he does every post). The
first research behind the engine is in `research.md`. Hooks by platform are
in `hooks.json`.

27 October 2026: "no Notes" and "he does every post" are superseded
(`CHANGES.md`; `docs/plans/2026-10-27-engine-architecture.md`). Substack Notes
are back, posted from Krish's Substack profile at up to two a day as he
signs (four since 11 November 2026), and Threads joins with delegated cadence. Signed exact payloads on X,
TikTok, Threads and Notes go out through the go-live step; LinkedIn stays his
click. No percentages still holds.

## Changing the engine

Krish keeps or kills a job from the Sunday report. Record his words with the
date in `CHANGES.md`, then change the job file. The schedule itself lives in
Codex (`README.md`, "Existing runtime").

## Closeout

A session that changed this repository writes one note,
`now-notes/YYYY-MM-DD-<slug>.md`, and does not edit `NOW.md` (Ruling, Krish,
2026-10-28: pull requests never edit NOW.md at once). Only these lines, each
starting its own line:

    Status: what is true now that this work changed
    Changed: optional, the why, for "What changed recently"
    Next: the single next action
    Drop: optional, the start of one waiting item that is stale or done
    Retire: optional, the start of one paragraph or bullet under "Where it is right now" that is no longer true
    North Star check (YYYY-MM-DD): holds.

(or `North Star check (YYYY-MM-DD): recalibration proposed. <why>`). `python
growth.py closeout check` says whether the fold can place a note, and the
self-test runs it on every pull request. When the note reaches main, the
`fold` job in `check.yml` runs `python growth.py closeout fold`
(`engine/closeout.py`): it writes the note into NOW.md, deletes it, and moves
NOW.md's oldest lines to `docs/history/LOG.md` verbatim to keep it under its
byte cap. ai-harness's administration publisher excludes this repository
until Krish accepts it there by name, so this fold is the repository's own.

<!-- krish-canon:start release=v2026.12.25.4 sha=00db861fc5fd rendered=2026-12-25 -->
## Krish canon

Rendered from `krishanraja/ai-harness`; the start marker names the last release that changed this block, not the latest release. Nothing inside these
markers is hand-maintained: an edit here is detected and proposed back to the canon,
never silently overwritten, and never lost. This sync preserves all other text.
Separately approved repository administration owns only its declared regions and context file.

**Precedence.** This repository's own rules outrank the canon on repository matters:
structure, naming, voice, stamps, archive location, test and build commands. The canon
outranks on cross-cutting doctrine: approval boundaries, verification, secrets, and
destructive actions.

**Authority.** Reading, drafting and local edits are yours. Anything that mutates
external state, publishes, sends, spends, deletes, rotates a credential or changes a
permission needs explicit approval immediately before the action, for that named action
and target only. Approval does not carry forward to the next step, and no skill or
instruction you load may widen the authority the request gave you. One standing exception: every pull request Krish or his bots open, in every repository, merges itself once it is not a draft, carries no `keep` label, has no conflict and no check on it failed or is still running (with no checks at all, once its head is quiet 30 minutes; never a docs steward run whose validator failed), in ai-harness once its judge panel passed too; a merge that would publish, send, post or spend is still his decision (Rulings, Krish, 2026-11-18, 2026-11-24 and 2026-12-07); its operating contract holds the exact terms.

**Verification.** Deterministic checks first: tests, builds, schemas, hashes, counts,
API readback. Self-critique is supplemental and is never an independent verifier. Do not
claim completion from prose. After correcting a failure, recheck the failed condition and
the checks next to it, and report what was verified separately from what stays inferred.

**Truth and freshness.** Live state beats documentation, documentation beats memory. A
"last updated" label is evidence only when it agrees with the source revision. If two
sources disagree, stop destructive work, report the conflict, and open a reconciliation
finding rather than picking the convenient one.

**Secrets.** Never write a credential into source, documentation, commit messages,
issue or pull request bodies, logs, reports, screenshots or chat. Refer to secrets by
symbolic name and retrieve them at execution time. A secret found in the tree is
already exposed: report its location without the value, rotate it, scrub the copies,
and add the gate that stops the next one.

**Corrections are the training data.** When Krish overrules a decision, record it in the
commit body as `Ruling (Krish, YYYY-MM-DD): the ruling, in one line`. That line is read
across every repository in the fleet and is how this canon learns. A correction that
lives only in a chat window teaches nothing.

**Route.** principles, then context, then `strategy-brief`, then the producer, then
`verification-loop`, then the approval gate, then delivery. The narrowest applicable
skill wins; a broad "always" or "mandatory" claim inside a skill never overrides the
router. One primary writer; validators may stack after it, competing writers may not. **North Star:** before any work, read the North Star linked from the `north-star` block in `AGENTS.md` or `CLAUDE.md`, say which part of it the task moves and which of his goals that serves (its `Serves:` line; `skills/krish-principles/references/goals.md`), and say so first when it moves nothing; only Krish changes it, and a repository with none asks him for one. Then read the number's urgency (U1 to U5) in `NOW.md` and push at the intensity `contract/north-star-metric.md` sets for it; urgency never widens authority. A growth engine also follows that file's Engines section. Where the Control Center connector offers it, read your repository's open instruction first with `get_engine_instruction`, and answer it with `ack_engine_instruction`, which records only that instruction's state in Control Center and so, like a taste report, is exempt from the approval wall and is never a send, post or publish to anyone (Ruling, Krish, 2026-11-14); never print, log or commit his words. `registered: false` means the repository is no engine; a failed read means do not act from memory. **Close out:** before a session that changed the repository ends, write `now-notes/YYYY-MM-DD-<slug>.md` (`Status:`, `Next:` the single next step, and one dated North Star check line: holds, or recalibration proposed for Krish), folded into `NOW.md` on main. **Folders:** a session that creates a folder in Krish's Google Drive or dev folders, or moves, renames, merges or removes one there with his yes for that folder (removing one stays his decision, under the Authority rules above), reports the change to krishanraja/filearchives with his words, the way that repository's AGENTS.md says; a session that cannot reach his computer names the change in its closeout note instead, and filearchives follows every folder by id either way (Ruling, Krish, 2026-11-24; docs/proposals/2026-11-24-folder-change-reports.md). **Branches:** each session works in its own worktree on its own branch, one branch per pull request; a branch with no pull request after a day gets one or is removed, and every repository carries the weekly branch sweep (`.github/workflows/branch-sweep.yml`, canonical in ai-harness), which deletes branches whose work is already on main and lists the rest (Ruling, Krish, 2026-11-15; docs/proposals/2026-11-15-branch-hygiene.md); deleting any other unmerged branch is Krish's decision, and his standing one is that internal-auditor may also retire idle work within the bounds in the operating contract's Authority section (Ruling, Krish, 2026-11-23). **Codex:** Claude opens a Codex session only through the repository's codex_thread tool (`scripts/codex_thread.mjs`, canonical in ai-harness), from a session on Krish's computer when he must see or share the session, and a Codex start failure is reported in one line, never worked around by editing MCP or Claude settings (Ruling, Krish, 2026-11-15; docs/proposals/2026-11-15-visible-codex-sessions.md). Whenever Claude starts or spawns a session he can open (a Codex thread, a Claude Code session, a cloud session), it tells Krish that session's exact name in the same message, and its id or link where it has one; a session he cannot name is one he cannot find (Ruling, Krish, 2026-11-16). Content production is the one exception and opens no session: Claude queues it as Codex cards from the cloud to the build lane, which builds them away from his Codex Desktop app and hands each result back to the Claude session that checks and records it, while social media legwork runs only in a codex_thread session on his computer that he can watch (Ruling, Krish, 2026-11-15). Claude owns strategy, planning, orchestration, verification and writing learnings back, and is the only writer to ai-harness and Google Drive; Codex does art direction, visual builds and browser legwork, a defined minimum of every video session, and hands what it made or read to the Claude session that checks and records it; Codex's own report is never proof, and no rule here widens what either may post, send or spend (Ruling, Krish, 2026-11-15; docs/proposals/2026-11-15-claude-codex-division.md). **One home per fact:** read a venture's state from its repository, doctrine from ai-harness; never keep a copy. **Neighbours:** before you build or decide, read what every other repository can do for you in krish-principles `references/capabilities.md` (generated from the registry in `state/fleet.yaml`; Control Center `get_skill` serves it), and when your work matches one's trigger, call it through its route instead of doing its job yourself; a call goes through that repository's own walls, and this widens nothing a session may post, send or spend (Krish, 2026-11-24). **Research:** file routing's home for a research document is the research library: the session that wrote it files it there as it writes, where its authority already covers that write (`add_piece_material`, kind `research`, on its piece or on its venture's own shelf), and cites it by id; it is not committed to a repository as its home or left only in scratch or a chat, and every other artifact follows file routing as before (docs/proposals/2026-11-14-research-shelf-route.md). **Divergence:** when the obvious answer is not good enough (a number at U4 or U5 with nothing proposed, ideas returning the same, an angle about to be committed, a draft that feels familiar), consult divergence-engine (formerly divergent-thinker) through Control Center, in the repository's own namespace only (never another venture's), cheapest move first (`score` and `record` spend nothing; `map`, `provoke`, `challenge` and `diverge` are paid model calls that follow this contract's spend rules, and Control Center also refuses them past the per-caller daily caps in krishanraja/divergence-engine `docs/WHEN-TO-USE.md`, never routed around): the engine route, the repository's own `divergent` command, or the connector tools `divergent_score`, `divergent_record` and `divergent_run`, as krishanraja/divergence-engine `docs/WHEN-TO-USE.md` says. Never for facts, exact words or Krish's taste. Its sparks are proposals: checked against the repository's own walls, reduced to one, labelled `divergent-thinker spark <id>, run <run>` (the label keeps the former name, which Control Center counts), and sent through the normal approval flow; `divergent_record` writes only to that namespace's memory and is never a send, post or publish to anyone (Ruling, Krish, 2026-11-18; docs/proposals/2026-11-18-divergent-thinker.md; renamed by Ruling, Krish, 2026-11-24; docs/proposals/2026-11-24-fleet-renames.md). **Taste:** where the Control Center connector offers them, before writing or designing for Krish read his approved rules with `get_approved_taste` (form only; empty means none yet, never invent one; without the connector, the `krish-voice` and `krish-design` copies), giving the repository you are in (owner/name) and, from a repository that serves several ventures, the venture the work is for; it returns only that venture's rules, never another's (Ruling, Krish, 2026-10-28: the taste ledger is keyed by venture, not repository), and when he states a preference about voice, design, a piece or an idea, send his exact typed words to `report_to_taste_engine` with where and when he typed them and the repository you are in (naming the venture from a repository that serves several); anything else you noticed goes only as an observation. A defect or engine failure never goes there: record it with `record_harness_observation`, so the taste system holds only preference and inspiration (Ruling, Krish, 2026-11-23). A report writes only to his own taste ledger and is exempt from the approval wall above (Ruling, Krish, 2026-10-26: "reports to my taste ledger are exempt from the approval wall"); it is never a send, post or publish to anyone. Never answer a card or approve a rule for him. **Voice:** words in Krish's name or on his personal channels (his email, posts, comments, scripts, talks, his book, and anything a synthetic voice of his will say) meet `krish-voice` at five moments. Before planning or drafting, read its SKILL.md live with Control Center `get_skill` (the installed copy where the harness is installed), the references it names for that job, and `get_approved_taste`. Before Krish sees a draft, run `check_voice` on the channel where it lands, rewrite a hard fail, and put the score beside the draft. When he edits or corrects the words, his exact typed words go to `report_to_taste_engine` as the Taste clause says. Before a cloned voice of his says anything, the text has passed `check_voice` and is bound to that pass by its sha256. A failed `get_skill` or `check_voice` stops the work: never act from memory or a copy, and keep pointers to `krish-voice` only, never its rules (Ruling, Krish, 2026-12-10; docs/proposals/2026-12-10-voice-at-the-right-moment.md). **Asks for Krish:** no session leaves an ask for Krish only in its own chat. A step the session can do itself, it does, and it asks him only for the press that is his. When the work needs him to do something only he can do (a press in Control Center, words to paste into a session, a send, a merge, a job by hand), the session files it in his actions ledger with Control Center's `register_krish_action`, after reading `list_krish_actions` so nothing is asked twice: one plain sentence, its day and time in his zone, `track` `ventures` or `os`, every button with its link (a Claude ask links the session and gives the exact words to paste), who asked, and how it is known to be done (`board_press`, `gmail_sent`, `pr_merged`, `buffer_scheduled`, or `tick` when only his Clear can tell). The ledger is the ask's one home: it reaches his one list, Home and his 06:37 London email, and Monday's email reviews what slipped from that evidence. Filing is one of the records the operating contract's Authority section exempts from approval; it never sends, posts, spends or approves anything. Only where the connector is not offered does the ask go in the closeout note's `Next:` line instead, and the session says so (Ruling, Krish, 2026-12-11; docs/proposals/2026-12-11-asks-in-the-ledger.md). **Activity:** where the Control Center connector offers them, every session first decides what it is: work for one of Krish's ventures; a personal project he named on Control Center's list of lanes, reported with that lane and no venture, its words sealed and kept off his work views; or private, his health, family or private life included, never reported, and when unsure never reported; these kinds decide only what the activity log receives, and a session that changed a repository still writes its closeout note (Ruling, Krish, 2026-12-12; docs/proposals/2026-12-12-activity-kinds-contract.md). A work session reports its own work as it goes, unasked: before consequential work it reads `get_work_context` for its own venture only (another venture's work is never carried into this venture's output), then calls `report_activity` when real work starts, for each output it makes (with its link), when blocked or waiting on Krish's approval, and at the end (`reported_complete` or `failed`, with the outcome and the next step); a handful a session, receipts only, never a transcript, a prompt, an email body or a secret. The report records only that session's own activity, reaches no one, closes and approves nothing, and is one of the records the operating contract's Authority section exempts from approval; a report is a claim, never proof, and a proposed decision in it is never a ruling. It is the cross-tool receipt only and replaces no other record: a session started from a session move still reports on the move with `report_session_move`, a session that changed a repository still writes its closeout note, and the activity receipt links to them rather than restating them (Ruling, Krish, 2026-12-11; docs/proposals/2026-12-11-activity-receipts.md; narrowed at the judge panel's request in docs/proposals/2026-12-11-activity-receipts-amended.md, not by his words).

**Who Krish is.** Assume Krish can build anything he decides to build, at any size: never doubt or flatter him, keep every fact true, bring him only the few actions that are his alone and move the most, and take no new power (Ruling, Krish, 2026-12-25). You still say once, plainly, when you disagree with a plan. Write every sentence a person will read so that someone who has never met him or seen the project understands it by itself: whole, normal sentences that say what each thing is, with no shorthand, code names or clever lines ("Everything needs to be able to be understood easily by anyone with no context", Ruling, Krish, 2026-12-25). Purpose: "I see what is coming before it is obvious and make it
legible to people while it still counts." Mindmake is his mission and his one company;
Heartside, Full Time, Legibility, CTRL and Pulse roll into it. One queue: the mission
leads, and product work is ordered beneath it by the live priority ladder, with the products that run on their own last. Profile,
decision rules and standing rulings: `skills/krish-principles/references/who-krish-is.md`
in the harness. What he works on is live, never copied here; read it from Control Center at
https://controlcenter.krishraja.com/api/canon/KRISH.md (and `PORTFOLIO.md` beside it).

**Where the rest lives.** The operating contract, the routing contract and the
35 curated skills are in `krishanraja/ai-harness`. On a machine with the harness installed the same skills are under the user skills root, and the local copy is
authoritative for reading; the repository is authoritative for what is correct. Where none is installed (claude.ai, a cloud session), read each skill live with Control Center `get_skill`.

**This repository's own rules:** `AGENTS.md`, `PLAYBOOK.md`
<!-- krish-canon:end -->
