# Job: the market watch

**On, by Krish's word of 26 December 2026.** It runs on Fridays at 09:00 New York, on the
worker only (`automations.json`, `runs_on` `worker`). It has run only once a run reports
back: this file does not show that the worker's task exists.

Once a week, Codex on the worker looks at what other AI and creative-industry
publications posted and what readers answered. It leaves a dated note that the
week's plan can use. The old conversation radar (`jobs/radar.md`) did this in
passing, and has not been checked since it lapsed in November.

**North Star part it moves:** none by itself. It gives the week's plan better ideas.

Codex runs it as the `agent` user, in the worker's signed-in Chromium
(`BROWSER.md`, "The worker's Chromium"). It opens its own tab and closes it when done.

## What it may do

Read public pages. It never likes, follows, comments, replies, posts, subscribes or
pays. It drafts no reply: social engagement is the Engagement engine's
(`jobs/engagement.md`). It reads no private group and no one's direct messages.

## Steps

1. Read `docs/CHANNEL-TASKS.md` (trend-scan and idea-bank) and the last note.
2. Look at up to ten publications or accounts on the partner lists, at their posts
   from the last seven days. Skip any page that blocks the browser and say so.
3. For each of Instagram, TikTok, YouTube and Substack Notes, write down up to three
   formats that did clearly better than that account's own usual posts. Give the
   link, the date, the count as shown and the usual count beside it. A count the page
   does not show is "not shown", never a guess.
4. Write up to five questions readers asked in public replies, in their words, with
   the link. Leave out names. These can become answer pieces (`jobs/answer.md`).
5. Write up to five ideas for next week. Each names the finding it rests on and one of
   our published pieces it could come from. An idea that rests on a trend alone is
   left out.
6. Save it as `.scratch/market-watch/<the Monday>.md`. That folder is never committed:
   this repository is public. No rival is named in a committed file, a report or a log.
7. Finish with one line: how many findings, questions and ideas there were. The session
   that plans the week (`jobs/mix.md`) reads the note on the worker and may use its ideas.

It has one hour. If nothing clearly beat the usual, it says so and stops.

## Creating it, and stopping it

A cloud session cannot reach the worker. Krish pastes this into a Claude session on the
laptop, once this file is on `main`:

> Set up the weekly market watch on the worker, from `jobs/market-watch.md` in
> `krishanraja/growth-makeyourmindup`. Work over `ssh worker`, as the `agent` user.
>
> 1. Look only, and change nothing. Is Codex there signed in? Can it run with nobody
>    present? How do weekly jobs on that machine start today? In the worker's Chromium,
>    can it open a public page on Instagram, on YouTube and on Substack?
> 2. If every answer is good, pull the latest `main` in `~agent/work/growth-makeyourmindup`,
>    without discarding any change you find there. Create only "Growth: market watch",
>    with the schedule, New York time zone and prompt in `automations.json`, in the way
>    that machine already starts weekly jobs. Never make a second one. Read it back, tell
>    me its name and next run, and stop. Do not run it now.
> 3. If any answer is not good, or no weekly job runs there yet, create nothing. Tell me
>    in one plain sentence which part failed.
>
> Never print a key, and never post, send, sign in or pay.

After two runs, stop it if no idea from it reached the week's plan.
