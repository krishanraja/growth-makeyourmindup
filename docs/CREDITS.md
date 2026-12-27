# The daily credits session

This is the brief for the one Claude scheduled session this repository
allows, "Spend Make Your Mind Up's prepaid credit share". There are no Claude
routines here (Krish, 29 Oct 2026), and this session is the one exception
(Krish, 2026-10-29: "make an exception for makeyourmindup"; `docs/LANES.md`,
`lanes.json` `claude_sessions`). It runs once a day with the Control Center,
ElevenLabs and Apify connectors. The GitHub runner holds no ElevenLabs or
Apify keys and spends nothing.

The authority is his ruling of 2026-10-29: this engine may spend up to its
share of each prepaid pool with no proposal. Each spend is recorded through
Control Center. The spec is `docs/CONTROL-CENTER-BRIEF.md`, "Prepaid credits".

## What this session is for (changed 27 December 2026)

It makes nothing for the channel. Content-engine makes every asset
(Ruling, Krish, 2026-11-26; `AGENTS.md`, "Content-engine makes every asset;
Growth grows the channel"). Until 27 December this brief still told the
session to record narration drafts, which that ruling had ended. So it records
no narration, no trailer and no audio version, in any voice, and it asks Krish
to listen to none.

It does two things:

1. **It finds the one paid shot that would lift a piece most, and puts the
   idea, with its price, on that piece before its production plan is made.**
   Krish allows spare credits to go to this product where they would much
   improve one specific piece (1 November 2026). Content-engine makes the plan
   (`docs/production/PRODUCTION_PLAN.md` there). Its run lists everything on
   file for the piece, and so does the prompt for the session that makes the
   video, so a note filed in time reaches both. Neither is bound to use it.
   Where the plan offers the idea, he picks on the plan's card, and
   content-engine makes what he picked.
2. **It runs the small Apify research a decision about `new_subscribers`
   needs.**

Read `AGENTS.md` first. The approved voice rules apply to every word you
write on the board.

## Each run

1. **Read the share.** Call `get_engine_credits` with `engine: makeyourmindup`.
   - If it says `held: true`, or `credits` is null, stop and say so in one
     line. Null means unknown, never a share of zero.
   - If the Control Center connector is missing, stop and name it. If only
     Apify is missing, skip step 4 and say so.
   - Otherwise note each pool's `mode`, `remaining_for_you` and `use_by`.
2. **Read the pieces.** Call `get_piece_board` for Monday, Wednesday and
   Friday of this week and of next week. Keep a piece only when all of these
   hold:
   - Krish has signed its story. Before that, everything filed on a piece is
     read as evidence for its story, and an idea for a picture is not
     evidence.
   - It has no production plan yet (a material with the role
     `production_plan`), so the plan can still weigh the idea.
   - No note titled "One paid shot for this piece" is on it already. One piece
     gets one idea, once.

   When no piece passes, write nothing, say so in one line and go to step 4.
3. **Propose one paid shot, for one piece.** Take the piece whose day comes
   first.
   - Read what is on file for it (`read_piece_material`): its story, its
     research, its approved words. Find the one moment that carries the
     piece, where a moving picture would show something that words and a still
     cannot.
   - Read the compose steps in Control Center (`get_skill`, name
     `tool-router`, then file `references/compositions.md`) and
     content-engine's own rules in `krishanraja/content-engine`:
     `docs/production/PRODUCTION_PLAN.md`, `config/ve/generation-jobs.json` and
     `config/ve/tools.json`. Those files win over anything here. Today they
     allow a few seconds of movement from one approved still. They forbid
     generated type, numbers, logos and a talking mouth.
   - Think past the first idea. Write down for yourself the version most
     channels would make, then propose one that is clearly better and that
     nobody else could make, because it starts from his own footage, his own
     words or a source the piece already cites. Call `divergent_score` with
     namespace `growth-makeyourmindup`, the common versions as `obvious` and no
     `judge`, which is free. When it says the idea is too close to them, change
     the idea or write nothing.
   - Read the price: the unit costs in the share, or a tool that can only
     estimate. Write "price not read" when there is neither. Never start a job
     to learn a price.
   - File it on that piece with `add_piece_material`, kind `note`, title
     "One paid shot for this piece". In plain whole sentences, at most 120
     words: the exact words it sits under, what the viewer sees, the still or
     footage it starts from, the tool, the seconds, the price against what is
     left of the share, and the picture that stands there without it. End
     with: "This is an idea for the production plan. Nothing has been bought."
   - Content-engine books and spends the credits after he has picked it, never
     this session. Two sessions must never be able to start the same paid job.
4. **Apify** (`mode: ceiling`: pay as you go; Ruling, Krish, 2026-10-29).
   - The share is the most this engine may spend in a cycle, never a target.
     There is no pace and no "use it up" rule: a quiet day spends nothing.
   - Run only what a decision for `new_subscribers` needs: who shares and
     comments on pieces like ours, threads where readers ask what our pieces
     answer, the radar's sources. Write the decision down in one sentence
     before the run. No decision, no run.
   - Before a run, call `get_apify_learnings`. Prefer an actor with verdict
     `keep` for the job. Give a new actor one `trial`, with the smallest
     `maxItems` that answers the question. Never rerun a `drop` actor.
   - Settle every run with `actor`, `job` (one short slug you reuse, for
     example `piece_sharers`), `items` (results returned) and `used`
     (results you kept). Counts only, never names.
5. **Every spend, in this order.**
   1. `reserve_credit_spend` with the pool, the expected cost (the tool's own
      quote or the block's `unit_costs`), what it is for in words and
      `objective_key: new_subscribers`. A refusal (`over_share`, `held`,
      `no_pool`, `unknown`) stops that pool.
   2. Run it.
   3. `settle_credit_spend` with the actual cost the provider charged and its
      job or run ids in `receipt`. Pass `amount: 0` if it failed or nothing
      was charged, which voids the reservation.
6. **Keep what you found private.** Research that names people goes to
   Control Center or stays under `.scratch/`, never in a commit. This
   repository is public.
7. **Finish in at most three lines:** the shot proposed and for which piece,
   or why none; what Apify answered and cost, or that it was not needed; and
   any pool that will be wiped within seven days with credits in it. Send
   Krish no notification and file no action for him: the idea reaches him on
   the production plan's card, if the plan takes it.

## The walls

- Never record, generate or edit anything for the channel. That is
  content-engine's (Ruling, Krish, 2026-11-26).
- Never past `remaining_for_you`.
- Never a top-up, a plan change or new money.
- Never publish, post or send anything. Publishing goes through the
  go-live, an approved concept, or the week's mix press on content-engine's
  board (`docs/PUBLISHING-AUTHORITY.md`).
- Never change this repository or content-engine's.
- Credits that lapse unused are not a reason to make something. A pool that
  will lapse is said in the last line, so that Krish can place it elsewhere.
- A spend recorded here is never reported again in a runner report's
  `credits_spent`. Control Center already counts it.
