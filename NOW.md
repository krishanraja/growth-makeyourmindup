---
repo: krishanraja/growth-makeyourmindup
product: makeyourmindup growth engine
as_of: 2026-12-26
head: 9aa175e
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

- Release can now match an idea Krish approved on content-engine's board to its post in the weekly plan, and only with the exact files and words Krish approved. The planner keeps an idea on the day Krish approved it for. Neither changes anything until content-engine sends those fields. (2026-12-26)
- One test sign-up through the front page's email box on 26 December was counted by the site as a reader. The report now leaves it out of the site's own sign-ups and says so. (2026-12-26)
- The 26 December plan is built here. Waiting on Krish: start the weekly market watch by pasting the words in `jobs/market-watch.md` into a Claude session on the laptop, set the Instagram profile link on the first Monday of the profile link test (`docs/ENGINE.md`), and have the counted subscribe link tested on a phone after that test. Waiting on content-engine: its first weekly package, and the reasons one version of a post beat the others. (2026-12-26)
- Monday's report now has two money lines: paid subscribers who renewed or cancelled, and readers who became a Mindmake lead. Both are unknown today. Renewals need two weekly reads on Krish's PC before a normal range can be proposed, and Control Center does not serve leads by where they came from. (2026-12-26)
- The paid audit asks seven questions about the publication's Meta ad pages, such as whether anything is running and whether the right business is open. All seven are unknown until somebody signed in answers them (`jobs/measurement.md`), and an answer over a fortnight old is unknown again. Monday's report says where they stand. (2026-12-26)
- Instagram now gets one verdict a week, by the sign-ups that came through its profile link, because an Instagram post carries no link of its own to count. It credits no single post. With no posts in a week it says so and gives no verdict. (2026-12-26)
- The goal's own sentence in `docs/NORTH_STAR.md` now says 29 March 2027, the same date as its number, on Krish's yes. The number and its weekly ladder have not changed. (2026-12-26)
- No session is told to create this engine's jobs on Krish's PC any more; the weekly Substack read belongs on the worker, beside the market watch. The old daily heartbeat still ran in the Codex app on 26 December (`docs/LANES.md`, "The automations"). Waiting on Krish: whether to stop it and the nine older jobs kept until 15 November. (2026-12-26)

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
