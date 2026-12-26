# Quality manual

This repository gets Make Your Mind Up read: it plans the week's posts, turns approved assets into Buffer drafts, schedules them, drafts replies and outreach for Krish, and counts what brought a subscriber. content-engine makes every asset and every caption.
11 out of 10 means this: readers who did not write them see ten new drafts among 30 past posts whose results are known, and pick the ones they would subscribe from. A draft goes out only if it beats the median past post, and the readers count only while their ranking matches the real results on the 30 at least 70% of the time. Proposed on 24 December 2026; Krish has not ruled on it.
On 24 December 2026 the safety checks work. The weekly number is at U5, the level that needs a new route: the week of 14 December brought 0 new subscribers against a target of 1,312 ([NOW.md](../NOW.md)). No post in the six weeks judged so far came from an approved weekly mix, and none of the ten registered experiments has started.

## How to use this

Pick one part, from the top unless you have a reason. Read its entry. Follow [The loop](#the-loop). Change one thing, prove it with the part's check, then write the new result and its date back into the entry. If a fault got through, add it to `invariants/failures.json` first.

"Blocks the merge" means the check runs on every pull request. `.github/workflows/auto-merge.yml` and `.github/workflows/stray-guard.yml` merge a ready pull request by themselves once every check is green, unless it is labelled `keep`. Whether GitHub itself refuses a red merge is a setting: read live, in the repository's settings.

`python growth.py --self-test` runs every file in `tests/` and takes about four to seven minutes. While you work, run the one file: `python -m unittest discover -s tests -p test_mix.py`, for example. To judge a picture, a caption or a video, go to [content-engine's quality manual](https://github.com/krishanraja/content-engine/blob/main/docs/QUALITY_MANUAL.md).

## The parts

### The week's plan

- **Bar.** By Sunday the next week has a plan whose every idea has a finished asset, a caption and a source, and Krish has pressed yes on it. Three or four posts a day on each of Instagram, YouTube, TikTok and X (Krish, 29 October 2026), except TikTok, which Krish uploads by hand, and X, one a day as a draft for Krish's approval (decision 20, 10 December 2026), and only where [the channel rules](PUBLISHING-AUTHORITY.md#current-channel-rules) allow it.
- **Good.** None yet: no post in the six learning files has come from an approved mix.
- **Bad.** Found 22 December 2026: no job had built a plan since 29 October, and the maker kept asking Krish to approve one that did not exist and passed green (a2439b1).
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_mix.py` and `tests/test_board_mix.py`, which hold the lanes, the source dates across the new year and which of his decisions counts. It does not know whether an idea is any good. `tests/test_run_weekplan.py` holds the job that builds the plan. Run by hand: `python growth.py mix plan --week-of 2026-12-28 --ideas FILE --mocks FILE`, which lists the slots it cannot fill.
- **Judge.** Krish, on the board. content-engine's own judges pass the asset before it gets here.
- **Last result.** 23 December 2026: the ideas for 28 December had passed review, and no piece was selected in the six daily views checked ([NOW.md](../NOW.md)). 26 December 2026: from that week on, a plan waiting for his yes would have waited in silence. It now asks, and a missing plan says so (F141). `mix-plan.yml` builds a synthetic week end to end; no real package has reached it.
- **Raise it.** Take one week all the way through [`jobs/mix.md`](../jobs/mix.md), with fewer ideas and none unfinished. Then do the same the next week.
- **Stop when.** Four weeks running have an approved plan by Sunday. Do not add a lane before that.

### Written Substack Notes

- **Bar.** A plain-text opinion about something the reader can use, on Krish's own profile, at most four a day (raised from two, 11 November 2026). It starts a conversation and is never a pasted picture.
- **Good.** 4 November 2026: the written Note about who starts the work. It reached 208 people against a median of 4 for Notes, and no other post has had a sign-up traced to it ([the review](reviews/2026-11-16-what-works.md)).
- **Bad.** October and November 2026: six image posts copied into Notes. Median reach 4, and no sign-up traced to any of them.
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_social_new_channels.py` and `tests/test_copy_lint.py`: the right profile, one payload for one yes, and no word on the banned list. Nothing tests whether anyone would stop to read it.
- **Judge.** Krish approves each Note word for word. Substack counts the free subscriptions each one brought.
- **Last result.** Eight Notes went out between 5 October and 14 November 2026, six of them copied pictures. Only the Note above has a sign-up traced to it.
- **Raise it.** Post one written Note on each of six days, and compare them with six Threads posts on the same claims ([the design](REFERRAL-EVIDENCE.md#one-proposed-comparison-currently-inactive)). It costs Krish one approval a post.
- **Stop when.** Six Notes in a row bring no sign-up while another format does.

### The way to subscribe

- **Bar.** At U4 and U5 every post has one working link to the subscribe page that says which post it came from, or on Instagram and TikTok the profile line (Krish, 11 November 2026).
- **Good.** One contract, `specs/subscribe-route.json`, that the gate, the reader of the numbers and content-engine all follow.
- **Bad.** 2 to 11 November 2026: 58 posts went out with no way to subscribe, because drafts made by hand skipped the check.
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_subscribe_gate.py` and `tests/test_subscribe_route_spec.py`. The gate also refuses a Buffer call as it is made, and the release refuses again. Neither opens the page.
- **Judge.** Somebody signed out, on a phone, following the link from the post.
- **Last result.** 24 December 2026: 34 of the gate's 36 refusals fail a test when switched off one at a time. Losing either of the other two makes the gate stricter.
- **Raise it.** Correct the Instagram line first: it promises Brain Food "every Saturday" and none has been sent (`specs/keywords.json`, `engine/run/maker.py`). The words are Krish's to change. Then prove the counted link ([the ten-minute walk](SUBSCRIBE-ROUTE-TEST.md)) and ask him to turn it on: until then a sign-up is matched by the older tags.
- **Stop when.** A month of posts carries it and the page itself is the weaker half.

### The words

- **Bar.** No banned word, no "AI-generated" label, no name for Krish, no fact without its source, and it sounds like the account it is on ([who is speaking](ACCOUNT-VOICE.md)).
- **Good.** 26 October 2026: "Why is Disney eating the scraps of bankrupt Character.AI?", approved by Krish and kept in `tests/test_copy_lint.py` as words that must pass.
- **Bad.** 28 October 2026, Krish on the labels "Krish's read" and "illustrative": they "add no value to the content". Both are refused now.
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_copy_lint.py` and `tests/test_voice_check.py`. Two gaps. Control Center's voice check is asked for a post made from an approved idea, and not for a series post, a Threads post or a Note released on its own yes. When it cannot answer, the post still goes and is counted as `voice_check_unread`.
- **Judge.** Krish. The blind review inside the maker is a second call on the same words, so it is not independent ([step 6](MAKER.md)).
- **Last result.** 24 December 2026: both test files pass. How often the voice check went unread: read live, in the release reports in Control Center.
- **Raise it.** Ask the voice check in `slot` in `engine/run/autorelease.py`, as `derived` already does. Krish decides first whether an unanswered check should hold the post: if so, an outage at Control Center stops that day's posts.
- **Stop when.** Four weeks pass with no correction from Krish.

### Drafting and scheduling

- **Bar.** What goes out is exactly what Krish approved: the same words, files, account and day. His no before that stops it, and his no after it fails the run loudly. Nothing is scheduled more than 90 minutes ahead.
- **Good.** Since 27 October 2026 a change to anything Buffer would send, after his yes, holds the post (86b9f52).
- **Bad.** 30 October to 11 November 2026: the maker failed 13 runs in a row and drafted nothing, because the weekly plans had not reached Control Center whole.
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_concept_release.py`, `tests/test_run_autorelease.py`, `tests/test_run_maker.py` and `tests/test_run_release.py`. The same workflow then makes one pass through the engine with nothing sent. All of it is on stand-ins: none of it proves what Buffer does.
- **Judge.** Buffer's own copy of the post, read back after each change.
- **Last result.** 24 December 2026: each of the 64 refusals in the two release routes was switched off in turn, and a test failed all 64 times. The maker drafted nothing on every run sampled from 12 November to 19 December (f44241d).
- **Raise it.** One approved idea, one channel, followed from the board to the sent post. Write down each place a person had to step in.
- **Stop when.** Ten posts in a row go out unaided and match. Leave the code alone until then: a new gate is not what is missing.

### Video covers

- **Bar.** A video shows its designed cover in the feed, never its first frame (Krish, 15 November 2026).
- **Good.** The cover's place in the video is part of what is signed, so it cannot change after his yes.
- **Bad.** 14 November 2026: a reel went out showing its first frame, an AI scene (F133 in `invariants/failures.json`).
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_cover_gate.py`, which refuses a video with no recorded cover on every channel that needs one. It cannot see whether the cover is good.
- **Judge.** Krish, on the board, at the size of a phone grid.
- **Last result.** Known stop: until content-engine records the cover's place in the cut, every video for these channels holds as `video_cover_in_cut_gap` ([the boundary](ENGINE-BOUNDARY.md)).
- **Raise it.** Agree that one field with content-engine and send one real video through.
- **Stop when.** Ten videos show the right cover on the live grid.

### What a post earned

- **Bar.** Each post gets one verdict, judged by the sign-ups it brought in seven days (Krish, 12 November 2026). A gap in the evidence is "insufficient" and never zero. An experiment needs at least six comparable readings an arm.
- **Good.** 18 November 2026: the comment campaign was read, came out badly, and the advice was to stop ([the read](reviews/2026-11-18-comment-campaign-read.md)).
- **Bad.** From 17 October to 24 December 2026 a test required every experiment to stay "planned". Starting one would have failed the self-test and stopped every merge.
- **Check.** Blocks the merge: `python growth.py doctor --offline` refuses an experiment that could never be decided: no end, too few posts, a second one on the same channel, or a measure nothing here can read. `python growth.py --self-test` runs `tests/test_engine.py`, `tests/test_experiment_arms.py`, `tests/test_referral_evidence.py` and `tests/test_run_learn.py`. None of it makes anyone start one.
- **Judge.** Substack's own count of new subscribers. Google Analytics can only point at a post.
- **Last result.** 23 December 2026: insufficient evidence for all 52 posts. Posts in each judged week from 2 November: 20, 32, 37, 1, 0, 0 (`lists/mix-learn`).
- **Raise it.** Start `site-vs-substack-signup` in `experiments.json`, which Krish approved on 1 December 2026 ("Yes to all"). He starts it by changing the bio link, once a week for two weeks (`python growth.py experiment start` gives the links and records the dates), and it needs posts running so that people visit the profile. Then rewrite the two Instagram tests whose measure is a rate "per 1,000 views": nothing here can record one.
- **Stop when.** One experiment ends with works or fails. Build no more measuring before that.

### The weekly number

- **Bar.** One count of new organic subscribers for each finished week, read from Substack, with paid and unknown sources kept out (`invariants/sources.json`).
- **Good.** 12 November 2026: the week of 2 November read from Substack's own sources page, with its dates and its source (`lists/northstar-history.jsonl`).
- **Bad.** Until 22 December 2026 a finished week's reading was treated as out of date, so the number always read as unmeasured (a2439b1).
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_run_subscribers.py` and `tests/test_subscribers_block.py`. They prove the sums, on made-up readings.
- **Judge.** Substack's Growth sources page, read by a person signed in to it.
- **Last result.** Week of 14 December 2026: counted by Control Center from Substack's emails ([NOW.md](../NOW.md) has the number). The page itself was not read for that week.
- **Raise it.** Run [`jobs/subscribers.md`](../jobs/subscribers.md) for that week and compare the two counts. Whether the Monday job still runs on Krish's computer is unverified: ask him.
- **Stop when.** Four weeks agree between the page and the emails. Then trust the emails.

### Replies and comments

- **Bar.** One or two sentences that answer the actual post, in Krish's voice, that he would be glad to have written. A joke must land and must not be at the poster's expense.
- **Good.** 16 November 2026: 23 comments, each approved by Krish word for word, posted, and read back (`engines/records/engagement.jsonl`).
- **Bad.** The same 23, read two days later: 18 could be read, with three likes and no reply in all. Ten were under large news accounts and earned one like between them.
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_engines_engagement.py`: the right account, his yes on the exact words, no post counted without evidence. It cannot tell a good reply from a dull one.
- **Judge.** Krish, on each one. Then whether the person answers.
- **Last result.** 18 November 2026, above. No comment recorded since.
- **Raise it.** Drop the large news accounts. Write three replies on the Notes of people who write for the same readers, and count answers.
- **Stop when.** Ten more replies bring no answer. Give the time to written Notes.

### Outreach

- **Bar.** One named person, one thing they made and that we read in full, one useful offer, no chasing. Krish sends it himself.
- **Good.** 10 November 2026: one ask for a recommendation, to a newsletter writer whose post was read in full. It passed `python growth.py check` and the voice check.
- **Bad.** The same day three more drafts were held, because their sources had not been read in full.
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_engines_acquisition.py` and `tests/test_placement_notes.py`: evidence from the person's own page, one recipient, his yes on the exact draft. It cannot tell whether the offer is one they would want.
- **Judge.** The person's answer.
- **Last result.** 5 November 2026: one decline and no placement. No answer is recorded for the 10 November draft. `python growth.py engine lattice` gives the counts, and the Monday report carries them.
- **Raise it.** Get that one draft answered, yes or no, before writing another. Then write to people whose readers work in the creative industries.
- **Stop when.** Five sent and none answered. Change the offer then, not the wording.

### Being found by search and AI answers

- **Bar.** Each reader question Krish approved (15 December 2026) has a page of ours that an assistant could cite, and the newest Edition is never more than two days old. Proposed here; the two days are in the code.
- **Good.** 26 November 2026: the site passed all six of the checks in [the playbook](DISCOVERABILITY.md), read by hand.
- **Bad.** 27 November to 1 December 2026: the daily Edition stalled, and the weekly reading had no way to say so. It now flags an Edition more than two days old.
- **Check.** Blocks the merge: `python growth.py --self-test` runs `tests/test_run_discoverability.py` and `tests/test_ai_answers.py`, on saved pages. The live reading is `.github/workflows/discoverability.yml`, on Mondays.
- **Judge.** The search engines and assistants themselves.
- **Last result.** Read live, in Control Center: this repository is public, so its log carries no figure. Google's side is not served yet.
- **Raise it.** Krish lets Control Center's account read Search Console, which is free and read only. Then change one desk's title to match what people typed, and read it four weeks later.
- **Stop when.** Two title changes in a row move nothing.

## The loop

1. Read the one result that matters for the part: its last result above, then `invariants/failures.json` for what already went wrong there.
2. Change one thing. Work on a branch, and leave content-engine's side to content-engine.
3. Prove it. Put the old fault back and watch the check fail, then take it out.
4. Run the commands in [the validation guide](VALIDATION.md), write the closeout note, and update the entry here with the date.
5. When something got through, add the next F number to `invariants/failures.json` with the test that stops it. A row with no test says "open".

## Focus on

- **Starting and finishing one experiment.** Ten planned, none started (`experiments.json`).
- **Enough approved posts for a verdict to be possible.** 20, 32, 37, 1, 0 and 0 posts in the six judged weeks.
- **Written Notes.** The only format with a sign-up traced to it (`docs/reviews/2026-11-16-what-works.md`).
- **Asking.** None of the 139 posts read on 16 November 2026 asked anyone to subscribe (`docs/reviews/2026-11-16-fix-list.md`).

## Avoid

- **More posts to the same few people.** Posts a week went from 20 to 50 while interactions a post fell from about four to about one (`docs/reviews/2026-11-16-fix-list.md`).
- **Paying for reach before the page converts.** The boosts of October and November 2026 bought views and no sign-up (the same review).
- **Making anything here.** Carousels and memes were built here for weeks, then 111 files went in one change on 26 November 2026 (8d9b802).
- **Dated predictions and scores.** Krish, 17 November 2026: "it felt quite tacky and gimmicky." Dropped in 9404d60.
- **Another guard before another post.** The release code has 64 tested refusals, and in December it had no approved post to schedule (f44241d).

## Misses that became checks

The full register is `invariants/failures.json`. These are the ones to know.

| Date | What got through | What stops it now |
|---|---|---|
| 2 to 11 November 2026 | 58 posts with no way to subscribe | `tests/test_subscribe_gate.py` |
| 14 November 2026 | A reel showing its first frame | `tests/test_cover_gate.py` (F133) |
| 14 December 2026 | The Sunday learning passed green on a week with no posts | The last step of `.github/workflows/learn.yml` fails the run (F134) |
| 22 December 2026 | A merge could have gone past a red check with another name | `tests/test_stray_guard.py` (F135) |
| 22 December 2026 | A file content-engine copies was changed and nobody was told | `tests/test_vendored_copies.py` (F137) |
| 24 December 2026 | A test forbade starting any experiment | `tests/test_engine.py` (F139) |
| 24 December 2026 | Documents gave volumes and times the code no longer used | `tests/test_current_documents.py` (F140) |
| 26 December 2026 | The weekly reminders ended with the week of 21 December | `tests/test_run_maker.py` (F141) |
| 24 December 2026 | A Note or series post is released without the voice check | No check yet |
| 24 December 2026 | The Instagram line promises a Saturday email that has never been sent | No check yet |

## Open

- **The Saturday email's Substack step.** [`jobs/edition.md`](../jobs/edition.md) is written and nothing runs it: `lanes.json` has it off until Krish turns it on. His move.
- **Does a stranger who sees a post subscribe?** Never measured with a person. Growth.
- **The two decisions above on words**: the Saturday line, and whether an unanswered voice check holds a post. Krish.
- **Which computer jobs still run.** Nine were kept until 15 November 2026, and no check is recorded since. Krish, on his computer ([the lanes](LANES.md)).
- **A judge of the finished draft who did not make it.** The blind reader is a card and a command (`crew/send-test/card.md`), and no reading of it is recorded here. Growth.
- **`ig-profile-follow-reason`** in `experiments.json` still sells Monday, Wednesday and Friday, which [the rebrand](V5-REBRAND.md) dropped. Rewrite it before it starts. Growth, then Krish.
