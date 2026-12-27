# Weekly mix handoff

Growth Publishing checks the week starting on the next New York Monday by
Sunday. [`mix-plan.yml`](../docs/MIX.md#built-by-a-job) builds the plan by
itself from the weekly package on content-engine's board. Until the first one
arrives, the steps below build it by hand. An authorised publication session
owns the mix. Content Engine owns the research, production and final copy.
Check [the v5 rules](../docs/V5-REBRAND.md), [planner inputs](../docs/MIX.md),
[`mix.json`](../mix.json) and any `lists/mix-learn/for-<Monday>.json` first.

## Check the handoff before asking for a decision

1. **Match the week.** Read the target Monday on the Control Center Content
   board. Compare its decisions with the latest merged Content Engine
   `docs/plans/<Monday>-week/` gate, report and ideas. A later revision can
   replace earlier refusals. Check the actual board day after any move.
   Never infer a selection from an open idea, a research entry or a passed review.
2. **Check the inputs.** Verify the claim, original primary source and
   [source date](../docs/MIX.md#which-source-dates-qualify). For a clip,
   check the actual footage and usage rights. Retain the current limits on
   humour checks. Return any missing or failed evidence to Content Engine.
3. **Check the package.** Match the exact files, hashes, covers, captions,
   channel titles, review and any required manifest to the approved version.
   Verify [Brain Food status](../docs/REFERRAL-EVIDENCE.md#is-a-saturday-promise-supportable)
   before using a timing promise. An old mock or a placeholder cannot fill a gap.
4. **Check distribution separately.** Verify the version, plan parts, slots
   and [board decision](../docs/CONCEPT-MANIFEST.md#on-github-actions).
   Apply [channel restrictions](../docs/PUBLISHING-AUTHORITY.md#current-channel-rules)
   to the actual action. Report gaps without reallocating slots.

| Evidence for the target week | Growth Publishing’s next step |
|---|---|
| `mix_plan_not_reported` or `no_mix_plan_two_weeks_running` | Check the package and the plan handoff. There is no Growth plan for Krish to approve. |
| `slots_record_missing`, `mock_file_missing`, `mock_hash_mismatch` or `caption_missing` | Reconcile the exact records with Content Engine. Keep the affected work held. |
| `mix_not_proposed` | Check whether any days have enough eligible options to show. Verify a real proposal exists before seeking a decision. |
| `mix_not_approved` | Check the proposed IDs against approved options and their current days. Verify the weekly decision only if there are no individual approvals. |
| `mix_hash_mismatch` or unreadable board | Hold the plan. Reconcile the version, days and formats against the board. Preserve all stops and declines. |

[The maker's reminders](../docs/MAKER.md#with-no-approved-mix) cover every week, once a
week. Verify the target week directly even when the maker exits successfully.

## Steps

1. `git pull --ff-only`, then `python growth.py backlog`: the published pieces not yet cut, oldest first.
2. Collect the week's sourced filler inputs from Content Engine in
   `.scratch/mix/ideas-<Monday>.json` using the [mix format](../docs/MIX.md).
   Include memes, positive news with a primary source from the last seven
   days and level-up advice. Read the latest [market watch](market-watch.md)
   note on the worker, if there is one, for ideas. Never invent a source, a claim or a date.
3. Take the mocks, captions and YouTube titles from content-engine: it makes every asset and every word
   (Ruling, Krish, 2026-11-26). Write `.scratch/mix/mocks-<Monday>.json` with each concept's claim and the sha256 of
   its files. A concept with no finished mock stays not ready; never make one here.
4. `python growth.py mix plan --week-of <Monday> --ideas FILE --mocks FILE --out .scratch/mix/plan-<Monday>.json`
5. Build the payload: the plan's own `week_of`, `targets`, `weights`, `moved`, `slots`, `concepts` and `shortfalls`,
   with `mock_files`, applicable `mock_covers` and `mock_captions` beside them
   ([payload contract](../engine/run/handoff.py), `growth-mix-plan`).
   Check with `python growth.py run handoff --event growth-mix-plan --payload FILE`.
   This dry run can read mock links and writes a private local result.
   It sends no report. Require a null `error`, inspect all holds and
   shortfalls and verify the week, concepts, plan parts and slot records.
   A successful exit alone cannot establish a complete package.
6. Only in an authorised operating session, wake the handoff with a
   `repository_dispatch` of type `growth-mix-plan` carrying that payload.
   Read back the [version in force](../docs/CONCEPT-MANIFEST.md#on-github-actions),
   parts, slots and mock records by digest. Never commit the private payload.
7. Verify the correct board item before reporting it for approval through
   the existing Control Center queue. Keep one decision in one place.
   A signed weekly mix still cannot release a different channel or payload.

## Done means

Read back the current version, parts, slots and mocks by digest. Confirm the
matching proposal on the board. In the next existing maker receipt, check
that `days` actually includes the target week. A matching plan awaiting a
decision is still pending. A draft needs its own readback. Count delivery
only from a matching sent receipt and use the [referral guide](../docs/REFERRAL-EVIDENCE.md)
for attribution. Never rerun a live job to produce proof.

## Never

- Approve, or press anything, in his name.
- Post, schedule, publish, send or spend.
- Write a caption, make an asset, or call a concept ready without its finished files.
- Send a plan for a week that is over, or put words, links or file ids in a commit or a log.
