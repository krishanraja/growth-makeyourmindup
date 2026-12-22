# Job: mix (next week's mix plan, built and sent)

The maker drafts nothing until the week has a mix plan on Krish's publish board, and no scheduled job builds one: from
29 October to 21 December 2026 no plan was sent, so the engine posted nothing while its runs stayed green. This is the
written step. Claude owns the week's plan and mix (`AGENTS.md`, "Claude and Codex: who does what"), and there are no
Claude schedules here (Ruling, Krish, 2026-10-29), so a publication session runs it on request, by Sunday, for the
week that starts the next day. The maker names it on every week that has none (`docs/MAKER.md`, "With no plan at all").

Read first: `docs/V5-REBRAND.md`, `docs/MIX.md`, `mix.json`, and `lists/mix-learn/for-<Monday>.json`, which the
planner reads by itself.

## Steps

1. `git pull --ff-only`, then `python growth.py backlog`: the published pieces not yet cut, oldest first.
2. Write the week's filler ideas to `.scratch/mix/ideas-<Monday>.json`: memes, positive news with a primary source from
   the last 7 days, and level-up advice, in the shape `docs/MIX.md` gives. Never invent a source, a claim or a date.
3. Take the mocks, captions and YouTube titles from content-engine: it makes every asset and every word
   (Ruling, Krish, 2026-11-26). Write `.scratch/mix/mocks-<Monday>.json` with each concept's claim and the sha256 of
   its files. A concept with no finished mock stays not ready; never make one here.
4. `python growth.py mix plan --week-of <Monday> --ideas FILE --mocks FILE --out .scratch/mix/plan-<Monday>.json`
5. Build the payload: the plan's own `week_of`, `targets`, `weights`, `moved`, `slots`, `concepts` and `shortfalls`,
   with `mock_files` and `mock_captions` beside them (`engine/run/handoff.py`, `growth-mix-plan`). Check it first with
   `python growth.py run handoff --event growth-mix-plan --payload FILE`: a dry run that reports nothing. `error` must
   be null, and `mock_file_missing` names what is not finished.
6. Wake the handoff with a `repository_dispatch` of type `growth-mix-plan` carrying that payload, and read its run:
   green, with the parts reported. The payload is never committed: this repository is public.
7. Tell Krish the week's mix is on the publish board and stop. His one press there approves it.

## Done means

The handoff run is green, the week's plan is on the board, and the next maker run says `mix_not_approved` (waiting on
his press) or drafts, never `mix_plan_not_reported`. Until his press nothing is drafted; until release, nothing posts.

## Never

- Approve, or press anything, in his name.
- Post, schedule, publish, send or spend.
- Write a caption, make an asset, or call a concept ready without its finished files.
- Send a plan for a week that is over, or put words, links or file ids in a commit or a log.
