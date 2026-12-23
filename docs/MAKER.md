# The maker: tomorrow's drafts of content-engine's finished assets and captions

**Since 26 November 2026 the maker makes nothing and writes no word.** Ruling, Krish: "I believe that growth should
move all asset production to Content Engine." Content-engine makes every asset and writes every caption and title at
make time (its captions step), and the mix dispatch hands Growth the finished files and those captions. The maker turns
them into Buffer drafts, checks them and hands them off; a caption that fails a check goes back to content-engine and
is never rewritten here (`docs/ENGINE-BOUNDARY.md`, "26 November 2026").

Control Center targets 04:30 UTC daily. GitHub’s 04:33 UTC schedule is the backup.
The [maker workflow](../.github/workflows/maker.yml) checks the remaining
slots today and those due tomorrow in New York. It uses the
[board decision](CONCEPT-MANIFEST.md#on-github-actions) and the current
plan for each day. A late run can overlap an earlier one, so the maker
checks prior drafts before saving another. Release checks the exact
placement again before any scheduling.

Read the run’s `days` and `weeks` first. A successful run covering this
Wednesday and Thursday tells you nothing about next Monday. A slot in
the plan can still be blocked by the [current channel rules](PUBLISHING-AUTHORITY.md#current-channel-rules).
With no plan, [Growth Publishing owns the handoff](../jobs/mix.md).

**Before relying on a timing claim**, check the [publication evidence](REFERRAL-EVIDENCE.md#is-a-saturday-promise-supportable).
The profile fallback can add a Saturday promise even when the edition is
stale. A route check alone cannot verify it. Keep affected wording held
for Content Engine and check the exact revised payload before approval.

## What it does, in order

1. **Reads his authority from Control Center.** His decisions, the plan in
   force and each part's ideas, read back by digest with the same code
   release uses (`autorelease.week_state`). His no on the week makes
   nothing. A plan he has not answered, or one that cannot be trusted, makes
   nothing.
2. **Reads the week's slots.** Which idea goes on which channel at which
   time, from the slots record the handoff keeps beside the plan (below).
   They are checked against what he approved before they are used: every
   idea's channels must be exactly the channels he approved for it, and the
   plan lines he read (how many slots a day, which lanes, how many have a
   ready idea) must be the lines these slots make. Anything else holds the
   whole day loudly as `slots_differ_from_plan`.
3. **Picks the slots of those days** on Instagram, YouTube, TikTok and X,
   each day under its own week's plan. Never LinkedIn. An idea he did not
   approve, or stopped, holds. An idea already made on that channel this
   week (in the week's index) is `already_made`, so a second run makes
   nothing new. The idea, channel and week are marked as taken before the
   draft is saved, so one run can never make two. A draft in Buffer that
   carries the idea's claim but was never handed off (a run that stopped
   between the save and the handoff) is adopted: read back from Buffer, its
   words checked against content-engine's caption, who would share it declared, reviewed blind and handed
   off, with its words unchanged. It is never made again. A post carrying
   the claim that is not a draft, or more than one, holds loudly as
   `made_not_handed_off`.
4. **Fetches the files content-engine made.** Only the exact files he approved, found by
   their hash in the week's mock manifest and downloaded from Google Drive.
   A file whose bytes do not hash to its approved sha256 holds as
   `mock_hash_mismatch`; a file the manifest does not name holds as
   `mock_file_missing`. A post takes the files its format takes: every
   picture for a carousel, the video for YouTube (never a still), the first
   picture (the cover) for a single image, none for a text post.
5. **Takes the caption content-engine wrote.** The mix dispatch's optional `mock_captions`
   (`{concept_id: {channel or "channel:format": {"words", "title"?}}}`, copied from content-engine's
   piece manifest) is kept in the week's mock manifest record beside the files, versioned with them.
   The maker reads the caption for the idea and channel (`channel:format` first); none holds the slot
   as `caption_missing`. It checks the caption exactly as written: the claim word for word, the
   channel's length, content-engine's copy lint (no names of Krish, no em dashes), no ask for the share,
   the voice check, and a plain YouTube title. A caption that fails holds with that code and goes back
   to content-engine; nothing is rewritten here. Then the maker adds the subscribe route, only when the
   caption carries none (`with_route`), and an Anthropic call declares who would send the post to whom
   and why, from the fixed words (the share block release needs). **His words on the option** (the
   board's `note`; Ruling, Krish, 2026-11-02) are context for that declaration only; a quote that reads
   as what not to say still holds the slot as `note_needs_krish`, loud, for him to answer.
6. **Reviews the words blind.** A separate Anthropic call sees only the
   post's format, its words and its files' blind names, under the blind send
   test lens (`social/share.json`). Its answer must name the receiver and the
   job the post declares, and is judged again at the draft's own digest by
   `spec.review_reason`, the judge release uses. This review is
   maker-attested: a second, blind call on content-engine's words. It is not an independent judge.
6b. **Binds content-engine's 10/10 judges' pass** (a carousel or a Short; Ruling, Krish,
   2026-11-12: "Judge them; count passes."). Since 26 November 2026 content-engine's make flow asks the
   judges itself, before the asset reaches Growth; the maker asks no judge. Once the draft is saved it
   binds the pass to the Buffer post (`op: bind`, the artifact named from the saved post's format,
   channel, exact words and pictures; `engine/run/judges.py`), and `growth.py run board tick` reports
   every sent post (`op: live`), so content-engine's North Star reading counts each judged post that
   went live. A bind that does not land is counted (`bind_failed`) and never stops the post.
7. **Saves the draft and hands it off at once.** The post is saved in
   Buffer as a draft (`saveToDraft: true`, no due time) and read back. If
   Buffer reads it back as anything but a draft with no due time, the whole
   run stops at once, loudly, as `draft_not_a_draft`, and no further draft
   is made. Otherwise it is rebuilt from Buffer exactly as release rebuilds
   it and recorded in Control Center by the handoff's own code straight
   away, that draft alone: its review at the post's own hash and the day's
   index that release reads. So a crash, a refused key, a Buffer error or the
   job's time limit later in the run never strands a draft already made. A
   handoff that does not record it stops the run as `handoff_incomplete`,
   and the next run adopts the draft.

Buffer's GraphQL input for a new post requires a mode, so the maker sends
`addToQueue` with `saveToDraft: true`, the shape this repository's draft
tools have always used, and never a mode that names a time or sends now.
Whether `saveToDraft` wins over the mode is proved only by Buffer's answer:
the first live run proves it, and if Buffer queued the post that run stops
after that one post, loudly, so Krish can delete it before it goes out. The
first live run also proves the draft listing's filter by creation time
(drafts created since the week's Monday less seven days).

Run by hand (`workflow_dispatch`), it is a dry run unless deliver is ticked:
it reads, checks and reviews the captions, and saves nothing and records
nothing. By hand it may also name the New York day to make, but only today
or tomorrow there, so a yes given after the night's run can still be made
that morning.

## With no approved mix

The maker **makes nothing** for a week without an approved mix.
Ruling (Krish, 2026-11-12) allows one weekly reminder. The standing plan
stopped supplying X drafts when Content Engine took over every caption
(Ruling, Krish, 2026-11-26).

Inspect `holds`, `standing`, `skipped_weeks` and `drafted_from` together.
The [standing plan](../specs/standing-plan.json) covers the Mondays of
2 November through 21 December 2026. The reminder path applies only to
a listed week while the plan is available and has not been declined.

| What the maker reads | Inside the standing plan | Outside the standing plan |
|---|---|---|
| No reported plan | One missing-plan notice. A second consecutive week can fail the first run. | `mix_plan_not_reported` fails the run. No reminder or request for approval. |
| No proposed days or no matching approval | One weekly request, subject to the checks below. Verify there is a real proposal before asking Krish. | `mix_not_proposed` or `mix_not_approved` can hold quietly with exit code 0. No reminder. |
| Valid plan and matching approval | Apply all placement checks. | Apply the same checks. Reminder coverage grants no authority. |

**Year change.** A run covering Sunday 27 and Monday 28 December can skip
the Sunday in `2026-W52` and hold Monday in `2026-W53`. Friday 1 January
2027 is still in `2026-W53`. Check the target Monday in [the handoff](../jobs/mix.md)
instead of relying on a reminder. Never extend the frozen plan by editing its dates.
[Maker tests](../tests/test_run_maker.py) cover the missing plan and the reported
plan without a decision.

The following notices apply only inside the covered weeks.

**The ask.** The first run that finds such a week puts one ask on his list
through the same report route every proposal of this engine takes: a live
report at `makeyourmindup:mixask:<ISO week>` with one strategy proposal,
"This week's mix isn't approved", saying nothing goes out until he approves
it and how to switch (approve the week's mix on the publish board). It
expires when the week ends. A run raises it only when that address is still
empty (`already_raised`), and an address it cannot read counts as raised, so
it is never asked twice. A week that is already over gets no ask
(`week_over`), and the runner takes back one still waiting on him once its
week ends (`engine/stale_asks.py`). It carries the engine's state
(priorities, obsessions and next steps) when the directive serves
`features.engine_state` (`report_state`). A dry run says `would_raise` and
writes nothing.

**With no plan at all.** When no plan was ever built and sent for the week
(`mix_plan_not_reported`) there is nothing on the board to press, so he is
asked nothing. The first run that finds it reports one hold, at
`makeyourmindup:mixplan-missing:<ISO week>`, naming the step a session runs
(`jobs/mix.md`); later runs that week say `already_told`. When the week before
had no plan either, that first run also fails (`no_mix_plan_two_weeks_running`).
Later runs can pass without a draft. Check the hold and plan records directly.
Before 21 December 2026 the maker asked for approval even when the plan
was missing. The weekly request now requires a reported plan.

**Switching to his plan.** Every run reads the week's authority first. Once
his mix is approved, the next run makes his plan’s eligible drafts only
after the remaining checks pass (step 2 onwards).

**A past week.** A week whose only day in the run is a rest day (the
Sunday that ends it, beside Monday of the next) has nothing to make: it is
skipped, and its hold, if it has one, is noted in `skipped_weeks`, never
failing the run.

**What it says.** The run's JSON line names what each week was drafted
from (`drafted_from`: `his_mix` or `no_approved_mix`), each such week's
reason and ask or notice (`standing`), and the skipped weeks (`skipped_weeks`),
codes and counts only; the job summary says the same in a line a week.

## What it never does

- Schedule, publish, queue or delete a post. Only release schedules, and
  only what passes every gate.
- Draft to TikTok or LinkedIn in Buffer. An X draft must stay unscheduled.
- Use a mock file that is not one he approved, byte for byte.
- Make a second draft of one idea on one channel in a week.
- Write, rewrite or shorten a caption: every word is content-engine's, and only the subscribe route is added.
- Make, render or compose an asset, or ask a judge (content-engine does all three).
- Change the words or digest of anything he approved. The slots and the mock
  manifest are records of their own, kept beside the plan.
- Write words, ids, links or keys to the log. The log is counts and reason
  codes only; nothing is uploaded.

## What it reads

- **Control Center:** his decisions; the plan in force
  (`makeyourmindup:mixplan:<week>:<n>`) and each part's report; the week's
  slots record (`makeyourmindup:mixslots:<week>:<plan key>:<i>`); the week's
  mock manifest (`makeyourmindup:mocks:<week>:<plan key>:<n>`, its highest
  version); the week's
  derived index (`makeyourmindup:derived:<day>:<n>`). The plan key is the
  first 12 characters of the hash of the plan's part digests, so both
  records belong to exactly the plan he decided on (`engine/run/cc_records.py`).
- **Google Drive:** each approved mock file, by its file id, from
  `https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download`.
  The week's files sit in the shared `mocks/<ISO week>/` folder, each named
  `<sha256>.<ext>`. Buffer is given the same link, so release downloads and
  hashes the same bytes when it rebuilds the post.
- **Buffer:** this engine's channels, to find what is already made (drafts
  created since the week's Monday less seven days, and posts scheduled or
  sent since the Monday), and each new draft, read back.
- **The repository:** `mix.json`, the social records (formats, channels,
  copy lint, share rules), the standing plan (`specs/standing-plan.json`, only
  to know which weeks it covers) and nothing on Krish's PC.

## Where the slots and the mock manifest come from

The handoff writes both when the week's mix plan is dispatched
(`growth-mix-plan`, `engine/run/handoff.py`). The slots come from the plan
itself. The mock manifest comes from the dispatch's optional `mock_files`
field, `{sha256: Drive file id}`, the files content-engine made and put in Drive, and its optional
`mock_captions`, the captions content-engine wrote for each idea and channel.
Every key must be one of the plan's own mock hashes; an idea with a mock
file it does not name is counted as `mock_file_missing`, and the maker holds
it.

A plan dispatched before these records existed gains them by being sent
again, unchanged, with `mock_files` and `"records_only": true`. The runner
then writes the slots and mock records and nothing else, and refuses
(`records_only_plan_not_in_force`) unless every part and the version it
rebuilds are already the plan in force in Control Center, so no new version
can withdraw his yes and his digests never move. Run by hand as a dry run
with `records_only`, it reads Control Center and says whether the plan is in
force without writing anything.

A mock manifest with a mistake in it (a file id that serves the wrong file)
is corrected the same way: send the plan again with the right `mock_files`
and `"records_only": true`. The runner writes the corrected map as the next
version, in the next numbered record after the last one, and the maker reads
the highest version. Its keys must still be the plan's own mock hashes, and
every file's bytes are still hashed before use, so a correction can only
point at a file he approved.

## What it trusts

- **His approval is the idea, the channel and the week.** He approves each
  idea with its mocks and the channels it runs on, for that week. The day
  and time a plan places a post on is planning, not approval: the maker
  makes the post on the day its slot names, and the plan's own checks keep
  each idea on exactly the channels he approved.
- **The slots and the mock records are written only by repository
  dispatch.** They come from the handoff runner, which only someone with
  write access to this repository can start. Nothing else writes them.
- **Every mock byte is hashed twice.** The maker downloads each file and
  checks its hash before it saves a draft, and release downloads and checks
  it again before it schedules the post. A file whose bytes differ from the
  hash he approved is never used.
- **The Drive files are in Krish's own Drive.** The links point at files in
  his own Google Drive folder, so the bytes come from his account, and the
  hash check holds whatever a link serves.

## Cost, said every run

- **Taste.** His approved voice rules and floor guided the caption writer until 26 November 2026; the writer is
  content-engine's now, so it reads them there. The blind reviewer never reads taste.
- **Every paid call is metered.** The client counts the tokens each
  answered call used (a refused or truncated answer is billed, so it
  counts). The run's summary carries them as `model_usage`, and the run
  posts them once to Control Center's meter
  (`POST /api/growth/engines/makeyourmindup/meter/usage`, the body of
  `/api/meter/usage`, source `growth-makeyourmindup`, job `maker`), so the
  calls count toward the chain's weekly cap. A refusal is logged as
  `meter_<code>` and never fails the run.

## Its secrets

GitHub repository secrets, read only on the runner:

- `CONTROL_CENTER_ENGINE_TOKEN`: reads his decisions and the week's records,
  and records each draft's review through the handoff.
- `BUFFER_API_KEY`: reads this engine's channels and saves each draft.
- `ANTHROPIC_API_KEY`: declares each caption's share and runs the blind review. Without
  it the job holds loudly as `anthropic_key_missing` and makes nothing.

## When it holds

Every hold has a code in the run's summary. A hold that means a person must
look (a slots record that does not match the plan, a missing mock manifest,
a draft saved but not handed off, a draft whose files Buffer changed) fails
the run. For a missing plan or decision, [check the week and reminder
coverage](#with-no-approved-mix). A hold on one post can leave the
other slots free to proceed.

**If the run reports `draft_not_saved`, check what already exists.** Read
the slot counts, Buffer drafts and Control Center handoff together. A
channel refusal and an uncertain save can share this code. Never infer
that all writes failed or repeat a save on that basis.

The [signed-channel test](../tests/test_run_maker.py) uses four synthetic
slots. The maker blocks TikTok before sending a draft to Buffer under the
[current channel rules](PUBLISHING-AUTHORITY.md#current-channel-rules).
Instagram, X and YouTube each have one unscheduled draft. On the next
pass the maker recognises all three, makes no new drafts and still reports
the hold. This example grants no publishing permission.

Some failures stop the whole run at once, loudly, and make nothing more:
a draft Buffer did not keep as a draft (`draft_not_a_draft`), a handoff that
did not record a draft (`handoff_incomplete`), and an Anthropic API that
stays busy or down. A busy API (429, or a 5xx such as 529 overloaded) is
tried three times, waiting as it asks and never more than 60 seconds in all
for one call; after that the run fails with the API's code.

## How long a run can take

The job may run for 30 minutes. One Anthropic call takes at most 240
seconds: three tries of at most 60 seconds each and 60 seconds of waiting.
The run gives itself 20 minutes for that work: no Anthropic call reaches
past it and no post is started after it (`maker_out_of_time`, loud), so the
time spent on the share and the review is bounded whatever the number of slots. That leaves 10
minutes for the last post's save and handoff. Posts left unmade are made by
the next run while their slots can still be released.
