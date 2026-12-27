# Growth and production ownership

## 26 November 2026: content-engine makes every asset; Growth grows the channel

**Current. This section supersedes every older line in this file, and anywhere else, that gives Growth any part of
asset production.** Ruling: Krish, 26 November 2026, in the content-engine story-engine session (`CHANGES.md`):

> "I believe that growth should move all asset production to Content Engine. I see no point in having a separate
> repository produce specific assets. How can you accomplish this and ensure that this is updated absolutely
> everywhere and that there can be no confusion moving forward? This would leave growth in charge of simply growing
> the channel."

> "I want everything to be one harmonious engine."

On captions: they are content-engine's, which retires his 19 November ruling that Growth generates every caption. On
Canva: "Canva is crap so we don't use that anymore." The Canva lane is retired whole.

**The split, in one sentence.** Content-engine makes every asset (hero pieces, carousels, memes, Substack Notes images
and copy, captions and titles per channel, covers, thumbnails, cuts and the weekly edition package) and hands Growth
finished, approved assets with captions in the piece manifest; growth-makeyourmindup grows the channel: posting,
scheduling in Buffer, the edition's Substack placement, distribution, the subscribe route, measurement, learning,
mix.json and experiments, and reports performance back.

| Responsibility | Owner |
|---|---|
| Every asset: pieces, cuts, carousels, memes, Notes images and copy, covers, thumbnails, the weekly edition package | Content-engine |
| Every caption and title, per channel, written at make time | Content-engine |
| Production standards, creative QA, the 10/10 judges and production learning | Content-engine |
| Audience, account roles, channel strategy, cadence and the mix (`mix.json`) | Growth |
| Posting, scheduling in Buffer, native readback and the weekly edition's Substack placement | Growth |
| Distribution, the subscribe route, engagement preparation and account management | Growth |
| Measurement, experiments, learning, and performance reported back | Growth |
| Creative acceptance and publishing authority | Krish under the applicable approval rules |

**Where production lives.** Content-engine's v5 Library is locked (26 November 2026: Krish delegated its approval and
said "I approve the new cover thumbnail systems, go"). Its templates are the only artwork:

- covers and thumbnails: `python scripts/covers/make_covers.py <piece> --out <folder>` (writes `covers.json`, read by
  post-pack as `cover_set`);
- carousels: `python scripts/library/make_piece.py <piece> --set <set>` (`library.json` carousel sets: piece,
  good-news, simple-advice, how-to, explainer, quiz, meme);
- captions and titles: content-engine's captions step at make time, recorded in the piece manifest (schema
  `content-engine-piece-manifest/1.1` when a channel carries a title).

These are content-engine commands, run in content-engine. Growth's renderer (`render/`, `scripts/render_mocks.mjs`,
the piece kits, `kits.py`, `tall_meme.py`, the cover compositing in `video_cover.py`), the Canva lane (`canva.py`,
`crew/canva-studio`, `social/guides/canva.md`, its five formats and briefs), `plain.py` and the maker's caption writer
were deleted, not moved: the Library replaces them.

**What Growth keeps.** Release and Buffer; the release gate that every video names its designed cover's frame
(`engine/run/cover_gate.py`, F133); the maker as the Buffer-draft builder, posting content-engine's captions word for
word (`docs/MAKER.md`); the board write-backs (posted, off-day posts, the judges' bind and live); the handoff;
measurement, learn, the subscribe route, the engines, the experiments and `mix.json`; and the weekly edition's
Substack editor step (PR 144), which places a finished asset and schedules it.

**Known stop: the cover in the cut.** `video_cover.py` appended the designed cover to a cut and set
`thumbnailOffset`; it went with the renderer. Content-engine has no route that does it yet: its
`config/asset-routes.json` lists kind `video-cover-in-cut` as a gap (`make_covers.py` writes the cover image only).
Until that route lands, no cut arrives with its cover frame named, so every video on Instagram, TikTok, YouTube,
Facebook, Threads or X holds: the maker as `video_cover_in_cut_gap` (loud) and release as `video_without_designed_cover`,
each naming the gap (`engine/run/cover_gate.py` `CUT_ROUTE_GAP`). It fails safe: nothing ships with frame 0. Carousels,
stills and words are not held by it.

**How it is held.** `invariants/boundary.json` assigns every asset kind to content-engine, and
`tests/test_production_boundary.py` fails the build if a renderer, template, font, image tool or caption writer
reappears here (rule R132). `docs/plans` and `docs/history` are dated records and exempt, so the weekly edition's
dry-run render (`docs/plans/2026-11-25-weekly-edition/dry-run/`) stays as a plan artefact, never production.

**Superseded by this section:** the 26 October split below where it lets Growth prepare packaging copy, the 27 October
Canva lane, the 28 October derived carousels, Notes, memes and off-day posts, Growth's side of the 13 November kit
route (R126), the 12 November judge calls from Growth and the 19 November captions. Those sections are kept below as
history.

## 26 November 2026: content-engine v5, and what Growth reads from it

Content-engine's story engine v5 changes how pieces are chosen and made. None of it asks Growth to make anything, and
Growth reads nothing new:

- **The story score.** Every candidate story is scored against content-engine's `config/story-score.json` floors
  (truth, sources, the reader's beat, a unique angle); the gate starts on the board of 30 November.
- **The whys before the pick.** A story must hold its five whys before Krish picks it on the board.
- **The guaranteed wildcard slot.** Every Monday, Wednesday and Friday carries one checked wildcard option (Krish,
  26 November 2026: "there's always one completely divergent, strange, obscure, or unexpected story suggestion that I
  could pick from"), held to the same floors.
- **Off-day alignment.** Good news, memes and carousels on the off days are the reader's world: the creative, arts,
  music, entertainment, media and sports industries (`docs/NORTH_STAR.md`), gated from the story score's board.
- **Touchpoints.** Content-engine's `config/cycle.json` lists every system it touches at each of its ten moments.
  Growth has two kinds of row only: it is informed (stage 9: the finished, approved assets with their captions in the
  piece manifest, and the board pieces) and it is read (stages 0 and 10: its latest performance review in
  `docs/reviews`, at week open and at learn). The mix Growth plans is read through content-engine's pinned vendored
  copy of `mix.json`, re-vendored when Growth changes it. `specs/vendored-copies.json` lists every Growth file
  content-engine copies, with the places to update; the self-test fails when one changes and the record does not.

Growth receives finished assets with their captions in the manifest and posts them; content-engine reads its reviews
and the mix at week open and at learn.

Growth's performance hand-back is `lists/mix-learn/for-<Monday>.json` (the Sunday learn file: every post judged by
the subscribers it brought, counts only) and the latest performance review, always named
`docs/reviews/YYYY-MM-DD-what-works.md`; other files in `docs/reviews` are one-off reads, not the performance review.

## 26 October 2026: the original split (history)

Ruling: Krish, 26 October 2026. Superseded on 26 November 2026 where it leaves any production with Growth (above).

**As of 5 November 2026.** The dated sections below added to or superseded the 26 October split where they said so.
Two later facts sat on top of all of it:

- **Make Your Mind Up outreach is Growth's** (Ruling, Krish, 2026-11-05;
  `AGENTS.md`, "Outreach for Make Your Mind Up"). Outreach for this show
  (shows, newsletters, creators, editorial features, swaps and partners) is
  owned by the Acquisition engine, and social engagement by the Engagement
  engine. Krish enacts both in his own Codex sessions, in the browser or
  through connectors, on the exact payload he approves. Only Mindmake's own
  outreach, visibility, networking, events and partners stay with Control
  Center.
- **Growth runs as four engines** (built 5 November 2026; `AGENTS.md`, "Four
  engines"; `docs/LANES.md`): Acquisition, Engagement, Publishing, and
  Measurement and Allocation, each one Codex session Krish opens on
  request. Production stays content-engine's.

growth-makeyourmindup is the social media manager and distribution engine
for makeyourmindup and Krish's named personal accounts. It ensures published
videos and articles are amplified into suitable native formats and delivered
thoughtfully, strategically and reliably. It optimises useful engagement,
relevant followers, publication subscribers and human effort. Automatic
posting belongs here, under the actual publishing authority granted.

Content-engine is the creator production team. It owns editorial/media
production, production standards, voice execution, visual clarity, narrative
craft, rendering, creative QA and reusable production methods and learning.
Growth commissions finished assets from it; Growth does not run a competing
renderer, creative-standard register or content-production learning system.

| Responsibility | Owner |
|---|---|
| Audience, account roles, channel strategy and cadence | Growth |
| Which existing story to amplify, format mix, where and when | Growth |
| Distribution brief, goal, experiment and continuation | Growth |
| Creative story, copy, design, media adaptation and rendering | Content-engine |
| Production standards, creative QA and production learning | Content-engine |
| Posting package, metadata, links and account targeting | Growth |
| Scheduler, authorised automatic posting and native readback | Growth |
| Live audits, permitted repairs and social account management | Growth |
| Conversation discovery and human engagement preparation | Growth |
| Distribution measurement, experiments and outcome learning | Growth |
| Creative acceptance and publishing authority | Krish under the applicable approval rules |

## Growth originates the opportunities

Clarification, Krish, 26 October 2026: Growth is proactive. It does not wait
for Krish to request a carousel, choose a new channel or supply a posting
plan. The idea to turn a published piece into another format originates
here, along with the decision about where to propagate it, including useful
placements and channels Krish is not using himself.

Growth owns current channel best practices: native format choice, posting
cadence, captions and links, discovery, engagement tactics, account health,
timing, distribution experiments and the practical plan to gain followers
and engagement across publication and named personal accounts. It researches
and verifies those practices, tests them and improves them from results.
It proposes new placements with a reason and the access/action required;
discovering a channel does not silently authorise creating an account there.

Content-engine owns production standards for ALL formats, not only visual
standards for this carousel, and since 26 November 2026 it makes every asset
(R132). Growth chooses the format and content-engine makes it: Growth
decides whether an article needs a carousel or a video, which opening to test
and where to place it, and asks for it; content-engine makes that asset from
its v5 Library and governs its clarity, narrative craft, visual treatment and
production QA. Growth posts the finished asset.

Channel/posting best practices stay in Growth. Production craft and quality
standards stay in content-engine. Native post packaging and engagement
drafts remain Growth's social-management work, applying the accepted
production/voice standards without inventing a competing canon. Creative
feedback improves content-engine; channel results improve Growth's strategy.

## Source to distribution

Growth's typed channel/format/tool contracts are indexed at social/README.md.
They govern destination fit, package identity, operation and distribution
learning. They reference production standards without reproducing them.

1. Growth identifies the published article/video and canonical identity.
2. Growth briefs content-engine: source links, audience and starting context,
   goal, accounts, native formats, number of editions, timing, experiment,
   practical continuation and observed platform constraints.
   Include the account-speaking context from ACCOUNT-VOICE.md: Krish's
   personal accounts require warm, sincere, humble, useful sharing;
   publication Instagram retains its editorial voice.
3. Content-engine creates and checks the assets through its existing workflow.
   It returns stable references/hashes, order, dimensions/duration, exact
   channel copy, alt text, evidence, unresolved gaps and creative review state.
4. Growth verifies destination fit and approval identity, adds permitted
   platform metadata and queues the package. Content defects return to
   content-engine with specific feedback rather than being redrawn here.
5. Growth schedules/posts through the approved route, reconciles uncertain
   attempts before retrying and verifies the actual native URL, account,
   contents and continuation. A draft or queued item is not a live post.
6. Growth measures comparable outcomes and returns observed creative feedback
   to content-engine. Growth learns distribution; content-engine learns craft.

## Daily social management

For every scoped account, make an explicit daily decision: distribute an
accepted asset, commission the missing edition, prepare a relevant
conversation, audit/repair within authority, learn from results, or hold
with a reason. Use each channel's actual strengths and capabilities.
Cover the publication and the named personal profiles. A connected Buffer
account alone never adds it to scope or permits posting there.

Automatic posting is the delivery goal; its implementation and permissions
must be verified. The existing exact-payload go-live rule remains in force.
This ruling does not approve an unreviewed post or broaden comment, message,
spend, account-setting or paid-offer permissions. LinkedIn engagement remains
a safe human handoff, and since 13 November 2026 it is growth-mindmake's, not
this engine's (Ruling, Krish, 2026-11-13). No claim of live auto-posting from
this document.

## Sole production home

Since 26 November 2026 that home is content-engine for every asset, its v5 Library above all.

Production rules live in
[content-engine/docs/CAROUSEL-STANDARD.md](https://github.com/krishanraja/content-engine/blob/main/docs/CAROUSEL-STANDARD.md).
The receiving contract is
[content-engine/docs/GROWTH-HANDOFF.md](https://github.com/krishanraja/content-engine/blob/main/docs/GROWTH-HANDOFF.md).

Krish approved the complete eight-card Grok Bot vs Muse revision 03 as the
production pilot on 26 October 2026, after accepting its revised final card.
The exact ordered asset hashes and approval evidence stay private. Growth
may prepare the channel-specific posting package. This approval establishes
the production reference; it does not approve a publication payload or prove
a deployed handoff, runtime learning capture or automatic posting.

## 27 October 2026: the Canva lane (superseded 26 November 2026, history)

Retired on 26 November 2026 ("Canva is crap so we don't use that anymore"); its formats, crew card, lint and guide
are deleted. What it said: Ruling: Krish, 27 October 2026 (`CHANGES.md`). Growth makes, in Canva, the
formats content-engine does not cover, for amplification and speed: today
cards, polls and Story frames, whose `production_owner` is `growth-canva` in
`social/formats/`. Substack Notes images and memes were here until 13 November
2026 (below). For that lane only, this supersedes the line above that
Growth does not run a competing renderer or creative-standard register.
Content-engine keeps its formats and standards, and the lane applies them by
reference. Brand kit and approved templates only; every quote matches the
published piece; Canva never publishes. Approved exports and manifests go to
the Drive 4 Growth library per `docs/ASSET-STORAGE.md`. Creative acceptance
stays with Krish. Guide: `social/guides/canva.md`.

## 13 November 2026: carousels, memes and Notes images, one route (superseded 26 November 2026, history)

Since 26 November 2026 content-engine makes every one of these from its v5 Library; Growth's piece kits and
`render/` are deleted. What it said: Rulings: Krish, 13 November 2026 (`CHANGES.md`, R126): "all the carousels
should now be done in Claude, but using the Codex plug in as per the other
usual workflows"; "memes and Notes images should go the same way"; "Off-day
voiceover shorts should go the same way too". Every carousel, meme and Notes
image is made in a Claude session, with the Codex plugin building it, and an
off-day voiceover short on content-engine's ve route from a Claude session;
never a scheduled job, a headless model run or a template engine. The route
is content-engine's `docs/CAROUSEL-STANDARD.md`, "How a carousel is made"; this engine's part is the piece kit
Codex builds from the card (`render/KIT.md`, "Piece kits") and the posting.
Memes and Notes images leave the Canva lane: their format owner is that
route (`social/formats/meme.json`, `note.json`; `invariants/boundary.json`).

## 27 October 2026: Notes and Threads in scope

Ruling: Krish, 27 October 2026 (`CHANGES.md`;
`docs/plans/2026-10-27-engine-architecture.md`). Substack Notes, from Krish's
Substack profile at up to two a day as he signs (four since 11 November 2026), and Threads, at one a
day in his personal voice, are scoped accounts by his ruling, not because
Buffer connects them. The line above that a connected Buffer account alone
never adds it to scope still holds for every other account.

## 12 November 2026: every carousel through content-engine's judges (Growth's side superseded 26 November 2026)

Since 26 November 2026 content-engine's make flow asks the judges itself; Growth only binds the pass to the post
it saves and reports it live (`engine/run/judges.py`). What it said: Ruling (Krish, 2026-11-12): "Judge them; count passes. Every Growth carousel goes through the same 10/10 judges, and each one that passes and goes live counts." Content-engine owns the
judges, as it owns the production standards; Growth asks them for every carousel and Short it makes, before the post
is saved or handed off (`engine/run/judges.py`, `docs/MAKER.md` step 6b). A fail comes back with the judges' reasons
and is never made; a pass is bound to its post and counts on content-engine's North Star once it goes live.

## 28 October 2026: derived carousels, the off-day lane and the engage queue (production superseded 26 November 2026)

Since 26 November 2026 content-engine makes the derived carousels, Notes, memes and every off-day post; Growth
keeps the off-day slots, the posting, the engage queue and the accountability report. What it said: Rulings: Krish, 28 October 2026 (`CHANGES.md`), from the plan he approved
that day. For the three things below they supersede the lines above that
keep production out of Growth; content-engine keeps every production
standard and the hero assets of each piece (the article, the two cuts,
thumbnails and covers).

**Growth makes derived carousels.** "take over posting as well as creating
new assets like carousels". Growth makes carousels derived from approved
pieces to content-engine's standard
([content-engine/docs/CAROUSEL-STANDARD.md](https://github.com/krishanraja/content-engine/blob/main/docs/CAROUSEL-STANDARD.md)),
its rejection floor and its copy lint. The standard stays there and is
applied by reference, never copied here. Derived carousels go on the Monday
final board for the same approval as the hero pieces. This supersedes the
26 October split for carousels only.

**The off-day lane is Growth's.** "I also want the Make Your Mind Up
Instagram, TikTok, and YouTube Shorts to post on days that are not
mon/weds/fri, with memes, positive uplifting AI news carousels, or simple
valuable advice on how to level up with AI ... the growth repo should be
accountable for this and this should show me quickly for approval, and when
I one click green light it puts it in the next available slot".

- Days and channels: Tuesday, Thursday, Saturday and Sunday on the
  makeyourmindup Instagram, TikTok (`therealkrisho`) and YouTube Shorts
  channels in the release allowlist. Shorts takes video only, so a carousel
  goes there as a short slideshow.
- Formats: memes made fresh in the brand kit (a borrowed format is
  credited; someone else's image or clip is never reposted); uplifting AI
  news carousels, where every claim names its primary source, is dated
  within 21 days (Ruling, Krish, 2026-12-27) and passes content-engine's fact check before he sees it;
  level-up advice, one practical move per post, explainers that give the
  reader one thing to do included (Ruling, Krish, 2026-12-27); and snackable cuts of past
  pieces, named here by word range and cut by content-engine from the
  approved master.
- Planned on Sunday: "I'm happy to plan the Tuesday, Thursday, Saturday,
  and Sunday content within the Sunday ideas session if you give me a few
  options to approve as you do the Mon/wed/fri". Growth feeds 2 to 3
  options a day to the Sunday ideas board, never a board of its own. Since
  12 November they reach the live board (Control Centre's Content tab)
  through content-engine's `offday_items`, the one place an off-day item's
  day lives (Ruling, Krish, 2026-11-12: any off-day post or idea moves to
  any day at his press, and the move updates every place that names its
  day): `growth.py run board offer --file <offdays.json> --deliver` posts
  the `growth.py mix offdays` file to `POST /api/board/<Monday>/offdays`.
  Each shows its format, source and draft copy, and he approves it, moves
  it to any day or answers it with one press. Growth binds each approved
  option to the day the board says, not the day it first planned.
- Mid-week, a green press puts an approved post in the next free off-day
  slot per channel (`docs/PUBLISHING-AUTHORITY.md`).
- Accountable: Growth reports slots filled against slots available, and
  per-format results, to Control Center.

**Engagement is a daily 10-minute queue.** "10 min daily queue is fine, add
Instagram and LinkedIn to this, and make sure everything is one click
copiable and the click through goes precisely where i need to engage."
Growth prepares it across X, TikTok and Instagram (LinkedIn left on 13
November 2026: growth-mindmake's since 13 November 2026 (Ruling, Krish, 2026-11-13)): each reply
drafted with a one-click copy button, each link opening the exact post,
reply box or profile. Control Center shows it. It stays prepared only: he
submits every reply, and following and liking stay his.

Built so far (28 October): the release channel lock and the copy lint. The
lane, the engage queue, derived carousels and the Monday go-live reads are
Wave 2 of the plan, with the first off-day posts due Tuesday 10 November.
Built since (`CHANGES.md`): the week's mix plan and its one board press
(`docs/MIX.md`), the maker (`docs/MAKER.md`), the derived lane in release
and the engage queue as one copy-and-open task in Control Center
(`docs/ENGINE.md`). On 29 October Krish chose "Mix wins: every day", so the
lighter lanes run every day, not only on the off days
(`docs/PUBLISHING-AUTHORITY.md`).
