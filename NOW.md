---
repo: krishanraja/growth-makeyourmindup
product: makeyourmindup growth engine
as_of: 2026-12-26
head: a86de63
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

## Where it is right now (as of 2026-12-26)

<!-- north-star-state {"week_of":"2026-12-14","week_target":1312,"current":0,"current_as_of":"2026-12-20","current_source":"Substack new-subscriber emails to Krish's inbox, New York week of 2026-12-14: 0 new, 0 organic; counted by Control Center","urgency":5,"urgency_reason":"under 40% of the week's target two weeks running (0% now)"} --> **North Star number: U5, stalled.** New publication subscribers a week from organic posts and shares, zero paid: 0, against 1,312 in the week of 14 December 2026, on the way to 2,500 by 28 December 2026. Everything else pauses unless it moves the number.

Lifecycle: live. The detail is in `README.md`.

- Krish said on 26 December that a post from the week's mix may use the one X slot a day. It is still saved in Buffer as a draft and posts only when Krish approves it there. (2026-12-26)
- Each post's review record can now say what it was checked against, which other versions were made and why this one won (`docs/MIX.md`, `mock_choices`). content-engine writes the reason, and it has not sent one yet, so records say nobody recorded why. It never holds a post. (2026-12-26)
- The daily report now reads the recorded boosts. `paid_boosts_usd` is a number only when all five ads platforms were read after a week ended; until then it is missing, and its reason says what the seven recorded boosts cost and when anyone last looked. (2026-12-26)
- A GitHub job can now build the week's plan with no model (`.github/workflows/mix-plan.yml`, `docs/MIX.md`, "Built by a job"). It waits for content-engine's first weekly package. Every Sunday at 14:23 UTC it checks that next week has a plan, and with none it posts one hold naming content-engine and fails. (2026-12-26)
- content-engine can now send its weekly package as a link with a sha256, because a full week with captions is bigger than one GitHub message allows. The job reads the file, checks it is the one named, and builds the same plan (`docs/MIX.md`, "Built by a job"). No real package has arrived yet. (2026-12-26)
- The counted subscribe link has a written ten-minute test (`docs/SUBSCRIBE-ROUTE-TEST.md`) and is still off. A test now refuses to switch it on before somebody signed out, on a phone, has followed it, subscribed, had the welcome email and unsubscribed. Nobody has walked it yet, and turning it on is Krish's. (2026-12-26)
- The protocol copy is Control Center's final 1.62.0 bundle, byte for byte. It adds a weekly forecast on a number and a hold that names an old reading. The morning and Monday runs now read every one of Krish's decisions from the last two weeks. They used to read one page, the oldest 100, so past that count they would have missed the newest. The jobs that make and release posts already read every page. (2026-12-26)
- Outreach to other people's audiences now has a weekly reading, one tagged subscribe link for each partner, and one command to record a send or an answer (`jobs/lattice.md`). The Monday report carries the counts. No ask has been recorded as sent. This engine drafts and Krish sends, by the ruling of 5 November 2026. (2026-12-26)

## What changed recently

- 2026-12-26 `engine/run/paid_audit.py` counts a boost read twice once, keeps pounds apart from dollars, and never turns an unread week into zero. Step 4 and Y9a in `docs/GET-GOING.md` are ticked.
- 2026-12-26 `growth.py run weekplan` lays out the week from a `growth-week-package/1` and hands it to the existing handoff, which puts it on Krish's list. Only a synthetic package has been through it.
- 2026-12-26 `growth.py experiment start` works out the weeks and the link for each, and records them with `--write` (`docs/ENGINE.md`, "Relationships and experiments").
- 2026-12-26 `engine/run/maker.py` no longer ties the reminders to the dates in `specs/standing-plan.json`. Krish's no to that plan still keeps its own weeks quiet, and no other week.
- 2026-12-25 The engine's level names, the title and why of its U4 or U5 ask, and the tests that pin them follow the fleet's fixed names of 25 December 2026. The reason a machine reads, the protocol's field names, the ids and the close events keep their words.
- 2026-12-24 The current documents were read against the code. Engagement taps at U5 (25), Substack Notes a day (four), the workflow clocks, the key list, the seven Buffer channels and the dropped series names are corrected, the README lists every current document, and a test now fails when they drift or a link breaks. `invariants/failures.json` has its first new entries since 15 November, F134 to F140.
- 2026-12-23 The validation guide covers the shared font check and how to verify a closeout when another change lands. No live drafts were made in these checks.
- 2026-12-23 The weekly handoff separates editorial review, plan approval and channel limits. Offline tests cover the year change and competing board decisions. No permissions changed.
- 2026-12-22 The GA4 reader counts a replay once. The referral guide and offline tests cover delivery, consent, signup and recovery. No publishing authority or mix weight changed.
- 2026-12-22 Both counted only the runs named check. That is the only workflow on pull requests here today, so nothing slipped through, but a second one could have been red and ignored. The same gap was live in makeyourmindup's guard. A test now fails until a new workflow on pull requests is added to the guard's list.

## What is next and what is waiting on Krish

- Next (2026-12-26): Growth Publishing checks the 28 December package, news sources, clip rights and current board decisions by Sunday 27 December using jobs/mix.md. If no plan exists, the maker's next run says so and fails.
- Waiting on Krish (11 November): run Tasks 2 and 4 of the Cowork subscriber-push brief, the subscribe surfaces and the ranked swap list for Acquisition (`docs/briefs/2026-11-11-cowork-substack-subscriber-push.md`). Its Task 1 reading is now the weekly subscriber job (`jobs/subscribers.md`, first run 12 November) and its Task 3 profile links are the browser audit's (`jobs/channel-audit.md`, approved 12 November).
- Waiting on Krish (10 November): his yes or no on one outreach draft at his gate, a recommendation ask to Nate's Newsletter. Its author, Nate B. Jones, wrote the post it cites, read in full; it passed `growth.py check` and the voice check. He sends it from his own Codex session, on the exact draft he approves. Three more are held, not at his gate, until their source is read in full: pitches to Claire Vo (How I AI) and Dan Turchin (AI and the Future of Work), and an ask to Gennaro Cuofano (The Business Engineer). Rows are in `lists/swaps.md` and `lists/pitches.md`; exact words stay in the ignored `.scratch/`.
- Waiting on Krish (10 November): two rulings, nothing built until he gives them. At U5, may the swaps and pitches jobs research more than three a run (`intensity.json` raises only posts and engagement taps)? Is one honest follow-up, seven or more days after no reply, allowed under "no follow chasing" (rule 5)? The third question, whether Substack shows subscribers per Note, was answered by the 12 November read: it found per-item subscriber metrics for posts and for Notes (two items inspected, not the whole week).
- Waiting on Krish (30 October): whether a past piece's repurposed carousel belongs in the Sunday mix or goes live per post. Today it is not in the mix, so the derived lane neither makes nor releases it.
- Waiting on Krish (29 October, not re-checked since): six set-up answers. The Canva Cowork prompt (retired with the Canva lane on 26 November); the Substack handle (@mindmake belongs to another profile named Mindmake); the Buffer plan purchase, his click; whether the blind send-test reader gets the North Star persona (`send_test.reader` in `social/share.json`) and whether share asks are refused beyond snackable posts (`share_cta_scope`); and his own handles and address that spell his name, which public copy can no longer carry.
- Waiting on Krish (11 November, optional): one instruction from Control Centre's Engine drawer, to prove protocol 1.20.0 live end to end. The runner acks it received, then a workspace job or an engine session acks started, done or blocked.
- Open elsewhere: the GA4 paid event name (`invariants/ga4.json`; `sign_up` is verified, 12 November), and the Wave 2 fields Control Center was asked to name on 29 October, not re-checked since (`docs/briefs/2026-10-29-wave2-content-engine-and-control-center.md`).
- North Star check (2026-12-26): holds.

## Read next

- `docs/NORTH_STAR.md`: the North Star, its number and its weekly ladder.
- `README.md`: what this repository is and how it runs.
- `docs/history/LOG.md`: what this page used to say, verbatim.

## Do not trust

Do not treat old draft IDs as immutable creative approvals: the Instagram and LinkedIn pilot revisions supersede their preserved before states. The rejected TikTok image revision and prior X draft remain held. Do not infer completed audit coverage, live automated posting or financial ROI from a prepared review pack. The maker's failed runs from 30 October to 11 November were the loud hold for weeks whose mix plan or slots record never reached Control Center, not a fault in its code; since 12 November a week with no approved mix raises one ask instead, and since 26 November it drafts nothing (`docs/MAKER.md`, "With no approved mix").
