# Browser access: inspect and make only authorised audit repairs

**Current (13 November 2026).** Krish's personal LinkedIn is
growth-mindmake's, posts and replies alike (Ruling, Krish, 2026-11-13;
`AGENTS.md`, "Krish's personal LinkedIn is growth-mindmake's"): this engine
only reads it, and never types, prefills or prepares anything there. Every
LinkedIn preparation permission below is growth-mindmake's now, not this
engine's.

**25 November 2026.** The weekly edition's Substack step is Codex's, on the
worker (Ruling, Krish, 2026-11-25; `docs/PUBLISHING-AUTHORITY.md`, 25
November). Under `jobs/edition.md` only, and only while Krish has it switched
on, Codex may type the edition package's own words into one Substack draft
(edition one's is draft 226648035), send Substack's test email to the
publication owner, and schedule that one post with "Schedule time to email and
publish" after his Approve for send bound to the package's sha256, and only
once Krish has said the Substack branding is finished (Krish, 26 Nov 2026: "send nothing until all
this is done"; `docs/V5-REBRAND.md`, section 5). It never publishes now, never
edits a sent post, uploads nothing (the email's pictures are Krish's to place)
and never touches Buffer. Every other line below stands.

**5 November 2026.** In a Codex session Krish is driving, one
outreach send (Acquisition) or one comment or reply (Engagement) may be
submitted in this browser or through a connector, only after he approves
that exact payload in that session, immediately before it goes
(`AGENTS.md`, "Outreach for Make Your Mind Up"; `engines/acquisition.json`,
`engines/engagement.json`). Scheduled jobs and sessions he is not driving
stay under "The line you never cross" below. The open conflict over
LinkedIn draft tabs (the 5 November review against the 2026-10-24 ruling
below) is no longer this engine's: LinkedIn went to growth-mindmake on
13 November. Buffer's TikTok short-video route is held
(`social/tools/buffer.json`); the native TikTok uploader is the alternative
under the applicable approval.

The later 26 October ruling in docs/PUBLISHING-AUTHORITY.md also permits
scheduling/publishing already approved branded content at Growth's cadence.
LinkedIn remains unscheduled drafts for Krish's manual final click. Approved X and TikTok content has the same delegated cadence as branded Instagram; personal voice still applies.
27 October 2026 (`CHANGES.md`; `docs/plans/2026-10-27-engine-architecture.md`): Threads and Substack Notes join X and TikTok's delegated cadence through the go-live step (Buffer); the never-cross list below still governs the browser.
That specific exception supersedes the older blanket draft-only clauses below;
all other browser, spending, account and engagement boundaries still apply.

Krish runs this engine with a browser that is signed in to his channels. That
lets a job read what only he can see: dashboards, his own feed, sources of
subscribers. Most jobs remain read-only. The explicit 2026-10-21 weekly
audit ruling in AGENTS.md permits a narrow exception: edit existing post
titles, captions, descriptions and links, fix broken profile links and
align subscription links. Follow jobs/channel-audit.md and its local guards.
Verify owner, exact before/after and persisted saved-page readback.
Creative replacement, re-upload, bios, positioning and pins need approval.

## The worker's Chromium, through Codex on the worker (Ruling, Krish, 2026-11-16)

Krish: "because my machine's codex app is using a different set of social accounts (heartside), all Makeyourmindup
activity will be run on my VPS worker - which has codex access as well as is signed in to chromium on all the right
accounts", then "the whole point of this set up is that YOU manage the codex session and I manage you here". So every
Make Your Mind Up browser task runs in the worker's Chromium container (`ssh worker`, container `chromium`, profile in
the `chromium` volume), driven by Codex as the `agent` user through its `chrome-devtools` MCP server
(`chrome-devtools-mcp@1.12.0`, DevTools on the worker's loopback `127.0.0.1:9222` only, forwarded inside the
container by `/opt/worker-chromium/cdp/cdp-forward.py`). A Claude session starts that Codex with
`scripts/codex_thread.mjs` in `~agent/work/growth-makeyourmindup`, over SSH, names the session to Krish, and checks
what Codex reports. The Codex app on Krish's PC and its in-app browser belong to Heartside and are never used for
Make Your Mind Up. Every other line of this file still binds; where the section below says "the Codex in-app
browser beside this chat", read "the worker's Chromium".

Tabs (Krish, 2026-11-19: "close down the rest of the tabs so you don't waste all the compute. But you don't also close
down tabs you need"): keep one tab per signed-in account the engine reads (Instagram, Meta Ad Center, Substack
dashboard, Substack reader, TikTok Studio, TikTok Ads, YouTube Studio, X, Threads, the Drive asset folder), close
everything else, and every Codex brief opens its own tab and closes it when done. Closing a tab never signs an
account out: the logins live in the Chromium profile.

## Codex browser only (Ruling, Krish, 2026-10-24)

Use the Codex in-app browser beside this chat, reusing its signed-in tabs.
This applies to Buffer as well as the social audit. Do not use Chrome or
another external browser as a fallback, even if it has an existing login.
Skyvern is excluded from this task: no session listing, connection checks,
cloud browser, workflow, profile export or fallback through that provider.
Never infer that these accounts are signed out from another browser.
Do not export cookies or credentials. Do not open Stripe.
Do not use native desktop apps, OS-wide file dialogs or PC takeover for this
work. Use the connector or the documented in-app browser upload route.
LinkedIn is drafts and recommendations only, including during an audit:
no live post/profile edits and no submitted engagement.

If session-level tool instructions force the excluded provider, record an
instruction-routing hold. Do not call it an account-login failure, silently
switch providers, or claim browser access is restored. The Codex browser
must be available through an allowed tool before live work resumes.

Krish also authorises preparing a suggested comment in the actual LinkedIn
comment box for him to review and post himself. Verify the account, exact
post and parent comment first. Preserve any existing human draft and do not
press Enter, Comment, Reply, Post or any shortcut that submits. Load one
candidate at a time when handing it over; never leave multiple stale drafts.
If safe prefill is unavailable, show the exact copy beside the open post.
This exception permits draft preparation only, never automatic engagement.
Since 13 November 2026 it is growth-mindmake's, not this engine's (Ruling,
Krish, 2026-11-13): this engine prepares no LinkedIn comment at all.

## Buffer draft operations (Ruling, Krish, 2026-10-26)

For the approved carousel experiment and the daily draft-preparation job,
upload accepted media and prepare/update unscheduled Buffer drafts for the
verified scoped accounts. Record account identity, before state, exact copy,
asset hashes/order, alt text and intended metadata before saving. Use
saveToDraft=true with no due time through the connector, or the actual Save
Draft control in Codex. This is draft authority, not scheduling/publication
authority. Reopen the saved draft and independently read back native state.
Save only to the Buffer channel whose channelId is this engine's pinned entry
in `engine/buffer_channels.py`: the package names it as `buffer_channel_id`,
and `social preflight` refuses any other id, including the fulltime.fm,
Heartside and both yourdoghasnotes channels in the same organisation.

Tool mechanics and dated failure recovery live in social/guides/buffer.md;
capability status lives in social/tools/buffer.json. Start from the selected
channel/format route in social/README.md. Those records do not widen this
authority. Never infer document support from image uploads, operate an
unowned desktop dialog, or retry an uncertain save without readback.

## The line you never cross

In a signed-in browser you may open pages, scroll, search, sort and filter,
open analytics, and copy text out. Outside scoped existing-field audit edits,
the explicit Buffer draft authority, LinkedIn preparation and the approved
send or comment in a session Krish is driving (top of this file), you may **never**:

- type into a post, comment, reply, message, note or chat box, except the
  explicitly authorised LinkedIn comment preparation above (growth-mindmake's
  since 13 November 2026, never this engine's);
- press Post, Publish, Send, Reply, Like, Repost, Restack, Follow, Connect,
  Subscribe, Join, Save, Schedule, Boost, Promote or Pay;
- change a setting, a profile, a bio, a link, a welcome page, an email, a
  recommendation, a referral programme or a price;
- accept or decline anything (invitations, cookies beyond what is needed to
  read, terms), or sign in to an account Krish is not already signed in to.

If a page shows a pop-up that needs one of these, close it or leave the page.
If a task seems to need one, write it as a draft in the pack, with exactly
where to click, for Krish to do.

An existing post editor's Save/Publish button can be used only when it saves
solely the authorised field without a new post or visibility change. Do not
mistake an edit flow for authority to publish new content. Other fields in
the same editor must remain unchanged. Missing edit support means hold;
never delete and repost as a workaround.

If a channel shows you signed out, don't sign in. Note "signed out of
<channel>" in the pack's headline and carry on with the public page.

## Where to read, channel by channel

| Channel | Signed-in pages to read | What to take |
|---|---|---|
| Substack | https://home.makeyourmindup.ai/publish/stats (Dashboard, Subscribers, Traffic) | Total, free and paid subscribers; new and lost this day or week; subscribers by source (Recommendations, app, direct, each referrer); views and opens per post |
| YouTube | https://studio.youtube.com (Analytics: Overview, Content, Audience) | Subscribers; views and subscribers gained per video and Short; click-through and average view time per video |
| Instagram | Professional dashboard / Insights for makeyourmind.up | Followers; reach per Reel; shares, saves and sends; profile visits; link taps |
| TikTok | TikTok Studio, Analytics for @therealkrisho | Followers; views per post; average watch time; profile views |
| X | https://x.com/i/account_analytics (or the analytics on each post) | Followers; impressions and profile visits per post; link clicks |
| LinkedIn | Krish's profile analytics and each post's analytics | Followers; impressions per post; profile views; who engaged (job titles) |
| Spotify | https://creators.spotify.com (once the show exists) | Followers; plays; starts; where listeners found it |

For finding conversations (the radar): his LinkedIn feed and search, X
search and lists, Substack's reader feed, YouTube's search. The same rules
apply: read, never act. Since 13 November 2026 LinkedIn is read for trends
and evidence only: a conversation found there is never drafted for here,
because his LinkedIn replies are growth-mindmake's.

## If no signed-in browser is available

Use the public pages (`jobs/numbers.md` lists them) and say in the pack's
headline that the dashboards were not available. Never fill a gap with an
estimate.
