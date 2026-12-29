# Get going

**Start with the Next line in `NOW.md`, then "The whole plan (2026-12-26)" below.** That is the current plan for this engine. The plan of
13 November (`docs/plans/A1.md`) and the older steps on this page stay as history and as detail; where they differ, the whole plan wins.

When Krish opens this repository and says "Get going", this is the work. AGENTS.md says how to use it; this file says what to do. Written 2026-10-19 by Control Center, from this engine's first live reports.

**Current (5 November 2026).** A session Krish opens with "Run Acquisition", "Run Engagement", "Run Publishing" or "Run Measurement" is that engine and follows its job file, not this one (AGENTS.md, "Four engines"). "Get going" still means the build below. Weekly Make Your Mind Up outreach candidates are sent to Control Center for tracking and management (Ruling, Krish, 2026-12-29; AGENTS.md, "Outreach for Make Your Mind Up"). Outreach messages stay drafts that Krish sends himself. The dated sections below ("Where things stand (2026-10-19)", "This engine") are the brief as first written.

## What "Get going" does

1. Read AGENTS.md to the end (it records Krish's rulings), then docs/NORTH_STAR.md. Say in one line which part of the North Star this run moves.
2. Do the first unticked step of **The build** below, completely: to its checks and one pull request. Tick it in that same pull request, with a one-line note of what it changed in the live report. If a step is blocked on something only Krish can do (a secret, a ruling), say exactly what in the pull request and on his list in Control Center, tick nothing, and go on to the next step.
3. Stop after one step, unless it took under an hour and the next step needs nothing from him.
4. When every step is ticked, "Get going" means: read the engine's latest live report and today's directive, find what most limits tomorrow's report (an unknown objective, a held proposal, a weak go-live, a check-in he declined), fix that, and add it here as a ticked step.

Never ask Krish to paste a prompt or repeat a brief: everything needed is in this repository.

What runs alone and what waits for Krish is in `docs/LANES.md`; his one-time steps are in `docs/SETUP-ONCE.md`. No Claude session holds the Control Center engine key: the GitHub runner holds it as a repository secret and Krish's PC as a file for Codex workspace runs (`docs/KEY.md`), and a Claude session reads Control Center through the Control Center connector. Never set or read `CONTROL_CENTER_ENGINE_TOKEN` in a Claude session.

## The brief

Read AGENTS.md first and follow it (it records Krish's rulings of 2026-10-19), then docs/NORTH_STAR.md, docs/CONTROL-CENTER-BRIEF.md and docs/control-center/ENGINE-PROTOCOL.md (this engine's copy of the protocol; its title names the version). Before you start, say which part of the North Star this work moves.

Where things stand (2026-10-19): this engine runs the Control Center loop live. Every day at 05:10 UTC Control Center writes this engine a directive and wakes `.github/workflows/control-center.yml` (`python growth.py cc runner --deliver`) with a `cc-growth-directive` repository_dispatch. The first live run on 2026-10-19 succeeded: it journaled its attempt, read the directive, sent a report, read it back by digest and read Krish's decisions. Control Center now speaks protocol 1.1.0: send `schema_version: "1.1.0"`, and read `stage`, `amended`, `exact_payload`, `amount_usd` and `amended_sha256` from decisions.

The job now is to make the daily report worth Krish's morning. Every run should leave Control Center with:

1. Every objective measured honestly: a real value with its window and timezone, or `value: null` with a specific reason. Never a zero you did not measure.
2. One best recommendation plus a few alternatives as `proposals[]` (at most 10). Each one names its `objective_key`, says why in plain words, links its evidence (https only), says its `kind` (advice, prepared or autonomous), names the event that proves it done in `close_condition`, and has an `expires_at`. Control Center picks tomorrow's next action by rule: first what Krish approved and you have not done, then a repair if the engine is failing, then the unwalled proposal on the objective with the widest gap. So make the move you most want done unwalled where you can, and aim it at the widest gap.
3. Anything behind a wall (`wall`: send, post, spend or strategy) complete enough that his yes is the whole decision: the exact words in `exact_payload`, the channel, `amount_usd` for spend, and the evidence. It lands on his one list in Control Center, where Clear approves exactly that payload, "Change it first" lets him approve his own version, and Purge declines it. Keep a proposal's `proposal_id` stable across runs: if the words change, the new `payload_sha256` sends it back to him, and his earlier yes and any version of his no longer apply.
4. `events[]` for what closed, with evidence, naming the proposal_id and the event in its close_condition.
5. `holds[]` for anything set aside, each with a reason code and one plain sentence.

Acting on his decisions: this engine is autonomous (AGENTS.md, "Autonomy"), and autonomy is given where it is deserved. Build the whole loop:
- **Plan** (`stage: "plan"`, behind `strategy`, the plan in `exact_payload`): what the engine is going to do, aimed at the objective with the widest gap. Wait for his yes.
- **Go-live** (`stage: "go_live"`, `parent_proposal_id` = the plan, behind `send`, `post` or `spend`): once the plan is approved, build everything up to go-live and propose it for his review, with the exact words, the assets and the amount, and the quality review in its evidence. Nothing goes out yet.
- **The go-live step**: when a decision approves a go-live whose `payload_sha256` matches, publish, send or spend exactly that, once, through the channel it names, then report the closing event with evidence. When `amended` is true, recompute `amended_sha256` (SHA-256 of canonical JSON of exactly `{"amount_usd": ..., "exact_payload": ...}`) and use his version, never yours. Purge means stop. Never go live from an approved plan, an interactive session or a prompt. If a channel needs a credential the runner lacks, report a hold naming the exact secret Krish must add; never ask for a value.
- **Check-ins** (`stage: "check_in"`, behind `strategy`, naming the plan, with how it is going and what comes next in `exact_payload`) at the cadence AGENTS.md sets. His yes keeps the plan going, his amendment redirects it, his no stops it for good.
- **The quality bar** in AGENTS.md holds before any go-live is proposed. Hold work below it, with its reason. Record each of his amendments and declines where the next draft reads it.

Rules that do not move:
- This repository is public. Synthetic fixtures only. No live people, drafts, business figures, tokens or production receipts in code, tests, logs, artifacts or pull requests. Public Actions logs carry counts and codes only.
- Never print or commit `CONTROL_CENTER_ENGINE_TOKEN`. This task has no token and needs none: prove every change against the repository's local protocol stand-in (the local server in `tests/test_control_center.py`). The only live writes are the scheduled Actions run and the workspace runs Krish starts.
- Never retry a write blindly. After a timeout or a 409, read back first.
- Plain English, no em dashes.

Finish with the checks below passing and one pull request whose description says, in plain words, what tomorrow's live report will say that today's did not.

### This engine

Today's live report (2026-10-19) was `held`:
- Three `wall: strategy` proposals now wait on Krish's list: start the topic-landing, welcome-first-step and native-continuation experiments.
- Hold: drafts and dashboard numbers are made only in the publication workspace.
- On the runner both objectives are missing: `new_subscribers` (weekly, New York Monday start) and `paid_boosts_usd` (target 0).

## The build

Priority ruling, Krish, 2026-10-21: channel-specific live browser audit and
repair comes first. This supersedes the old first-unticked ordering for this
task. The original technical backlog below remains open, not silently done.

- [x] **Weekly audit implementation.** Accepted scope, standing metadata
  authority, browser job, per-account coverage guards and pending-write
  reconciliation, with synthetic regression checks. See docs/CHANNEL-AUDIT.md.
  This implementation does not prove live repairs or subscriber growth.
- [ ] **Complete the live baseline.** Profiles, pins and 30 days of posts on
  every configured account, including saved-page readback of repairs.
  Signed-out/public-only sessions and connection failures are partial
  coverage. Never tick from a schedule, public profile or passing test suite.

- [ ] **Step 0.25 (added 2026-10-30).** Run the seven channel tasks (docs/CHANNEL-TASKS.md, ai-harness `contract/channel-tasks.md`). Built: the mapping in `crew/registry.json`, refused when wrong by `load_registry` (`tests/test_crew.py`). Left: the next daily pack shows 5 hooks and 5 captions in each post's creative review, the next radar carries a dated trend-scan and idea-bank, and the next weekly report carries a channel plan worked back from the ladder. Tick it only when a real pack and report read back with them.
- [ ] **Step 0.4 (added 2026-11-13).** Set up ManyChat for the keyword-DM test, as the plan's "Setup" says (`docs/plans/2026-11-13-keyword-dm-test.md`). Krish allowed one DM reply to someone who commented the keyword on that post (Ruling, Krish, 2026-11-13) and chose ManyChat, on a trial; its key is `MANYCHAT_API_KEY` in Control Center's and content-engine's Vercel production settings. Left: the brief for Control Center's `manychat` gateway service and this engine's grant; a gateway readback that the connected Instagram account is @makeyourmind.up; the trial's end date and the paid plan's exact monthly amount, put on his list as `wall: spend` before the trial ends; the exact build sheet for the comment automation (keyword BRIEF, keyword-arm Reels only, one DM in his approved words, each Reel with its own piece's links); and the arms ledger. Tick it only when the first keyword Reel's DM is read back word for word, with its own links. *Read 19 Nov 2026 (Codex, worker Chromium, read only):* ManyChat workspace `makeyourmindup.ai` has Instagram @makeyourmind.up connected (use only this workspace, never `Makeyourmind/up`: Krish, 19 Nov); the Pro trial ends 27 Nov 2026, then $348 a year plus overages (his yes on that spend before then); a Post or Reel comment trigger is offered, keyword filtering and single-Reel targeting not yet verified; no API key, and Control Center has no manychat service (`docs/briefs/2026-11-19-control-center-manychat-gateway.md`). Build sheet: `docs/briefs/2026-11-19-manychat-build-sheet.md`.
- [x] **Step 0.** Correct the status line at the top of docs/CONTROL-CENTER-BRIEF.md: the first live run on 2026-10-19 succeeded, so it is no longer only tested against a local stand-in. *Done:* the brief's status line says adopted and live since the first live run on 2026-10-19, and since 12 November names protocol 1.20.0.
- [ ] **Step 0.5 (added 2026-10-22).** Pick up docs/briefs/2026-10-22-heygen-short.md: put the founder-visibility question on Krish's list as `wall: strategy` first. Only on his yes, propose one HeyGen short trailing a published piece as a plan. Render nothing before then.
- [ ] **Step 1.** The autonomy loop above (plan, go-live, the go-live step, check-ins) on protocol 1.1.0, proved against the stand-in: an approved plan never goes live, an approved go-live goes live once with exactly its payload, an amended one goes live in his words, a declined check-in stops its plan. Then the creative review every go-live passes: the doctrine it was checked against, at least two alternatives made, and why this one wins, in its evidence. Krish has a low tolerance for poor creative output, so a weak go-live is held, not proposed. *Built:* the loop (docs/ENGINE.md, "Autonomy loop"), proved against the stand-in in `tests/test_autonomy.py` (an approved plan never goes live, an approved go-live goes live once with exactly its payload, an amended one goes live in his words, a declined check-in stops its plan). A run slot is not ready without a passing review bound to its own payload, and release holds a post made from an approved concept without one (`engine/run/spec.py`, `review_reason`), so weak work is held. That review now has a place for the doctrine, at least two alternatives and why this one wins (Y2, below). *Left:* content-engine sends them.
- [ ] **Step 2.** Make the workspace runs report. `doctor` should say exactly where the token goes (`%USERPROFILE%\.config\growth-makeyourmindup\engine-token` on Krish's PC for Codex workspace runs, or the runner's repository secret, [KEY.md](KEY.md); never a cloud session), and the ten jobs in `automations.json` should stop loudly, not silently, when it is missing. The workspace report carries the numbers; the runner report carries the engine check; keep their run_ids apart.
- [ ] **Step 3.** Act on his experiment decisions. When he approves one, the next runs prepare it (drafts as `wall: post` with the exact words) and report its readings against `new_subscribers`. When he declines one, drop it and do not propose it again unless the evidence changes.
- [x] **Step 4.** `paid_boosts_usd`: find out with evidence whether boost spend can be read (Substack or LinkedIn records). If it can, measure it. If it cannot, keep it missing with that exact reason. *Built 2026-12-26 as Y9a, below.*
- [ ] **Step 5.** Make the daily recommendation the single post or experiment step most likely to add the right subscribers, prepared and tied to `new_subscribers`.
- [x] **Step 6 (added 2026-10-29).** Protocol 1.16.0, prepaid credits (docs/CONTROL-CENTER-BRIEF.md, "Prepaid credits"): read the directive's `credits` block, spend this engine's share of each pool (ElevenLabs, Apify) on work that moves its objectives, never past `remaining_for_you`, and report each spend in `credits_spent[]` with the report at `schema_version: "1.16.0"`. Nothing made is published without its own approval. *Built 2026-10-29:* `engine/credits.py` reads `credits` (absent means unknown, and nothing is spent), names each pool's share in the runner report, and guards any spend in this process. `build_report(credits_spent=...)` raises a report to 1.16.0 only when it carries a spend, and confirms `features.credits` before sending (`tests/test_credits.py`). The runner holds no generator keys, so the spending itself is `docs/CREDITS.md`, run once a day by the one Claude scheduled session this repository allows (Krish, 2026-10-29: "make an exception for makeyourmindup"; `lanes.json` `claude_sessions`, guarded by `check_lanes`). Apify is a ceiling, not a target (Ruling, Krish, 2026-10-29), chosen by `get_apify_learnings`.
- [x] **Step 7 (added 2026-11-11).** Protocol 1.20.0, Krish's instruction and the engine's state (docs/ENGINE.md, "Krish's instruction and the engine's state"; Ruling, Krish, 2026-11-11: "make sure I can instruct each one with my next best action and have it get going"). *Built 2026-11-11:* `engine/engine_state.py` reads `krish_instruction`; the runner acks `received` by id; a workspace job prints it first, acts on it inside the walls and acks `started`, `done` or `blocked` with `cc finish --ack`; a second wake the same day reports under `--wake`; and every report that pulls the directive carries `priorities`, `obsessions` (Krish's quotes, checked against their source) and `next_steps`, only once the directive serves `features.engine_state` (`tests/test_engine_state.py`). Left: the first live proof, his instruction from Control Center's Engine drawer acked `received` by the next runner report.

## The whole plan (2026-12-26)

Krish asked on 26 December 2026 for "the full plan for everything, all of it" and chose "All at once" for the order. These are this
engine's rows, one pull request each. A row is ticked in the pull request that builds it. Nothing here releases a hold, changes the
North Star or sends anything.

- [x] **Y1a. Every week speaks.** The maker's request for a yes, and its line saying no plan exists, now cover every week. They stopped after the week of 21 December, so the week of 28 December could wait on Krish while every run passed (F141). *In the live report:* a week with no plan leaves one held report naming the command that builds it, and a second such week fails its first run.

- [x] **Y9a. What boosts cost, in the daily report** (Step 4). The readings are already recorded. A week nobody read stays missing, never zero. *In the live report:* `paid_boosts_usd` now says which week nobody read, and what the seven recorded boosts cost. It becomes a number once all five ads platforms are read after a week ends (`jobs/measurement.md`).

- [x] **Y1b. The week's plan built by a job.** It runs on GitHub with no model, from content-engine's weekly package. With no finished assets it says so once and fails. *Built 2026-12-26* against a synthetic package (`docs/MIX.md`, "Built by a job"). A full week is too big for one GitHub message, so the job reads it from content-engine's board on Sunday and again on Monday. *Left:* Krish turns the package on in content-engine, and the first real one comes. *In the live report:* on Sunday, a next week with no plan is one hold naming content-engine.

- [x] **Y7. The first experiment** (Step 3), `site-vs-substack-signup`: its dates and channel, and each side reported against new subscribers. It starts when Krish sets the profile link. *Built 2026-12-26* (`docs/ENGINE.md`, "Relationships and experiments"). *Left, with Krish:* set the Instagram profile link on a Monday, once posts are running. *In the live report:* a line saying it has its yes and has not started, then each side's new subscribers by week.

- [ ] **Y2. The last piece of the loop** (Step 1): what each go-live was checked against, two alternatives and why this one wins, in its review record. Then one approved idea followed to its sent post. *Built 2026-12-26:* the first half. content-engine sends its reason as `mock_choices` (`docs/MIX.md`), and every review record carries it or says nobody recorded one. *Left:* content-engine sends the reasons and names each cut's cover frame; then one real idea is followed from the board to its sent post, with each place a person stepped in written down.

- [x] **Y4. Other people's audiences, every week.** Swaps and partner pieces, each partner with one tagged link, each send and reply recorded. Krish approves and sends every pitch. *Built 2026-12-26* (`jobs/lattice.md`): the week's counts, one link for each partner, and one command to record a send or an answer. This engine drafts, by Krish's ruling of 5 November 2026; no second drafter was built. *Left, with Krish:* answer the draft that is waiting. *In the live report:* on Mondays, how many asks were sent, answered and are live.

- [x] **Y11. Answer pieces on a schedule.** content-engine writes the page, by Krish's ruling of 26 November 2026. *Built 2026-12-26:* every Saturday the daily runner points to the week's question (`jobs/answer.md`). The 20 questions did not need waiting for: Krish approved them on 15 December 2026. *Left:* content-engine writes the first page and Krish publishes it. *In the live report:* on Saturdays, how many answer pages are live and which question is next, by its number.

- [ ] **Y5. The counted subscribe link.** The test plan first. *Built 2026-12-26:* the plan (`docs/SUBSCRIBE-ROUTE-TEST.md`) and a check that refuses to switch the link on before a full pass is written down. *Left:* the walk itself. Switching it on waits for Krish, after a signed-out person on a phone has followed it, subscribed, had the welcome email and unsubscribed.

- [x] **Y3. A weekly forecast, and who leaves.** A reading older than fourteen days fails one run a week. Measuring: built last. *Built 2026-12-26:* `python growth.py run forecast`. It needs three whole weeks read out of the last eight, and has two, so it says unknown. Who leaves is read on the machine that takes it only. *In the live report:* on Mondays, both lines; any day, the age in the first line once it passes a week.

- [x] **Y9b. Seven checks on Meta advertising** in the paid audit, each unknown until read. Measuring: built last. *Built 2026-12-26:* `MYMU-M01` to `MYMU-M07`. *Left:* somebody signed in to Meta answers them (`jobs/measurement.md`). *In the live report:* on Mondays, how many were read in the last fortnight and which are wrong. The plan put this in `measure.yml`; it is in the Monday report because nobody reads that log.

- [x] **Y8. Posts that can be judged** (Step 0.4): the counted link, and on Instagram a keyword reply or one weekly verdict on the profile. Measuring: built last. *Built 2026-12-26:* one weekly verdict for Instagram as a whole, by sign-ups through its profile link. Its posts carry no link of their own, so each one alone stays "insufficient". *Left:* the counted link is Y5, and the keyword reply is Step 0.4: both wait for Krish. *In the live report:* each measure run, last week's verdict for Instagram, or why there is none.

- [x] **Y12. Money.** Renewals each week, and readers who become a Mindmake lead. No target band before two readings. Measuring: built last. *Built 2026-12-26:* `python growth.py run forecast` says how many weeks of renewals have been read, and `engine/route.py` `mindmake_url` makes a link to Mindmake that names the post. *Left:* two weekly reads of Substack; content-engine uses the link; Control Center serves leads by where they came from. *In the live report:* on Mondays, both lines, unknown until then.

- [ ] **Y10. The market watch** (Step 0.25) as a Codex job on the worker, Fridays 09:00 New York. *Krish said yes on 2026-12-26.* `jobs/market-watch.md` and its row in `automations.json` are ready. *Left:* Krish pastes the words in that file into a Claude session on the laptop, which checks the worker, creates the task and reads it back, then two runs decide whether it stays.

## The architecture upgrade (2026-10-27)

Krish adopted the bulletproof-engine reference for this repository. The plan,
its phases and acceptance tests are in
`docs/plans/2026-10-27-engine-architecture.md`. Until its Phase 6 cutover the
build below and the current route keep running unchanged.

## Checks

`python growth.py --self-test`, `doctor --offline`, the fixture `dry-run` and a `cc runner` dry run, on Python 3.9 and 3.12.
