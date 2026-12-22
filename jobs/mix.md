# Job: mix (next week's mix plan, built and sent)

The maker drafts nothing until the week has a mix plan on Krish's publish board, and no scheduled job builds one: from
29 October to 21 December 2026 no plan was sent, so the engine posted nothing while its runs stayed green. This is the
written step. Claude owns the week's plan and mix (`AGENTS.md`, "Claude and Codex: who does what"), and there are no
Claude schedules here (Ruling, Krish, 2026-10-29), so a publication session runs it on request, by Sunday, for the
week that starts the next day. The maker names it on every week that has none (`docs/MAKER.md`, "With no plan at all").

Read first: `docs/V5-REBRAND.md`, `docs/MIX.md`, `mix.json`, and `lists/mix-learn/for-<Monday>.json`, which the
planner reads by itself.

## Check the handoff before asking for a decision

| Most recent readback | Who acts next |
|---|---|
| `mix_plan_not_reported` or `no_mix_plan_two_weeks_running` | Growth Publishing checks the upcoming Monday and requests the missing package from Content Engine through the authorised session. There is no plan for Krish to approve. |
| `slots_record_missing`, `mock_file_missing`, `mock_hash_mismatch` or `caption_missing` | Reconcile the exact version, slots and files against Content Engine’s manifest. Do not invent, substitute or reword anything. |
| `mix_not_approved` | Verify that the correct current plan and exact decision are visible on the publish board. Only then can Krish decide. A decline, amendment or stale digest still holds. |

Read the current week’s plan, previous decision and [channel restrictions](../engine/buffer_channels.py)
before proposing new work. Keep the planning and publication steps separate.
If a required source or humour check is unavailable or outside the authorised
budget, leave that input unverified. Check [Brain Food status](../docs/REFERRAL-EVIDENCE.md#is-a-saturday-promise-supportable)
before using a timing promise. A research record, placeholder or old mock
does not satisfy the package check.

## Steps

1. `git pull --ff-only`, then `python growth.py backlog`: the published pieces not yet cut, oldest first.
2. Collect the week's sourced filler inputs from Content Engine in
   `.scratch/mix/ideas-<Monday>.json` using the [mix format](../docs/MIX.md).
   Include memes, positive news with a primary source from the last seven
   days and level-up advice. Never invent a source, a claim or a date.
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

The handoff run is green, the week's plan is on the board, and the next maker run says `mix_not_approved` (waiting on
his press) or drafts, never `mix_plan_not_reported`. Until his press nothing is drafted; until release, nothing posts.

## Never

- Approve, or press anything, in his name.
- Post, schedule, publish, send or spend.
- Write a caption, make an asset, or call a concept ready without its finished files.
- Send a plan for a week that is over, or put words, links or file ids in a commit or a log.
