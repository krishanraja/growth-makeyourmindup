# The weekly mix

Ruling (Krish, 2026-10-29): repurpose every past piece into carousels,
interleave them with memes, positive news and the other filler lanes, three or
four posts a day on Instagram, YouTube, TikTok and X, and he approves each idea
and its mock once (`CHANGES.md`, R101 to R103). "The more we flood these
channels right now, the faster we learn."

## What the planner does

`python growth.py mix plan --week-of YYYY-MM-DD` (the Monday) reads:

- the backlog inventory (`growth.py backlog`, `.scratch/backlog/inventory.json`):
  every published piece, oldest unamplified first, then partly amplified, with
  the channel formats still open;
- the lanes in `mix.json`, which only an interactive session changes. An explainer
  goes in the practical advice lane (`level_up`) when it gives the reader one
  thing to do (Ruling, Krish, 2026-12-27). How-to and quiz posts have no lane
  until Krish gives them one;
- `--ideas FILE`: this week's filler ideas, each with `idea_id`, `lane`,
  `idea`, `claim`, `source_url` and `source_date`, and optionally `note`, the
  Substack Note hook planned with it. Given ideas, the plan also asks
  divergence-engine to score every caption hook and Note against the live posts
  held here, with zero model calls, and flags in `hook_guard` a hook that sits on
  the obvious one or repeats one already live; nothing is dropped. Dormant until
  Control Center serves it; `--offline` skips it (AGENTS.md, "Ask
  divergence-engine");
  to check a hook by hand, `python growth.py divergent score --problem TEXT --ideas-file F --obvious-file F`
  (AGENTS.md, "At will");
- `--mocks FILE`: `{concept_id: {claim, mock_sha256, style_card?}}` once the mocks exist (Content Engine supplies the files
  and copy under the [handoff contract](ENGINE-BOUNDARY.md)); `style_card` names the
  inspiration card Krish ticked as a style to use within a week that the mock was made in (protocol 1.21.0,
  `docs/ENGINE.md`), never part of the hash he approves;
- `--learn FILE`: last week's `mix learn` output.

It lays out Monday to Saturday. Sunday is a rest day and gets no slot. On
Instagram and YouTube the daily target is four. On Monday, Wednesday and Friday
the piece's own cut takes one, so the mix fills three there and four on the
other days (`daily_posts_target` and `daily_posts_floor` in `social/channels`).
Times are New York: 08:30, 12:30, 17:30 and 20:30, the series slot at 12:30.

Decision 20, which Krish signed on 10 December 2026, came after the ruling above,
and the plan follows it (`engine/buffer_channels.py`):

- **TikTok gets no slot.** Krish uploads there by hand. The plan says so.
- **X gets one post a day**, counting the piece's own, so the mix fills Tuesday,
  Thursday and Saturday. Each is saved in Buffer as a draft and waits for
  Krish's approval there. A yes to the plan never posts it. Krish said on
  26 December 2026 that the mix may use this slot.

A full week is 45 slots from about 21 ideas. These are **planning targets**.
Check each placement against the [channel rules](PUBLISHING-AUTHORITY.md#current-channel-rules).

## Built by a job

`.github/workflows/mix-plan.yml` runs `python growth.py run weekplan`
([`engine/run/weekplan.py`](../engine/run/weekplan.py)) with no model.

- **On Sundays at 14:23 UTC,** after the learn job, it reads next week's package
  from content-engine's board (`GET /api/board/<Monday>/week-package`, with the
  key the board tick already uses). It builds the same plan as `mix plan` above
  and sends it through the same handoff as any other. Krish still approves it.
  With no package and no plan it posts one hold naming content-engine and fails.
  A package with no finished asset gets the same hold.
- **On Mondays at 19:23 UTC,** after Krish's press on the board, it reads the
  same week once more. A fuller package becomes the plan's next version, and the
  same package changes nothing. By then Monday's own posts have missed the
  maker's run, so the second read serves Tuesday onwards. Run it by hand with
  `again` ticked after a later press.
- **When a package is sent to it** (`repository_dispatch` of type
  `growth-week-package`), it builds that one.

The board answers 404 while content-engine's switch is off or when no approved
idea can be listed. Both mean there is no package. Any other refusal means the
board could not be read: the job tries three times, then fails under that code,
and never says there was no package.

The package is `growth-week-package/1`. Every field in it is one the planner or
the handoff already takes, under the same name:

| Field | What it holds |
|---|---|
| `schema`, `week_of` | `growth-week-package/1` and the Monday |
| `ideas` | the `--ideas` list above, each with an optional `day` |
| `mocks` | the `--mocks` map above, each with an optional `day` (for a past piece's carousel, which is in no list of ideas) |
| `mock_files`, `mock_covers`, `mock_captions` (optional) | the [handoff's own fields](../engine/run/handoff.py): each file's Drive id, each cut's cover frame, each caption by channel |
| `mock_choices` (optional) | for each concept, why its version won: `checked_against` (the doctrine), `alternatives` (at least two others that were made, each with `what` and `why_not`) and `why_this_one` |

`day` is `mon` to `sat`: the board day Krish approved the idea for. The planner
puts that idea on that day only, once per channel where a slot is free, in the
order the ideas are listed, and the slot takes the idea's lane. If the day is
full on a channel, the idea is left off that channel. Ideas with no day fill the
other slots as before.

A finished idea is planned only on channels its files and captions allow, by the
maker's own rule. YouTube takes a video, so an idea made only of pictures gets no
YouTube slot. Instagram takes a carousel of two or more pictures for good news and
practical advice; an idea made as one video goes there as a short video, and the
plan Krish reads names it. A video is a file with a time in `mock_covers`.
A channel with no caption is left out. The slot stays for another idea.

The reasons ride into each post's review record in Control Center. They are never
a gate: a concept with none, or with one that cannot be read, is made and posted
as before, and its record says nobody recorded why. A wake of type
`growth-mix-plan` already uses the ten fields GitHub allows, so the reasons travel
in this package.

GitHub carries at most 65,535 characters in one wake, and a full week with its
captions is larger. So a wake may carry a link to the package instead:

```json
{"schema": "growth-week-package/1", "week_of": "YYYY-MM-DD", "package": {"url": "https://...", "sha256": "..."}}
```

The link opens the package above as a JSON file, with no sign-in. The job checks
its sha256 and its week, and refuses a file over 2 MB. Small weeks can still
come whole. This job never prints the link, but anyone who has it can open the
file.

content-engine's switch is off until Krish turns it on, so no real package has come yet. The one in [`tests/test_run_weekplan.py`](../tests/test_run_weekplan.py) is synthetic.
Try one with `python growth.py run weekplan --package FILE`, which reports nothing.

## Which source dates qualify

For `positive_news`, [`idea_pool`](../engine/mix.py) requires the primary
source’s HTTPS URL and original `source_date` in `YYYY-MM-DD` form. The
range runs from Monday minus [`fresh_days`](../mix.json) through the Sunday
ending that week, inclusive. Use only published sources that can be checked.
Krish set the limit at 21 days on 27 December 2026; it was 7 before.
A new edit, retrieval date or board review never resets a source’s age.

For Monday 28 December 2026 the range is 7 December through 3 January.
A story dated 6 December fails. One dated 7 December clears the date
check alone. Check each claim separately before treating a round-up as a
news input. The planner reads the single date supplied for an idea and
cannot establish the dates of the other stories for you. Keep the original
evidence with Content Engine. Never apply this rule to unrelated lanes.

Check `refused_ideas`, unfilled `shortfalls` and concepts with `ready: false`
separately. A slot can have a concept while its claim or mock is still missing.
The [boundary test](../tests/test_mix.py) covers both ends of the year change.

## The lanes and the ratio

| Lane | Default weight | Bounds | Source | Placement |
|---|---|---|---|---|
| Repurposed carousels | 50 | 30 to 70 | the backlog | IG carousel, a Shorts slideshow, an X cover card |
| Memes | 25 | 10 to 40 | ideas | meme on Instagram, Shorts and X |
| Positive news | 15 | 5 to 30 | ideas, primary source dated within 21 days | as the carousel lane |
| Level-up advice | 10 | 5 to 25 | ideas | carousel, Shorts, X text |

The lanes are the 28 October off-day lanes (`docs/ENGINE-BOUNDARY.md`) plus
the derived carousels, now on every day. Growth plans the lanes and slots; content-engine makes every post in
them, captions included (Ruling, Krish, 2026-11-26: content-engine makes every asset). Weights become whole slots by largest
remainder (25 a week per channel: 13, 6, 4 and 2 by default) and are spread
through the week by smooth weighted round robin, so lanes interleave and every
day carries a repurposed carousel. A piece or idea runs at most once per
channel in a week, and never in a format already made on that channel. A slot
with nothing approvable is a shortfall, never filled with unapproved creative.

## Proposed lanes, not active (Ruling, Krish, 2026-12-01: "Yes to all")

Two lanes Krish approved in principle on 1 Dec 2026. Neither is in `mix.json` yet, because every lane there takes
slots (`engine/mix.py` has no inactive lane): each goes in, with its weight, only once Krish approves its card mock.

- **question_card**: daily. The day's strongest "question to sit with" from the Edition (content-engine's curation
  judge picks the three; the writer writes the question), as a still card content-engine makes from the v5 Library:
  the story's picture, the question, and "Brain Food, free every Saturday". Questions invite replies, and replies are
  the organic reach the North Star counts. Growth posts it; to keep Krish inside his time budget he approves the
  week's cards in one batch on Sunday.
- **brain_food_carousel**: Saturday morning, beside the email. The week's three best questions as a carousel from the
  v5 Library, last slide "Brain Food, free every Saturday".

Content Engine supplies the mock for review. Check [Brain Food status](REFERRAL-EVIDENCE.md#is-a-saturday-promise-supportable)
before using either example’s timing claim.

## Which approval counts

An editorial idea, a selected piece and a distribution decision are different
records. The [current board decision](CONCEPT-MANIFEST.md#on-github-actions)
uses individually approved options first. Where none exist, an earlier weekly
approval can apply only to the exact days and mix digest. A change of day
follows the board. A refusal on any plan part stops the week.

The planner proposes one idea, claim and set of mock files per concept,
bound by `concept_sha256`. When a local plan file exists, the Sunday report
can carry its proposal. A yes on that proposal alone gives the live maker
no authority. Removed or altered concept lines stay stopped across versions.
Changes to the terms require reconciliation before release.

### Local run specs

Then `growth.py run new --start <Monday> --mix <plan file>` puts the ready
concepts in the week's spec. In the loop's own run, right after it reads his
decisions, `engine/run/decision.py` writes decision.json `concepts`
{concept_id: concept_sha256}, `concept_manifest`, `stopped_concepts` and the
signature's `concepts_digest` and `concept_proposal_id`, which must name the
week's mix plan (`makeyourmindup:mix:<ISO week>`) or the run is refused
(`growth.py run decide SPEC` for a spec made later; never by hand). With no
go-live for the week, decision.json is concept-only and the approved mix plan
is the go-live for posts made from its concepts; any other post still needs
the week's go-live. The exact fields are in `docs/CONCEPT-MANIFEST.md`. Each
post made from a concept names it in `concept_id`. Release posts it with no
digest of its own while it matches the concept: one of its placements, only
its mock files, its claim word for word. A text-only placement (X text, no
files) is made from the claim alone and carries no mock file. Anything else
holds as `departs_from_approved_mock`.

Because no signature of his covers each such post, release holds it unless:

- `review/<slot>.json` passes it at its own `payload_sha256` (the blind send
  test for a snackable format), so words added after the claim are reviewed
  too (`concept_post_not_reviewed`);
- its channel's New York day has room under the daily cap (the lower of the
  live cap, `engine/intensity.py`, and the most a day the approved plan
  states, decision.json `concept_daily_caps`; four on these channels), counted over this run's ledger, every
  other run's scheduled releases and the posts he signed one by one in the
  spec, which keep their place (`concept_daily_cap_reached`; an unreadable cap
  holds as `concept_daily_cap_unknown`);
- no decline in the loop's go-live ledger is still unmatched to its plan
  (`unresolved`): any of them may be his no on the mix plan, so every concept
  post holds (`concept_stop_unresolved`).

A concept in `stopped_concepts`, or a stop on the mix plan proposal in the
loop's go-live ledger, holds every post from it. The loop records stops and
unmatched declines in that ledger each run (`cc_loop.record_stops`), and
rewrites decision.json with no concept approved, the reason in
`concept_hold`, whenever the plan file no longer rebuilds, his yes was on
another plan digest, or a decline is unmatched. Copy lint, share asks, the
ecosystem route, the channel lock and route capability checks still run on
every post. LinkedIn stays his click.

`run lint` checks concept slots too: a slot off its concept's placement, mock
or claim is `concept_mismatch`, one naming a concept not in the spec is
`unknown_concept`, and signing the concept approves its mock files for the
posts made from it (no separate `creative_approval_ref`).

## Live: the readback

A local spec lets an operator inspect readiness. It proves neither delivery
nor permission to schedule. Check the current plan version, slots and board
decision on every run. Preserve prior decisions and any stricter holds.

On GitHub Actions (L0) the plan goes to Control Center through the handoff
(`growth-mix-plan`), in parts of at most 8,000 characters when a full week is
longer, and `engine/run/autorelease.py` reads his decision and the plan back
from Control Center by digest each run, then checks the board as described
[above](#which-approval-counts). Every part expires when its week
ends, a plan for a week that is already over is refused whole (`week_over`),
and the runner takes back any part still waiting on him once the week is
over (Ruling, Krish, 2026-11-12; `engine/stale_asks.py`).

## Learning

Ruling (Krish, 2026-11-12): the engine reads subscribers every week and
judges posts by subscribers, not engagement. Every Sunday at 10:30 UTC, before
next week's plan is made that day, `.github/workflows/learn.yml` runs
`python growth.py run learn`: it takes the posts of the latest week whose posts
have all had their seven days, applies the [same GA4 evidence
checks](REFERRAL-EVIDENCE.md#how-a-post-earns-a-verdict) as Measurement
and finds each post’s concept and lane by its Buffer id in that
week's derived index in Control Center. A post not made from the mix is
counted and left out. Then `python growth.py mix learn --verdicts FILE --out
lists/mix-learn/for-<Monday>.json` tallies the verdicts by lane and channel,
with counts and reason codes and no id, word, URL or figure, and the workflow
commits that one file to main. `python growth.py mix plan --week-of <Monday>`
reads `lists/mix-learn/for-<Monday>.json` by itself when it exists and says so
(`--learn FILE` names another, `--no-learn` plans on `mix.json` alone).

Each post's What-Works verdict may also land at `verdict/<slot>.json` in its
run folder (docs/RUN.md). `python growth.py mix learn SPEC [SPEC ...]` joins
each verdict to the post's concept and lane, by lane and by channel; the
release ledger records each post's concept too. The next `mix plan` moves a
lane by 5 when it has at least 3 judged posts and works minus fails is at least
a third of them (down by 5 at minus a third), inside its bounds. Insufficient
verdicts never count, and a lane with too few judged posts keeps its weight.
The GA4 signal shows an association. It cannot establish incremental subscribers.

### A comparison that leaves the calendar alone

The [proposed Threads and Notes comparison](REFERRAL-EVIDENCE.md#one-proposed-comparison-currently-inactive)
uses existing companion placements only. Neither channel is a filler lane
in `mix.json`. Keep the proposal inactive until exact approvals, confirmed
delivery and permissioned cohort evidence are available. A missing slot
stays missing. Never promote a fixture, an empty week or the proposed
review threshold into a lane weight.

## Sunday is a rest day

Ruling (Krish, 2026-11-02): "Let's eliminate Sunday from Publishing anythign
permanently. Sunday is rest and planning and ideation day." `mix.json`
`rest_days` names Sunday. The Off-days section offers nothing on Sunday,
the maker holds a Sunday slot as `rest_day`, and release holds any post due on
a Sunday (New York time) as `rest_day`, loud as `scheduled_on_rest_day` if it
is already scheduled. A time that cannot be read counts as a rest day. The
weekly plan has laid out no Sunday slot since 26 December 2026.

## Interest versus paid, 15 Nov 2026

`docs/reviews/2026-11-15-interest-vs-paid.md` reads every post since 5 Oct: Instagram posts on one AI thing a reader can use or recognise hold people for 14 to 45 seconds and get shared, while the large TikTok, YouTube and Facebook spikes of 11 and 13 Nov bought reach with the lowest engagement per view. Its five proposals wait on Krish's Yes; the mix rules above are unchanged until then.
