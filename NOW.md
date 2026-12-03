---
repo: krishanraja/growth-makeyourmindup
product: makeyourmindup growth engine
as_of: 2026-12-03
head: 22562a4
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

## Where it is right now (as of 2026-12-03)

<!-- north-star-state {"week_of":"2026-11-09","week_target":162,"current":0,"current_as_of":"2026-11-15","current_source":"Substack new-subscriber emails to Krish's inbox, New York week of 2026-11-09: 0 new, 0 organic; counted by Control Center","urgency":5,"urgency_reason":"under 40% of the week's target two weeks running (0% now)"} --> **North Star number: U5, stalled.** New publication subscribers a week from organic posts and shares, zero paid: 0, against 162 in the week of 9 November 2026, on the way to 2,500 by 28 December 2026. Everything else pauses unless it moves the number.

The last reading is the whole week of 2 November: 1 new subscriber of 86, all sources and organic alike, read from Substack on 12 November (`jobs/subscribers.md`). The week of 9 November (162 on the ladder in `docs/NORTH_STAR.md`) is not measured yet: the engine's own reading of an unmeasured week is U4 (`engine/intensity.py`), raised to U5 by Control Center's directive, so the runs go at U5 and the subscriber push is on. The line above changes only on a measured reading: `growth.py run subscribers ingest` or `growth.py run northstar` from a capture, or Control Center's North Star refresh from this engine's own live report.

Lifecycle: live. The detail is in `README.md`.

- docs/briefs/2026-12-03-cowork-substack-covers.md is the Cowork brief that puts content-engine's 18 approved no-mark covers on the live series posts in Substack, one post at a time on Krish's yes, saving without sending. (2026-12-03)
- A Monday, Wednesday or Friday piece is never emailed (Ruling, Krish, 2026-12-03, "yes to all, go"): R133 now fails a series post sent to any reader by email, the opt-in section no longer allows one, a Substack series article closes against not_emailed read back from its own stats, and the Substack crew card and docs/PUBLISHING-AUTHORITY.md carry the publish step: untick "Send via email and the Substack app". (2026-12-03)
- docs/V5-REBRAND.md names the one-line mark (the icon as the O) as the masthead and email banner mark in place of the retired horizontal lockup, and lists the light drawing of every mark. (2026-12-03)
- the weekly edition's Substack step (jobs/edition.md) reads content-engine's format 2 package (content-engine-edition/2): the week's question with its sources, the pieces as post cards, the week in numbers as text, the news clusters under question headings; the format's figures are left out and recorded as figures_left_out until Krish decides whether they join the photos and sign-off v5 allows. The job stays off until Krish turns it on, and nothing sends until the Substack branding is v5. (2026-12-02)
- Site sign-ups (cover_site, makeyourmindup.ai) count as organic and in subscribers_from_site; the Saturday email is Brain Food across Growth's docs and edition checks; the Instagram and TikTok route line, the approved bio and the ManyChat message name Brain Food; the weekly reading flags an edition more than two days old; the site vs Substack sign-up test and the question card lanes are planned. (2026-12-01)
- the North Star now names what it serves above it (the Serves line Krish approved on 2026-11-29), so the auditor's vision check can trace its number to the Ikigai or the priority ladder. (2026-11-29)
- The Sunday learn now counts every sent post by kind (mix post, piece post, off-day post, unjoined) and tallies every post's subscriber verdict by channel; the mix still moves only on lane verdicts. The board read stays absent until learn.yml carries GROWTH_WRITEBACK_TOKEN, so the kinds are not working yet. The README says what this engine gives Krish, and ENGINE-BOUNDARY.md names lists/mix-learn and the dated what-works review as the performance hand-back (F91 is partial: content-engine's cycle.json row s0-growth-reviews still reads the name-sorted latest file in docs/reviews). The AGENTS.md go-live wording (F20, F41) is held for Krish, because AGENTS.md is this repository's house rules; the proposed wording keeps the exact words for sends: "gather everything up to go-live: the finished assets and captions content-engine handed over (posted word for word), the exact words of any send, and the amount". (2026-11-29)
- Documentation brought in line with the code. The README now says this engine's place in Krish's second brain (an engine that carries approved posts everywhere and measures each by the sign-ups it brought; it serves organising the mundane) and names all thirteen GitHub Actions workflows, discoverability and the three housekeeping ones included. divergent-thinker is called divergence-engine where this repository describes it (AGENTS.md, docs/MIX.md, the growth.py help), keeping the `divergent-thinker spark` label Control Center counts. docs/OPERATING_MODEL.md says the ledger files are a run artifact, never committed. The trailing dash rules on section comments in 34 Python files are gone, the words kept; no behaviour changed. Every remaining unresolved path in the Markdown is a gitignored `.scratch/` file, a file in another fleet repository, history, or a file the docs say was deleted. (2026-11-29)

## What changed recently

- 2026-12-01 Growth matches the new makeyourmindup.ai and Brain Food (2026-12-01).
- 2026-11-29 Interlock fixes from the 29 November fleet review (F90, F91 partial, F93); F20 and F41 wait on Krish.
- 2026-11-29 README.md, AGENTS.md (two name lines outside the canon), docs/MIX.md, docs/OPERATING_MODEL.md, growth.py help text, section comments in engine/ and tests/.
- 2026-11-28 .github/workflows/check.yml (schedule and workflow_dispatch triggers; self-test skips the schedule), .github/workflows/auto-merge.yml (comment), knowledge/COPY-DOCTRINE.md.
- 2026-11-27 docs/V5-REBRAND.md marks table, fonts, make_covers path, DM words and ManyChat state; the reader in NOW.md; the stray-branch rule's lost names in AGENTS.md.
- 2026-11-19 Krish's 28-day Instagram read, checked live on the worker; he approved the bio and the caption line word for word.
- 2026-11-18 Ruling (Krish, 2026-11-18): "i have abandoned the prediction format, it feels lame"; the copy doctrine, channel playbook, daily pack, series table and hook families drop dated calls and the calls record, and content-engine, the site's brand-kit builder and ai-harness's content-corpus skill get the same change in their own pull requests. Krish asked (18 Nov) to pick up the growth push; comments under media accounts are now an observed dead end (social/lessons/media-account-comments.json) and Substack Live co-hosting facts are recorded (social/lessons/substack-live-cohost.json).
- 2026-11-18 render/templates/carousel-body.html, render/templates.json, render/KIT_RULES.md, engine/run/kits.py, tests/test_render_templates.py, tests/test_piece_kits.py.
- 2026-11-17 Ruling (Krish, 2026-11-17): no dated-and-scored calls. Offer 3 (the scored call) is replaced by the live disagreement. Fix C7, the playbook scoreboard row and item 7 of the content-engine brief are withdrawn, and the copy doctrine no longer leans on checkable calls. The cover's scoreboard is removed in krishanraja/makeyourmindup PR 48.
- 2026-11-16 Comment drafts now follow krish-voice humour.md and comment-evidence.md (Krish, 16 Nov: "They're too pristine, not sharp enough, and not rough and human enough."). Krish asked for an aggressive 7-day push (16 Nov): the analysis first, then a comment campaign approved in batches in Codex, and a boost test on the top performers, each boost on his Yes.

## What is next and what is waiting on Krish

- Next (2026-12-03): once the 18 files are in each post's 3 Posts folder, Krish pastes the brief into Cowork and gives its hand-back file to a growth session to check against the sha256 list.
- Waiting on Krish (11 November): run Tasks 2 and 4 of the Cowork subscriber-push brief, the subscribe surfaces and the ranked swap list for Acquisition (`docs/briefs/2026-11-11-cowork-substack-subscriber-push.md`). Its Task 1 reading is now the weekly subscriber job (`jobs/subscribers.md`, first run 12 November) and its Task 3 profile links are the browser audit's (`jobs/channel-audit.md`, approved 12 November).
- Waiting on Krish (10 November): his yes or no on one outreach draft at his gate, a recommendation ask to Nate's Newsletter. Its author, Nate B. Jones, wrote the post it cites, read in full; it passed `growth.py check` and the voice check. He sends it from his own Codex session, on the exact draft he approves. Three more are held, not at his gate, until their source is read in full: pitches to Claire Vo (How I AI) and Dan Turchin (AI and the Future of Work), and an ask to Gennaro Cuofano (The Business Engineer). Rows are in `lists/swaps.md` and `lists/pitches.md`; exact words stay in the ignored `.scratch/`.
- Waiting on Krish (10 November): two rulings, nothing built until he gives them. At U5, may the swaps and pitches jobs research more than three a run (`intensity.json` raises only posts and engagement taps)? Is one honest follow-up, seven or more days after no reply, allowed under "no follow chasing" (rule 5)? The third question, whether Substack shows subscribers per Note, was answered by the 12 November read: it found per-item subscriber metrics for posts and for Notes (two items inspected, not the whole week).
- Waiting on Krish (30 October): whether a past piece's repurposed carousel belongs in the Sunday mix or goes live per post. Today it is not in the mix, so the derived lane neither makes nor releases it.
- Waiting on Krish (29 October, not re-checked since): six set-up answers. The Canva Cowork prompt (retired with the Canva lane on 26 November); the Substack handle (@mindmake belongs to another profile named Mindmake); the Buffer plan purchase, his click; whether the blind send-test reader gets the North Star persona (`send_test.reader` in `social/share.json`) and whether share asks are refused beyond snackable posts (`share_cta_scope`); and his own handles and address that spell his name, which public copy can no longer carry.
- Waiting on Krish (11 November, optional): one instruction from Control Centre's Engine drawer, to prove protocol 1.20.0 live end to end. The runner acks it received, then a workspace job or an engine session acks started, done or blocked.
- Open elsewhere: the GA4 paid event name (`invariants/ga4.json`; `sign_up` is verified, 12 November), and the Wave 2 fields Control Center was asked to name on 29 October, not re-checked since (`docs/briefs/2026-10-29-wave2-content-engine-and-control-center.md`).
- North Star check (2026-12-03): holds.

## Read next

- `docs/NORTH_STAR.md`: the North Star, its number and its weekly ladder.
- `README.md`: what this repository is and how it runs.
- `docs/history/LOG.md`: what this page used to say, verbatim.

## Do not trust

Do not treat old draft IDs as immutable creative approvals: the Instagram and LinkedIn pilot revisions supersede their preserved before states. The rejected TikTok image revision and prior X draft remain held. Do not infer completed audit coverage, live automated posting or financial ROI from a prepared review pack. The maker's failed runs from 30 October to 11 November were the loud hold for weeks whose mix plan or slots record never reached Control Center, not a fault in its code; since 12 November a week with no approved mix raises one ask instead, and since 26 November it drafts nothing (`docs/MAKER.md`, "With no approved mix").
