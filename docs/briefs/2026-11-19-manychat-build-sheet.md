# ManyChat build sheet: the keyword-DM test (19 Nov 2026)

For `docs/plans/2026-11-13-keyword-dm-test.md`, step 4 of its "Setup", and `docs/GET-GOING.md` Step 0.4. Krish asked on
19 Nov 2026 to "get moving" on it. This sheet is what Codex builds in ManyChat's own builder in the worker's Chromium,
or what Krish builds by hand from it. Nothing here goes live on its own: each automation is switched on only with its
Reel's approved go-live, and the trial's paid plan is his yes on the exact amount (`wall: spend`).

## Before building (each a read, or his click)

Read on 19 Nov 2026: items 1 and 3 hold in workspace `makeyourmindup.ai` (Instagram @makeyourmind.up connected; trial to
27 Nov, then $348 a year plus overages). Krish: "only use makeyourmindup.ai account, NOT the other one" (the other is
`Makeyourmind/up`). Item 2 could not be seen on desktop.

1. ManyChat workspace for @makeyourmind.up exists and Instagram is connected **as makeyourmind.up**. Connecting it is an
   account permission change: his click.
2. Instagram, Settings > Messages and story replies > Message controls > Connected tools: "Allow access to messages" on.
   A setting change: his click.
3. The plan in use allows an Instagram comment keyword trigger. The trial's end date and the following plan's monthly
   price are read and put on his list before the trial ends.

## One automation per keyword-arm Reel

Changed on 9 Dec 2026 to the plan Krish approved on 8 Dec 2026 (M1): **one private reply carrying both links**, the counted
`/go` exit and no email ask. Meta reportedly lets a comment trigger send one private reply until the person replies or
taps, so a second message would not reach most commenters; confirm this in the proof.

| Field | Value |
|---|---|
| Workspace | `makeyourmindup.ai` only, never `Makeyourmind/up` (Krish, 19 Nov) |
| Name | `BRIEF <piece id> <Reel date YYYY-MM-DD>` |
| Trigger | Instagram: user comments on a post or Reel. **Specific post: this Reel only**, attached after Buffer publishes it. "Next post" only when the keyword Reel is the next Instagram item in the Buffer queue; "any post" never |
| Keyword | Comment contains `BRIEF` (any case). No other keyword |
| Public comment reply | **Off** |
| The one message (DM, from @makeyourmind.up) | `Here are the three things to do tomorrow, from this week's piece: {ARTICLE_LINK}` then a blank line, then `Want Brain Food every Saturday? It's free: {SUBSCRIBE_LINK}` |
| Actions | Add tag `door-read`; set custom field `piece_id`. Create the tag and the field once |
| Follow-ups, sequences, delays, a second message, buttons asking for email, tags that start other flows | **None** |
| Status | Draft until the proof below passes; then Active on that one Reel |

The first line is the one Krish approved on 1 Dec. The second line is the link-only version and **waits on his yes**. If
the proof shows ManyChat will not send a link-only private reply on Instagram, the fallback opener (also his yes) is
`Want this week's three things? Tap below and we'll send them.` with one quick-reply button, `Send them`, and the
approved message follows the tap.

## The links

Both come from `growth.py link dm <piece id> --article <the piece's https address on makeyourmindup.ai> --day <the
Reel's New York day>` (read only; `engine/route.py dm_links`). It prints:

- `{SUBSCRIBE_LINK}`: `https://makeyourmindup.ai/go/subscribe?from=ig&src=dmb-<MMDD>&utm_content=<piece id>-dmb-<MMDD>`,
  the counted `/go` exit, so the cover counter counts `go:subscribe` and the sign-up at `from=ig`, `src=dmb-<MMDD>`, and
  GA4 credits the DM by its `utm_content`.
- `{ARTICLE_LINK}`: the piece's own address on makeyourmindup.ai with `?from=ig&src=dmb-<MMDD>`.

The src rule: `dmb-` and the Reel's New York month and day (`dmf-` for a Facebook Reel, only inside the Facebook
trial, M3), at most 32 characters as the counter takes it. Never `home.makeyourmindup.ai/subscribe` and never an ad hoc
UTM in a DM. Never one shared link across Reels: an older Reel's commenters never get a newer piece.

**Not live yet.** Until `intensity.json` conversion `counted_route_live` is on, the verb prints the links and says
not to use them yet. makeyourmindup's `/go` exit has carried `utm_content` through since 17 December 2026 (its #121), so
what is left is Krish's switch. Nothing goes into a ManyChat message before then.

The keyword-arm caption ends with the approved line "Want the three things to do about this tomorrow? Comment BRIEF and
we'll send them to you." in place of the profile line. Bio-arm Reels keep the profile line (`specs/keywords.json`).

## The arming rule

A Buffer-scheduled Reel has no Instagram post id until it publishes. When the release receipt shows a keyword Reel
sent, the engine report carries the step "Arm BRIEF on Instagram post {id}, published {time}"
(`engine/run/measure.py arm_steps`, first in the measure report's next steps; autorelease only counts it). A session or Krish then attaches the automation to that post and switches it
Active, and adds the post's row to `specs/keywords.json` `armed_posts` (its src, utm_content, the sha256 of the DM
words, the automation's name, status, Buffer id and the day it was armed). `armed` on the keyword itself turns true
only once the proof has passed. Nothing is armed before Brain Food has sent on 12 Dec and Buffer is posting keyword
Reels again.

## Parked: the email in the DM (M4)

The 1 Dec line "Want Brain Food on Saturday? Reply with your email." is **not used**. Asking for an email in a DM opens
only when all four hold: 20 or more BRIEF commenters in the ledger; the cover route answers ManyChat with HTTP 200 and
`{ok:false, fallback}` on a refusal (or ManyChat's request-failure path sends the static counted link); the privacy page
says truthfully that an email typed in a DM stays in the Instagram thread and ManyChat's history; and Krish rules that a
reply typed in the same conversation is part of the one keyword reply. Never ManyChat's system Email field, its email or
SMS lists, broadcasts or sequences: Substack is the one list.

## Proof before day one

Comment `BRIEF` on the first keyword Reel from Krish's own account; read the DM back word for word, open both links, and
check that the cover counter's `go:subscribe` at `from=ig src=dmb-<MMDD>` rose by 1. Record it in `.scratch/ig/` and
tick Step 0.4 only then. The two-week clock starts the Monday after.

## The arms ledger (one row per armed post)

Kept by the measure job (`engine/run/measure.py keyword_ledger`, in the ignored `.scratch/measure/keyword-ledger.json`),
one row per row of `specs/keywords.json` `armed_posts`: views and comments from Buffer, `go:subscribe` (opened Brain
Food), `signup` (a request Substack accepted, not yet a subscriber) and article visits from the cover counter at `from` and `src`, read through Control Center,
GA4 sessions and sign-ups on the DM's `utm_content`, and ManyChat's runs, sent and clicks, read by a person in
ManyChat's own automation stats each Friday. Every cell is a dated reading or unknown with why, never zero for a reading
nobody took. The report carries one counts-only line a post: "BRIEF on <piece>: <views> views, <comments> asked,
<arrivals> opened Brain Food, <signups> sign-up requests accepted. Unknown: <field> (<why>)." The cover counter reaches this engine only
once Control Center serves it in the directive (`features.site_counts`); until then those cells say so.
