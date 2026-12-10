---
repo: krishanraja/growth-makeyourmindup
product: makeyourmindup growth engine
as_of: 2026-12-10
head: 305569c
lifecycle: live
production_url: none
state_doc: README.md
history_log: docs/history/LOG.md
truth_files: [docs/NORTH_STAR.md]
authority_order: [docs/NORTH_STAR.md, README.md]
steward: https://github.com/krishanraja/ai-harness/blob/main/docs/steward/RUNBOOK.md
---

# makeyourmindup growth engine: where it is right now

## What it is

Since 26 November 2026 (Ruling, Krish): Content-engine makes every asset (hero pieces, carousels, memes, Substack Notes images and copy, captions and titles per channel, covers, thumbnails, cuts and the weekly edition package) and hands Growth finished, approved assets with captions in the piece manifest; growth-makeyourmindup grows the channel: posting, scheduling in Buffer, the edition's Substack placement, distribution, the subscribe route, measurement, learning, mix.json and experiments, and reports performance back. This engine makes no asset and writes no caption
(`docs/ENGINE-BOUNDARY.md`, "26 November 2026").

The makeyourmindup growth engine: it plans, schedules, posts and measures the work that brings new readers to the publication, and drafts its outreach and engagement, with no paid boosts. It runs as four engines, one per session (Acquisition, Engagement, Publishing, and Measurement and Allocation), beside ten GitHub Actions workflows and ten PC automations: nine kept until W46, and the weekly Substack read (`jobs/subscribers.md`), which stands.

## Who it is for and why it matters for Mindmake

People who make the calls or make the work in the creative, arts, music, entertainment, media and sports industries (`docs/NORTH_STAR.md`, narrowed 26 Nov 2026). Start with `docs/V5-REBRAND.md`.

## Where it is right now (as of 2026-12-10)

<!-- north-star-state {"week_of":"2026-11-09","week_target":162,"current":0,"current_as_of":"2026-11-15","current_source":"Substack new-subscriber emails to Krish's inbox, New York week of 2026-11-09: 0 new, 0 organic; counted by Control Center","urgency":5,"urgency_reason":"under 40% of the week's target two weeks running (0% now)"} --> **North Star number: U5, stalled.** New publication subscribers a week from organic posts and shares, zero paid: 0, against 162 in the week of 9 November 2026, on the way to 2,500 by 28 December 2026. Everything else pauses unless it moves the number.

The last reading is the whole week of 2 November: 1 new subscriber of 86, all sources and organic alike, read from Substack on 12 November (`jobs/subscribers.md`). The week of 9 November (162 on the ladder in `docs/NORTH_STAR.md`) is not measured yet: the engine's own reading of an unmeasured week is U4 (`engine/intensity.py`), raised to U5 by Control Center's directive, so the runs go at U5 and the subscriber push is on. The line above changes only on a measured reading: `growth.py run subscribers ingest` or `growth.py run northstar` from a capture, or Control Center's North Star refresh from this engine's own live report.

Lifecycle: live. The detail is in `README.md`.

- Ruling (Krish, 2026-12-10) recorded in CHANGES.md: while makeyourmindup is quiet, Krish's own X, TikTok and LinkedIn take that week's news, and his personal TikTok ends on his Brain Food bio link. (2026-12-10)
- Cowork set Buffer X to 7 slots and TikTok to 0, set the X, Threads and YouTube links, and recorded the baseline counts in docs/reviews/2026-12-10-personal-accounts-baseline.md (TikTok native median 274, X 16 followers, Threads 0). (2026-12-10)
- Decision 20 is signed (2026-12-10): Threads kept, X only unscheduled drafts awaiting Krish's approval, TikTok native only with no Buffer writes, Facebook trial to 27 Dec, and the capability refresh now writes social/tools/buffer.json. (2026-12-10)
- Decision 20 is rewritten to the personal social media plan of 10 Dec 2026 and still unsigned: Threads kept, X approval-only (drafts for Krish's yes, 7 slots a week), TikTok frozen in Buffer because Krish uploads it natively. The gate for posts in his name is docs/PERSONAL-ACCOUNTS-GATE.md; content-engine drafts his X and TikTok, growth-mindmake his LinkedIn. (2026-12-10)
- The week's signed set and the edition gate are code, built and off. engine/run/autorelease.py week_schedule_lane accepts a week_schedule press (from Control Center's decisions, or the board's own press once content-engine serves board.week_schedule) bound to the sha256 of the set's exact text (schema growth-week-schedule/1, a go-live line plus its kind, post or question). A set that is not the text he pressed, or a line that does not recompute to its own digest, is refused loudly; a line whose Buffer draft rebuilds to another digest holds as draft_differs_from_signed; a channel neither kept nor on an open trial holds as channel_not_kept, and a non-pinned Buffer channel id as channel_id_not_pinned, before any read. The whole week holds while the previous Saturday's Brain Food did not send, and the Saturday Note line (kind question, Substack Notes, that Saturday) releases only once that day's edition has sent, read from engine/run/edition.py edition_sent_at (part C's record with its new sent_at field, else the Saturday card's sent state). A released Instagram post whose caption ends on a keyword line in specs/keywords.json is counted in the run summary's next_steps; the step itself, 'Arm BRIEF on Instagram post <id>', reaches Krish first in the measure report's next_steps once Buffer has sent the post (engine/run/measure.py arm_steps), never in the public log. The switch is WEEK_SCHEDULE_LIVE, False: off, the lane only counts presses and reads nothing. (2026-12-09)
- The subscribe gate is code with a per-channel rule table, built and off. engine/subscribe_gate.py FIELD_RULES: Instagram carries no URL in its words and ends on a profile line (status in_use or approved) or an armed keyword line from the new specs/keywords.json; Facebook carries its tagged link in firstComment; Substack Notes in its linkAttachment card; YouTube in its description; Facebook and Notes words carry no subscribe link. engine/run/autorelease.py calls subscribe_gate.errors directly on the signed line and again on the exact editPost it is about to send, and engine/run/buffer_drafts.py on the exact createPost, refusing before any request. engine/run/buffer_api.py with_link writes the one link in its field (Facebook firstComment, the Notes card), never into the words, and never overwrites a field. The switch is intensity.json conversion link_field_rules_live, false: while it is off every channel is gated exactly as before. BRIEF is listed with its approved line and armed false; the plan's new profile line is listed as proposed. (2026-12-09)
- The channel audit carries the bios' move to the week's question card, proposed and off (makeyourmindup Build 5 of the plan approved on 8 Dec 2026), committed on a branch, not merged and not live. jobs/channel-audit.md now names makeyourmindup.ai/q?from=<channel> for Instagram, YouTube, Facebook and TikTok, and /q for frozen X, read from content-engine config/subscribe-links.json bio_route; while bio_route.on is false the approved table of 12 Nov stands and nothing changes. Threads gets no link; LinkedIn stays Krish's. (2026-12-09)
- The keyword ledger and the keyword DM's links are code. engine/run/measure.py reads the cover counter (go:subscribe, signup and visit by from and src) from Control Center's directive behind features.site_counts, joins it to each row of specs/keywords.json armed_posts (new, empty: nothing is armed until the BRIEF proof passes), to the Reel's Buffer views and comments and to GA4 by the DM's utm_content, and the measure job keeps one row per armed post in the ignored .scratch/measure/keyword-ledger.json. The report carries a counts-only counter line and one line per armed post; the public log carries only the ledger's shape. Every cell is a dated reading or unknown with why, never zero for a reading nobody took; ManyChat's own counts are unknown here (read in its UI each Friday). `growth.py link dm <piece id> --article <url> [--day] [--channel]` (also `growth.py run link dm`) prints both DM links on the counted /go exit at from=ig, src=dmb-<MMDD> and utm_content <piece id>-dmb-<MMDD>, and says "not live" while counted_route_live is off. The ManyChat build sheet and the keyword-dm plan now say one message with two links, the /go link, the src rule and the arming rule, with the email step parked (M4). experiments.json keyword-dm names its measures and its subscriber source, from=ig src=dmb-*. (2026-12-09)

## What changed recently

- 2026-12-10 Krish locked the plan on 10 Dec 2026 (questions 1, 3 and 4 answered yes).
- 2026-12-09 B3, B4 and M1 of the ManyChat and Buffer plan Krish approved on 8 Dec 2026, the growth side. jobs/edition.md part C now records sent_at. Nothing was sent, posted, scheduled or spent, and no Buffer, ManyChat or Substack call was made.
- 2026-12-09 B2 of the ManyChat and Buffer plan Krish approved on 8 Dec 2026, the gate and the link field. Nothing was sent, posted, scheduled or spent, and no Buffer or ManyChat call was made.
- 2026-12-09 jobs/channel-audit.md (one section).
- 2026-12-09 M1, M2 and M4 of the ManyChat and Buffer plan Krish approved on 8 Dec 2026, the growth side. Nothing was posted, sent, scheduled or armed, and no Buffer, ManyChat or Control Center call was made.
- 2026-12-09 jobs/edition.md, steps 3 and 5.
- 2026-12-09 B1 and B5 of the ManyChat and Buffer plan Krish approved on 8 Dec 2026, the freeze and the Facebook trial. Nothing was sent, posted, scheduled or spent, and no Buffer or ManyChat call was made.

## What is next and what is waiting on Krish

- Next (2026-12-10): Krish judges the mock week (3 TikTok scripts, 7 X posts, 1 LinkedIn teardown) sent to the coordinating session.
- Waiting on Krish (11 November): run Tasks 2 and 4 of the Cowork subscriber-push brief, the subscribe surfaces and the ranked swap list for Acquisition (`docs/briefs/2026-11-11-cowork-substack-subscriber-push.md`). Its Task 1 reading is now the weekly subscriber job (`jobs/subscribers.md`, first run 12 November) and its Task 3 profile links are the browser audit's (`jobs/channel-audit.md`, approved 12 November).
- Waiting on Krish (10 November): his yes or no on one outreach draft at his gate, a recommendation ask to Nate's Newsletter. Its author, Nate B. Jones, wrote the post it cites, read in full; it passed `growth.py check` and the voice check. He sends it from his own Codex session, on the exact draft he approves. Three more are held, not at his gate, until their source is read in full: pitches to Claire Vo (How I AI) and Dan Turchin (AI and the Future of Work), and an ask to Gennaro Cuofano (The Business Engineer). Rows are in `lists/swaps.md` and `lists/pitches.md`; exact words stay in the ignored `.scratch/`.
- Waiting on Krish (10 November): two rulings, nothing built until he gives them. At U5, may the swaps and pitches jobs research more than three a run (`intensity.json` raises only posts and engagement taps)? Is one honest follow-up, seven or more days after no reply, allowed under "no follow chasing" (rule 5)? The third question, whether Substack shows subscribers per Note, was answered by the 12 November read: it found per-item subscriber metrics for posts and for Notes (two items inspected, not the whole week).
- Waiting on Krish (30 October): whether a past piece's repurposed carousel belongs in the Sunday mix or goes live per post. Today it is not in the mix, so the derived lane neither makes nor releases it.
- Waiting on Krish (29 October, not re-checked since): six set-up answers. The Canva Cowork prompt (retired with the Canva lane on 26 November); the Substack handle (@mindmake belongs to another profile named Mindmake); the Buffer plan purchase, his click; whether the blind send-test reader gets the North Star persona (`send_test.reader` in `social/share.json`) and whether share asks are refused beyond snackable posts (`share_cta_scope`); and his own handles and address that spell his name, which public copy can no longer carry.
- Waiting on Krish (11 November, optional): one instruction from Control Centre's Engine drawer, to prove protocol 1.20.0 live end to end. The runner acks it received, then a workspace job or an engine session acks started, done or blocked.
- Open elsewhere: the GA4 paid event name (`invariants/ga4.json`; `sign_up` is verified, 12 November), and the Wave 2 fields Control Center was asked to name on 29 October, not re-checked since (`docs/briefs/2026-10-29-wave2-content-engine-and-control-center.md`).
- North Star check (2026-12-10): holds.

## Read next

- `docs/NORTH_STAR.md`: the North Star, its number and its weekly ladder.
- `README.md`: what this repository is and how it runs.
- `docs/history/LOG.md`: what this page used to say, verbatim.

## Do not trust

Do not treat old draft IDs as immutable creative approvals: the Instagram and LinkedIn pilot revisions supersede their preserved before states. The rejected TikTok image revision and prior X draft remain held. Do not infer completed audit coverage, live automated posting or financial ROI from a prepared review pack. The maker's failed runs from 30 October to 11 November were the loud hold for weeks whose mix plan or slots record never reached Control Center, not a fault in its code; since 12 November a week with no approved mix raises one ask instead, and since 26 November it drafts nothing (`docs/MAKER.md`, "With no approved mix").
