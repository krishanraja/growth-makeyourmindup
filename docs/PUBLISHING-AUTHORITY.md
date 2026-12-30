# Publishing authority

## Current channel rules

Check the [signed settings](../engine/buffer_channels.py) for the exact account, action and New York day.
Decision 20 took effect on 10 December 2026. Its limits apply even if the planner produced a slot,
a capability check passed or the board shows an approval. Read access to past posts continues.

| Channel | What Growth can do through Buffer |
|---|---|
| Instagram and YouTube | Use only the approved placement after the applicable mix or per-post checks, including format and account. |
| X | Save an unscheduled draft for Krish to approve in Buffer. The plan allows seven weekly slots. Growth cannot schedule it. |
| TikTok | No writes, including drafts and carousels. Krish handles native uploads. |
| Facebook | The trial includes 27 December 2026. From 28 December both drafts and scheduling are blocked unless Krish extends it. An Instagram approval cannot extend it. |
| Threads and Substack Notes | Each needs its own signed payload. Neither inherits a mix approval. Threads takes one post a day; Notes take up to four, raised from two on 11 November 2026 (`engine/social.py`). |
| Personal LinkedIn | Outside this engine. Growth Mindmake owns the channel. |

A channel listed as allowed in a Control Center report can be **draft only**. The list includes X because
the [report](../engine/buffer_channels.py) checks draft eligibility. Recheck the intended write with
`write_errors`. Keep missing placements visible. Never switch accounts or substitute another channel.

## Which decision applies

- Only Krish selects ideas in Control Center. An editorial check, a selected idea and a finished package
  are separate steps. Content Engine supplies the approved files, captions, titles and covers.
- For a derived post, match the current plan and [board decision](CONCEPT-MANIFEST.md#on-github-actions).
  An individual option can move days. Read its current day and apply the channel rules above.
  The independent [`week_schedule` switch](../engine/run/autorelease.py) remains off. Signing
  the channel limits left it off.
- A series post needs its own Control Center go-live. A piece on the web or in the app does not trigger
  a list email. Brain Food requires [edition readiness](../jobs/edition.md) and Krish’s approval for
  the exact package. Check [the live publication signal](REFERRAL-EVIDENCE.md#is-a-saturday-promise-supportable)
  before promising a send date.
- Claude owns Buffer scheduling. Codex handles the authorised weekly edition step on the worker.
  Outreach and social engagement remain Krish’s actions on the exact payload he approves.

The [channel tests](../tests/test_buffer_channels.py) cover the signed rules. Some release tests explicitly
simulate the earlier unsigned state to isolate the mechanics. Their example writes confer no permission.

## Historical rulings

The dated records below preserve the earlier decisions. Apply later restrictions first, including the
current channel rules above, whenever an earlier example describes broader access.

## Approved content: delegated packaging and cadence

After Krish has seen and approved the content, Growth may choose faithful
platform packaging and schedule/publish to the verified makeyourmindup
Instagram, Facebook and YouTube accounts, and Krish's scoped X and TikTok.
Aim for one useful daily post per channel where an approved native edition
exists. Substack retains its approved editorial rhythm. Record missing
supply/capability; never fill a slot with unapproved creative or duplicates.
New creative, claims or meaning-changing replacements require approval.

X and TikTok remain personal identities for voice and reputation. Their
explicit cadence permission does not turn them into publication accounts.
Read ACCOUNT-VOICE.md. LinkedIn is the separate human-final-publication route.

Record creative approval, ordered immutable assets, exact account/payload,
standing permission, time, attempt budget and independent native readback.
Scheduling proves only a scheduled post. Actual publication needs the native
URL/content/account and a dated readback. Preserve uncertain outcomes.

## LinkedIn and unscoped personal identities

Superseded for this engine on 13 November 2026 (below): LinkedIn is
growth-mindmake's, and this engine prepares nothing there. The lines that
follow still describe the wall growth-mindmake works inside.

Krish's LinkedIn is unscheduled drafts only. Never queue, schedule, publish,
submit comments, like, follow or message. He reviews and makes the final click.
Do not edit live LinkedIn posts or profile fields. This latest boundary also
applies to the older existing-field audit permission.
There is no daily LinkedIn quota. Its confirmed North Star is trusted
commercial-AI judgment and relevant professional relationships first; reach
and publication subscribers are secondary. Other personal identities, such as
Threads, are not in scope merely because Buffer connects them.

## Meta coordination and Stories

Treat branded Instagram and Facebook as paired distribution of an approved
package, with channel-specific packaging and matched timing. Verify both
outputs independently and deduplicate against native cross-sharing. Do not
claim automatic cross-sharing is enabled unless actually verified.
Plan Stories as a native continuation: hook, useful proof, practical action,
and a real route to the full piece/feed. Native 9:16 editions come from
Content Engine and require creative approval. Test actual Story capabilities;
never draw fake interactive controls or invent poll/link-sticker support.

## Public copy and production ownership

Never add illustration-generation boilerplate to public art, captions or
descriptions. Keep source/provenance privately and use appropriate native
platform metadata where supported. This rule does not remove factual limits
needed to understand a test. Content Engine owns all production standards;
Growth owns amplification ideas, channel best practice, delivery and learning.

No spending, new connections, deletion, engagement submission or live paid-offer
change follows from this publishing permission. Existing audit authority is
separate. Never Stripe, Skyvern, external Chrome or cookie export.

## Structured enforcement

Channel profiles separate account_context (voice) from publication_mode
(authority). X/TikTok alone have approved_content_cadence; branded accounts
have approved_brand_content; LinkedIn has human_publish_only. Inventory
rejects any other personal publishing expansion. Preflight holds LinkedIn
publication, verifies package hashes, rejects public illustration boilerplate
and always requires live identity/schema/authority checks. Offline validation
never authenticates approval or performs an external action.

## 27 October 2026: Notes, Threads and express posts

Rulings: Krish, 27 October 2026 (`CHANGES.md`). They add to the 26 October
rulings above; everything else above stands.

- Substack Notes and Threads are added. Notes post as the publication under
  approved brand content, at the cadence he signs. Threads has delegated cadence
  for approved content, like X and TikTok, and keeps Krish's personal voice;
  read ACCOUNT-VOICE.md. It stays a personal identity, not a publication.
- The line above that other personal identities, "such as Threads, are not
  in scope merely because Buffer connects them", is superseded for Threads
  only. It still holds for every other personal identity. The structured
  enforcement line "X/TikTok alone have approved_content_cadence" now reads
  as X, TikTok and Threads.
- LinkedIn is unchanged: unscheduled drafts, and his final click.
- Signed exact payloads post autonomously only through the go-live step
  (AGENTS.md, Autonomy), with the readback rules above.
- Ad-hoc meme ideas are built by content-engine, shown to him, then queued and
  posted only on his approval of the exact payload.
- Substack articles keep their approved editorial rhythm; no daily target.
- No spending, new connections (including connecting Substack in Buffer),
  new automation or engagement submission follows from these rulings.
  Those stay his decisions at the time.

Correction, 27 October 2026 (later the same day). Substack Notes post from a
person's profile, not the publication. Krish connected Substack in Buffer as
the profile named Krish, the publication owner, whose handle is mindmakerlive
(lesson `substack-notes-identity`). Notes therefore keep his personal voice
and take the same delegated cadence as X, TikTok and Threads, at up to two a
day as signed. The bullet above saying Notes "post as the publication under
approved brand content" is superseded by this paragraph. Renaming the
retired mindmakerlive handle is a profile change held for him.

## 28 October 2026: approve each day on Monday

Rulings: Krish, 28 October 2026 (`CHANGES.md`), from the plan he approved
that day. They add to the rulings above; everything above stands unless a
line here says otherwise.

- **Go-live is "Approve each day Monday".** Approving a day on the Monday
  final board authorises scheduling exactly that day's posts, nothing more.
  Each approved post reaches this engine as a Control Center go-live
  decision bound to its payload sha256, its Buffer channel and its slot,
  read in the engine's own run (AGENTS.md, Autonomy). Growth schedules it,
  reads it back from Buffer and checks the sha. He can pull any post until
  its slot, and a pulled post is never scheduled again without a new
  approval. Reading one decision per post, and the pull, are Wave 2 work
  (plan W5); until they land, release reads the signed `decision.json` as
  `docs/RUN.md` says, and nothing in this repository pulls a scheduled post.
- **Routes all go through Buffer:** "buffer is connected to youtube and
  substack". That covers Instagram Reels and carousels, TikTok, X, YouTube
  Shorts and long-form, and Substack. Each route's first real post is a
  capability check he approves on that Monday; until a route has passed
  it, the route holds. Release enforces this: on a route that
  `social/tools/buffer.json` does not show as verified and fresh, it
  schedules only the run's earliest approved post, marked
  `capability_check`, and holds the rest as `route_not_verified`. A check
  already released in any run's ledger is the route's one check, so a later
  run holds that route as `route_capability_check_pending` rather than
  sending a second one. When that
  post's live readback passes, a reviewed change records the route there as
  verified, with the date and the tested operation, and the rest release.
  If Buffer's Substack channel carries only Notes (it
  is his personal profile today), the article falls back to a saved draft
  with a deep link, and he clicks publish. Release does not post articles
  or YouTube today: YouTube waits on a signed title and category in the
  slot, and both routes wait on their capability checks.
- **LinkedIn stays click-only.** Unchanged: unscheduled drafts and his
  final click.
- **Only this engine's eight Buffer channels** (seven since 13 November,
  when LinkedIn's left: below). The Buffer organisation is
  shared with other ventures. Release acts only on a channel whose
  service, name and channelId all match its pinned entry, and refuses the
  fulltime.fm TikTok, the Heartside Facebook Page and both yourdoghasnotes
  channels by id, wherever they appear (`engine/run/release.py`).
- **Copy.** Every post's words pass content-engine's copy lint before
  release: "don't add stupid eyebrow text and asterisks and "generated by
  AI" and "Krish's take" verbal diahorrea like you tend to. This needs to
  feel like a world class media channel". A post that hits it is held.
- **The off-day lane.** Tuesday, Thursday, Saturday and Sunday posts on the
  makeyourmindup Instagram, TikTok and YouTube Shorts are Growth's
  (`docs/ENGINE-BOUNDARY.md`). Each is approved with one press, on the
  Sunday ideas board or as a mid-week green light. That press writes a
  go-live decision bound to the payload sha256; Growth puts the post in the
  next free off-day slot on each chosen channel, never on Monday,
  Wednesday or Friday and never over a daily cap, and reads it back.
  **Superseded on the weekdays, 29 October 2026.** Asked which of his two
  rulings wins (this off-day lane, or the flood ruling's every-day mix), Krish
  chose "Mix wins: every day". The meme, positive news and level-up lanes run
  every day; a top-up goes in the next free filler slot of the week's mix,
  never the Monday, Wednesday or Friday series slot and never over the lower
  daily cap (`engine/offday.py`, R118).
- **Engagement stays prepared only.** The daily queue is drafted here and
  he submits every reply himself; following and liking stay his.

No spending, new connection, automation or account-setting change follows
from these rulings. The Buffer plan (due 31 October) is his decision.

## 29 October 2026: approve the idea and the mock

Ruling (Krish, 2026-10-29): approval moves to the idea and the mock on
Instagram, YouTube, TikTok and X, three or four posts a day each (`CHANGES.md`;
`docs/MIX.md`). "I just need to be in control of the idea and the mocks and
then I'm happy to let you let that engine just go for gold." It adds to the
rulings above; everything above stands unless a line here says otherwise.

- **The concept is what he approves.** A concept is one idea, its one claim
  and its mock files, bound by `concept_sha256`. He approves each concept
  once, in the week's mix plan proposal (stage plan, behind strategy), whose
  exact payload lists every concept hash. That yes is to reach release as
  decision.json `concepts`, written only from the readback of his decision,
  bound by the spec signature's `concepts_digest` and `concept_proposal_id`
  (`engine/run/decision.py`, fields in `docs/CONCEPT-MANIFEST.md`).
- **It authorises every post made from it.** On those four channels the
  engine drafts (from content-engine's assets and captions), schedules and
  publishes each post derived from an approved concept with no per-post approval, through `growth.py run release`, the
  Buffer channel lock and every check above (copy lint, share asks, the
  ecosystem route, route capability checks, the creative bar). For these
  posts this supersedes "Approve each day Monday" and "New creative ...
  require approval" above: the approved mock is the creative.
- **A post that departs from its mock is held, never published.** It must be
  one of the concept's approved placements, carry only its mock files (a
  re-render is a new hash and a new approval) and carry its claim word for
  word. Release holds anything else as `departs_from_approved_mock`.
- **His no stops it.** A decline of the mix plan, on any digest, approves
  nothing and is read before anything else about the plan; a concept he
  deletes or changes in his amended payload is stopped; any other line he
  changes approves nothing until a plan carrying his change is approved; a concept he purges
  later (`stopped_concepts`), or a stop on the mix plan in the loop's go-live
  ledger, holds every post made from it, including any signed one by one.
- **Each post still clears the bar and the cap.** With no signature of his
  on each post, release holds one with no passing review at its own payload,
  one past the lower of its channel's live cap and the cap the plan states
  (four a day) across every run, and every concept post while a decline is
  unmatched to its plan; the loop records stops and unmatched declines in
  the go-live ledger each run.
- **The mix plan is the go-live for its concepts.** The loop's own run
  writes his decision into `decision.json` (R104). With no go-live for the
  week the decision is concept-only, and only posts made from an approved
  concept can release; any other post still needs the week's go-live.
  Every loop run checks the approval again and fails closed: a plan file
  that no longer rebuilds, a yes on another plan digest or an unmatched
  decline leaves no concept approved (`concept_hold`).
  Built and wired, not yet activated: nothing has gone out this way.
- **Volume.** Instagram, YouTube, TikTok and X take four scheduled posts a
  day with a floor of three. Every other channel keeps its bound.
- **LinkedIn stays his click.** Unchanged: unscheduled drafts, and his final
  click. Threads, Substack Notes and Facebook still sign post by post.

No spending, new connection, automation or account-setting change follows
from this ruling. Engagement stays prepared only.

## 30 October 2026: one press on the board approves the week's mix

Ruling (Krish, 2026-10-30; R124; `CHANGES.md`, `docs/MIX.md`): "approve the
week's mix once, let Growth fill it". It adds to the rulings above.

- His "Approve this week's mix" press on content-engine's Sunday board is
  the approval for the derived (filler) lane, in place of his Control Center
  yes on the mix plan.
- A derived post is made and released only when the press says approved,
  its hash equals the hash of the mix Growth itself proposes for that week,
  and the post's day, concept and channel and format are one of that day's
  options. Anything outside the mix never goes out. No press holds quietly.
- Every other gate above still applies: his no on the plan, a stop, a
  concept he amended away, its mock and claim, the review at its payload,
  copy lint, the channel lock, caps and the route checks.
- Series go-lives are unchanged: still his per-post Control Center go-live.

## 5 November 2026: outreach, engagement and a held route

- **Outreach and social engagement** (Ruling, Krish, 2026-11-05; `AGENTS.md`,
  "Outreach for Make Your Mind Up"). Krish: "only Outreach for MindMake
  belongs to Control Center, alongside visibility and networking and events
  and partners. Anything to do with Make Your Mind Up growth belongs to the
  Make Your Mind Up engine. I'll be just running Codex sessions, which are
  connected to all my tools, to enact things like outreach or social
  engagement rapidly in browser or via the connectors." Outreach for this
  show is the Acquisition engine's and social engagement is the Engagement
  engine's. Krish enacts both himself, in the browser or through
  connectors. An approval binds sender, recipient, channel, subject, body
  and links, and a redirected recipient needs a fresh decision. Scheduled
  jobs and sessions he is not driving still only draft. Pitches, partners
  and swaps packs never went to Control Center. Ruling, Krish, 2026-12-29
  supersedes that routing: weekly outreach candidates are sent to Control
  Center for tracking and management; outreach messages stay drafts that
  Krish sends himself (`AGENTS.md`, "Outreach for Make Your Mind Up").
- **Buffer's TikTok short video is held** (`social/tools/buffer.json`,
  capability status `held`; `docs/reviews/2026-11-05-growth-engine-review.md`,
  section 7). Three Buffer video attempts failed and the provider rejection
  is unresolved. `engine/social.py` `route()` returns the hold
  `route_held_after_provider_rejection` with its recheck condition, and
  release sends no capability check on that route until the condition is
  met: Buffer or TikTok changes the video route, or the rejection is
  explained, then one bounded check under Krish's approval. The alternative
  is the native TikTok uploader, under the applicable approval.

No spending, new connection, automation or account-setting change follows
from these rulings.

## 13 November 2026: Krish's personal LinkedIn is growth-mindmake's

Ruling (Krish, 2026-11-13; R125; `CHANGES.md`). Asked "Which engine should
own your personal LinkedIn posts (you still click every post)?", he answered
"growth-mindmake owns it". It supersedes every LinkedIn line above for this
engine.

- **Who owns it.** growth-mindmake (`krishanraja/growth-mindmake`) owns
  Krish's personal LinkedIn posts, Mindmake's published thinking at about
  three a week, and the replies to everyone who engages with them. Its
  `docs/GET-GOING.md` step 1.4 is where that work now starts.
- **He still clicks every post.** LinkedIn stays `human_publish_only` in
  `social/channels/linkedin.json`; nothing schedules or publishes it.
- **What this engine stops.** No LinkedIn post, comment, reply, engagement
  tap, go-live, calendar row, week-spec slot, backlog edition, board tick or
  Buffer pin. The channel record carries `owned_by` and `engine/owners.py`
  names the same owner; the social route, the pack check, the engagement
  tap queue and the Engagement engine's queue (by label or by the page an
  item opens, linkedin.com or lnkd.in and their subdomains, read as a
  browser reads the host: percent-encoded, full-width, with backslashes, a
  user name, a port, a trailing dot or an invisible character such as a soft
  hyphen or a zero-width space; for an Engagement item, the page it opens is
  its post URL, never a link inside Krish's own reply words), the Publishing
  engine, the calendar and spec lints, the L0 handoff (go-lives and week
  packets) and the board tick all refuse it with that reason, and its Buffer
  channel is refused by id (`engine/buffer_channels.py`,
  `HANDED_OFF_CHANNELS`), including by the subscribe gate hook on every
  Buffer create_post, at every urgency (`engine/subscribe_gate.py`).
- **Edits go by the post.** Buffer's edit_post names only its post, never a
  channel, so the gate reads the post's channel from a map: a PostToolUse
  hook records it after every get_post, list_posts and create_post
  (`.claude/hooks/buffer-post-channels.py`, `engine/post_channels.py`, kept
  in the ignored `.scratch/buffer/post-channels.json`), seeded from this
  engine's own release ledgers. An edit of a post read on his LinkedIn's
  channel is refused at every urgency; an edit of a post not yet
  read is refused with "read the post with get_post first, so its channel is
  known". Once read, an edit on this engine's seven channels is checked as
  before, and one on another venture's channel passes.
- **Go-lives already waiting.** Control Center refuses his yes on a whole
  go-live when any line names a channel this engine no longer lists, so a
  go-live proposed before the handover with a LinkedIn line would block its
  other posts. The daily runner proposes each such go-live again without
  that line, under the same proposal_id, so his list shows that version; one
  that held only a LinkedIn post is taken back through `withdrawn[]`
  (`engine/run/handoff.py` `handed_off_golives`). Only the 10 newest reports
  are looked at: that is the most Control Center serves, and it serves no
  older page, so a go-live behind ten newer reports is not looked at. When
  that page is full, the runner's report says so in one line; it is not a
  hold.
- **What stays.** Reading LinkedIn is not owning it: research, the radar's
  trend reading (a LinkedIn page may still be a tap's evidence) and
  measuring what other people post there all stay. So does reading this
  engine's own LinkedIn posts from before the handover: the measure job, the
  learn job and the ledger still read and judge them as history, by the
  channel's Buffer id in a read map no write route uses
  (`buffer_channels.read_channel`), with no "Buffer channel not pinned" hold;
  posts from the day of the handover on are growth-mindmake's and are left
  out. His X and the publication's own accounts (Instagram, Facebook,
  YouTube, Substack, Threads, Substack Notes and TikTok) stay with this
  engine.
- **The media kit.** The ruling also records that the media kit says the
  publication should not lean on LinkedIn, so nothing here routes the
  publication's growth through it.

No spending, new connection, automation or account-setting change follows
from this ruling.

## 25 November 2026: the weekly edition

Rulings: Krish, 25 November 2026, on the weekly edition design (pull request
143, `docs/plans/2026-11-25-weekly-edition/`). His words, taking every
recommendation: "Yes take all recommendations - but Claude now in charge of
Buffer scheduling not Codex". They add to the rulings above; everything above
stands unless a line here says otherwise.

- **One email a week.** The publication emails its whole list once a week:
  the weekly edition, Brain Food (named 1 Dec 2026; "makeyourmindup weekly" until then), every Saturday at 08:00 New
  York. The Monday, Wednesday and Friday pieces keep their days and go live on
  the web and in the Substack app. The Substack step of a series piece never
  emails the whole list; only the weekly edition emails everyone. A reader who
  opted in to every piece may get it by email, through that section or a send
  to that segment only.
- **The edition goes only on his press.** Krish presses Approve for send on
  the edition's Saturday item on the board, bound to the sha256 of the exact
  edition package content-engine wrote. No press, or a package with another
  sha256, and nothing is scheduled. The edition is scheduled with "Schedule
  time to email and publish" for 08:00 New York, never published at once, and
  a sent post is never edited (`jobs/edition.md`).
- **Who does what.** Codex on the worker does only the edition's Substack
  editor step: it builds the draft from the package, sends Substack's test
  email to the publication owner, schedules the post after his press and reads
  it back; it uploads nothing and never touches Buffer. Since 26 November 2026
  (`docs/V5-REBRAND.md`, sections 3 and 5) it schedules nothing until the
  Substack branding is v5 (Krish: "send nothing until all this is done") or
  while a picture Krish places is missing, and the edition's only named lines
  are his opener and signed footnote, which come from the package alone. Claude schedules every
  Buffer post after his approval, inside every rule above: the Saturday Note
  that points to the edition, and every social post that points to a piece or
  to the edition. Buffer's Substack channel posts Notes only, so the edition
  never goes through Buffer. Notes and series posts still sign post by post.
- **Measured every week.** The Monday Substack read takes the edition's
  numbers and each series post's recipients (`jobs/subscribers.md`, steps 6b
  and 6c). A series post that emailed more readers than the opt-in section
  holds is a failure in the Sunday report (`jobs/report.md`, step 4c).
- **Not settled yet.** Substack documents the web-only box for posts and
  podcasts, not for Video posts, and every series piece is a Video post. The
  check (V1 in the plan) is read the first time a Video post's publish screen
  is open with a video attached; until then the series pieces keep their
  current publish step.

No spending, new connection or account-setting change follows from these
rulings. The edition's three runs on the worker are written and switched off
until Krish turns them on (`lanes.json`). The opt-in section and the new
promise in Substack's description and welcome email are his settings, at the
time.

## 3 December 2026: a series piece is never emailed

Ruling: Krish, 3 December 2026. Substack has no setting that stops a section's emails or makes a new post skip
email by default (the Substack hygiene run of that morning found neither), so the only way to keep a Monday,
Wednesday or Friday piece out of inboxes is to untick "Send via email and the Substack app" at publish. Asked
"I can add the untick as a required step in Growth's posting checklist so it isn't left to memory. Do you want
that?", his words were: "yes to all, go".

- **A series piece is never emailed.** Not to the whole list and not to an opt-in section: the 25 November line
  that a reader who opted in to every piece may get it by email is replaced. Brain Food, on Saturday, is the one
  email. New subscribers are no longer added to any section (his settings, changed that morning), but readers
  already on a section's list stay on it, so a section post left ticked would still reach them.
- **The step.** Whoever publishes a Monday, Wednesday or Friday piece on Substack unticks "Send via email and the
  Substack app" in its publish step before pressing publish (the label the live publish step showed on 3 December;
  Substack's help calls it "Send via email and Substack app inbox"). Today that is Krish, from the saved draft and
  its deep link; the hand-off that gives him the link says so.
- **V1 is read at the same time.** Every series piece is a Video post, and whether a Video post's publish screen
  has the box at all is check V1, not settled (`jobs/edition.md`). The first series piece published after this
  ruling settles it: the publisher records whether the box is there. If it is not, the publish step stays as it
  is and the `not_emailed` readback alone decides whether the piece was emailed.
- **The check.** A Substack series article closes against `not_emailed`, read back from the published post's own
  stats after it goes live (no recipients, or the post says it was not sent by email), never from the publish
  setting. The Monday read names any series post that went to any reader by email as a failure for the Sunday
  report (R133).

No setting, send, post or spend follows from this ruling.

## 8 December 2026: Brain Food readiness

Krish approved the four-week plan on 8 December 2026. Its Build 2 turns the edition's send preconditions into one
list. This adds to the rulings above and changes none of them.

- **Four preconditions, one list.** Brain Food is scheduled only when all four send preconditions hold at once: the
  v5 Substack banner, the dated section 5 line in `docs/V5-REBRAND.md`, the edition job switched on in `lanes.json`,
  and the Saturday card showing the saved package's sha256. `python3 growth.py run edition readiness` lists them
  (`jobs/edition.md`, "Readiness"). A record that cannot be read is unknown, and unknown is never a pass.
- **The press is not a precondition.** Krish's Approve for send is printed beside the four and never counted as one
  of them; it still binds to the package's sha256, and part B schedules only on it.

- **30 December 2026: the look that is live counts.** Ruling (Krish, 2026-12-30): "Yes, it counts", answering "Does
  the look that is live on Substack now count as finished?". The banner check and the section 5 line now name the live
  look where they named v5. The other two preconditions, and his press on each email, are unchanged.

No setting, send, post or spend follows from this.
