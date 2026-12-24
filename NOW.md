---
repo: krishanraja/growth-makeyourmindup
product: makeyourmindup growth engine
as_of: 2026-12-24
head: 7553bea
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

## Where it is right now (as of 2026-12-24)

<!-- north-star-state {"week_of":"2026-12-14","week_target":1312,"current":0,"current_as_of":"2026-12-20","current_source":"Substack new-subscriber emails to Krish's inbox, New York week of 2026-12-14: 0 new, 0 organic; counted by Control Center","urgency":5,"urgency_reason":"under 40% of the week's target two weeks running (0% now)"} --> **North Star number: U5, stalled.** New publication subscribers a week from organic posts and shares, zero paid: 0, against 1,312 in the week of 14 December 2026, on the way to 2,500 by 28 December 2026. Everything else pauses unless it moves the number.

Lifecycle: live. The detail is in `README.md`.

- There is a quality manual (`docs/QUALITY_MANUAL.md`): what good means for each live part, a real good and bad example, the check that holds it, the last result and what to change next. Every pull request checks it against the files and workflows it names. An experiment can now start: a test had required all ten to stay planned, so the first one would have failed the self-test. Starting one is still Krish's. (2026-12-24)
- A maker run can fail with draft_not_saved after saving other slots. Check Buffer and the Control Center handoff before any retry. In an offline test, the maker kept three unscheduled drafts and created no duplicates on replay. (2026-12-23)
- Content Engine’s 28 December ideas passed review. No piece was selected in the six daily views checked on 23 December. The maker saw no plan for 23 and 24 December. Measurement had insufficient evidence for all 52 posts. (2026-12-23)
- The humour reads no longer lose a sound reading to how the reply cites a supplied fact. The pinned engine threw a whole reading away when the reply named the fact as `provided_facts[0]`, or put a target or an extra label where only one value fits: three of eight real replies saved from another caller. The pin is now f23129a, which keeps all eight and still refuses a fact that was not supplied or a quote that is not in the text. Not yet proven on a live read here. (2026-12-22)
- Measurement and Sunday learning now withhold credit for disputed keys, conflicting GA4 totals and missing days. Confirmed subscriptions per eligible reader and consented return remain unknown. (2026-12-22)
- The stray guard and auto-merge merge a pull request only when every check on its head commit is finished and green, whatever its name, and the check workflow has run there. (2026-12-22)
- The protocol copy is Control Center's 1.61.0 bundle, byte for byte. The weekly number has a reading again: the week of 14 December brought 0 new subscribers, counted by Control Center from Substack's emails. The maker drafts nothing until a weekly mix is approved, and no Brain Food has ever been sent; its next slot is Saturday 26 December, held until `run edition readiness` answers 4 of 4 and Krish approves its card. Whether any PC automation kept until 15 November still runs is unverified. (2026-12-22)
- GitHub sometimes leaves a finished check saying it is still in progress. The stray guard now treats a check run that has a result and an end time as finished, and judges it by that result; a failed one still holds the merge, and one with no result yet is still running. The stray guard and auto-merge both leave a pull request labelled keep for Krish however the label is capitalised. (2026-12-22)

## What changed recently

- 2026-12-24 The current documents were read against the code. Engagement taps at U5 (25), Substack Notes a day (four), the workflow clocks, the key list, the seven Buffer channels and the dropped series names are corrected, the README lists every current document, and a test now fails when they drift or a link breaks. `invariants/failures.json` has its first new entries since 15 November, F134 to F140.
- 2026-12-23 The validation guide covers the shared font check and how to verify a closeout when another change lands. No live drafts were made in these checks.
- 2026-12-23 The weekly handoff separates editorial review, plan approval and channel limits. Offline tests cover the year change and competing board decisions. No permissions changed.
- 2026-12-22 The GA4 reader counts a replay once. The referral guide and offline tests cover delivery, consent, signup and recovery. No publishing authority or mix weight changed.
- 2026-12-22 Both counted only the runs named check. That is the only workflow on pull requests here today, so nothing slipped through, but a second one could have been red and ignored. The same gap was live in makeyourmindup's guard. A test now fails until a new workflow on pull requests is added to the guard's list.
- 2026-12-22 The protocol copy was one version behind: Control Center moved to 1.61.0 at 01:32 UTC on 22 December, so the 21 December line that calls it current was true of 1.60.0 only. Each run says when the copy falls behind again (`protocol_copy`); a session then copies the bundle over byte for byte.
- 2026-12-22 The stuck check was seen in content-engine (#1065), and this guard reads checks the same way. Both keep rules matched only the lower-case label.
- 2026-12-22 #191 reworded `specs/subscribe-route.json` and did not say that content-engine's pinned copy was left behind; content-engine's #1184 brought it up to date.
- 2026-12-21 Fleet sweep: the last whole week's reading counts for a week; no mix plan is a notice naming `jobs/mix.md`, loud once a week from the second week; experiments and recovery plays expire and are taken back; copy lint, protocol bundle and humour-engine are current; content-engine's week press can be read, both switches off. Nothing was sent, posted or spent.
- 2026-12-21 README, AGENTS.md, the lanes page and the handover still described November as current, and named two repositories by their old names.

## What is next and what is waiting on Krish

- Next (2026-12-24): Growth Publishing checks the 28 December package, news sources, clip rights and current board decisions by Sunday 27 December using jobs/mix.md. The standing reminder ends with W52.
- Waiting on Krish (11 November): run Tasks 2 and 4 of the Cowork subscriber-push brief, the subscribe surfaces and the ranked swap list for Acquisition (`docs/briefs/2026-11-11-cowork-substack-subscriber-push.md`). Its Task 1 reading is now the weekly subscriber job (`jobs/subscribers.md`, first run 12 November) and its Task 3 profile links are the browser audit's (`jobs/channel-audit.md`, approved 12 November).
- Waiting on Krish (10 November): his yes or no on one outreach draft at his gate, a recommendation ask to Nate's Newsletter. Its author, Nate B. Jones, wrote the post it cites, read in full; it passed `growth.py check` and the voice check. He sends it from his own Codex session, on the exact draft he approves. Three more are held, not at his gate, until their source is read in full: pitches to Claire Vo (How I AI) and Dan Turchin (AI and the Future of Work), and an ask to Gennaro Cuofano (The Business Engineer). Rows are in `lists/swaps.md` and `lists/pitches.md`; exact words stay in the ignored `.scratch/`.
- Waiting on Krish (10 November): two rulings, nothing built until he gives them. At U5, may the swaps and pitches jobs research more than three a run (`intensity.json` raises only posts and engagement taps)? Is one honest follow-up, seven or more days after no reply, allowed under "no follow chasing" (rule 5)? The third question, whether Substack shows subscribers per Note, was answered by the 12 November read: it found per-item subscriber metrics for posts and for Notes (two items inspected, not the whole week).
- Waiting on Krish (30 October): whether a past piece's repurposed carousel belongs in the Sunday mix or goes live per post. Today it is not in the mix, so the derived lane neither makes nor releases it.
- Waiting on Krish (29 October, not re-checked since): six set-up answers. The Canva Cowork prompt (retired with the Canva lane on 26 November); the Substack handle (@mindmake belongs to another profile named Mindmake); the Buffer plan purchase, his click; whether the blind send-test reader gets the North Star persona (`send_test.reader` in `social/share.json`) and whether share asks are refused beyond snackable posts (`share_cta_scope`); and his own handles and address that spell his name, which public copy can no longer carry.
- Waiting on Krish (11 November, optional): one instruction from Control Centre's Engine drawer, to prove protocol 1.20.0 live end to end. The runner acks it received, then a workspace job or an engine session acks started, done or blocked.
- Open elsewhere: the GA4 paid event name (`invariants/ga4.json`; `sign_up` is verified, 12 November), and the Wave 2 fields Control Center was asked to name on 29 October, not re-checked since (`docs/briefs/2026-10-29-wave2-content-engine-and-control-center.md`).
- North Star check (2026-12-24): recalibration proposed. Keep the current ladder pending a fresh Substack source reading and Krish’s decision.

## Read next

- `docs/NORTH_STAR.md`: the North Star, its number and its weekly ladder.
- `README.md`: what this repository is and how it runs.
- `docs/history/LOG.md`: what this page used to say, verbatim.

## Do not trust

Do not treat old draft IDs as immutable creative approvals: the Instagram and LinkedIn pilot revisions supersede their preserved before states. The rejected TikTok image revision and prior X draft remain held. Do not infer completed audit coverage, live automated posting or financial ROI from a prepared review pack. The maker's failed runs from 30 October to 11 November were the loud hold for weeks whose mix plan or slots record never reached Control Center, not a fault in its code; since 12 November a week with no approved mix raises one ask instead, and since 26 November it drafts nothing (`docs/MAKER.md`, "With no approved mix").
