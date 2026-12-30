# Changes Krish made to the growth engine

- 2026-12-30: Ruling (Krish, 2026-12-30): "Yes, it counts", answering "Does the look that is live on Substack now
  count as finished?". Brain Food's readiness check asked for the older v5 masthead, which Substack stopped wearing on
  28 December, so it could never pass. It now asks for the masthead that is live, and `docs/V5-REBRAND.md` section 5
  carries his dated words. The edition job is still off until he switches it on, and every email still needs his
  Approve for send. Nothing was sent, posted, scheduled or spent.
- 2026-12-29: Ruling (Krish, 2026-12-29): Make Your Mind Up outreach candidates (networking, collabs, content partnerships) are routed to Control Center, the Mindmaker OS / control-center system, which manages people and outreach from there. Weekly outreach candidates are sent to Control Center for tracking and management. This supersedes the 5 November 2026 routing that kept this show's outreach off Control Center. The 100-account target mix, the warmth ladder, and the rule that outreach messages are drafts that Krish sends himself stay. Current engine code still holds pitches, partners and swaps packs and refuses `post --deliver` for those kinds; that skip is unchanged, and no new Control Center integration was added. Nothing was sent, posted, scheduled or spent.
- 2026-12-27: Ruling (Krish, 2026-12-27): "Yes", typed in the content-engine session, answering "Should I have the Make
  Your Mind Up growth plan's age limit for good-news stories raised from 7 days to 21 days?". content-engine gathers its
  stories eight days before a week starts, so no good news could pass a limit of 7 days before that week's Monday. The
  `positive_news` lane in `mix.json` now takes a source dated up to 21 days before the Monday. The other checks stand: an
  https primary source, one recorded date, and none after the week's Sunday. The lane's share of the week and his
  approval of each post are unchanged. Nothing was sent, posted, scheduled or spent.
- 2026-12-27: Ruling (Krish, 2026-12-27): "complete everything else yourself, I approve". This was a general answer, typed
  in the coordinating session, to a page of open questions with a recommendation beside each. Krish did not name this one.
  The page asked who Make Your Mind Up is for, the creative industries or business leaders broadly, and recommended:
  "Creative industries for the public promise, because everything a visitor reads already says so. The engine can still
  choose pieces that any leader would read." So the promise stays "AI news for the creative industries, every morning."
  (`docs/V5-REBRAND.md`), and a piece is not ruled out because leaders in other fields would read it too. No rule, page,
  target or date changed, and nothing was sent, posted, scheduled or spent.
- 2026-12-27: Ruling (Krish, 2026-12-27): "Count explainers", answering "Should explainer posts count as practical advice
  when each one gives the reader one thing to do?". An explainer that gives the reader one thing to do goes in the
  week's practical advice lane (`level_up`). One that does not has no lane, so it stays out of the plan. How-to and quiz
  posts were not part of the question and still have no lane. The lane's share of the week, its formats and his
  approval of each post are unchanged. Nothing was sent, posted, scheduled or spent.
- 2026-12-27: No new ruling. The daily credits session now keeps his ruling of 2026-11-26, that content-engine makes
  every asset. Its brief (`docs/CREDITS.md`) still told it to record narration drafts, so it kept recording them after
  that day. It now generates nothing. It runs the small Apify research a decision needs, and it puts one idea for a
  paid shot, with its price, on a piece before content-engine makes that piece's production plan. That plan may offer
  the idea to him as a choice, and content-engine makes what he picks and books it against this same share.
  `lanes.json`, `docs/LANES.md` and `docs/CONTROL-CENTER-BRIEF.md` say the same. No limit, price or permission changed,
  and nothing was sent, posted, scheduled or spent.
- 2026-12-26: Ruling (Krish, 2026-12-26): "Set up market watch", answering "Shall I set up the weekly market watch, run
  by Codex every Friday at 9am New York time?". Once a week, for up to an hour, Codex on the worker reads public pages of
  up to ten other publications and leaves up to five ideas for the week's plan (`jobs/market-watch.md`). It never posts,
  replies, follows, subscribes or pays. It stops after two runs if no idea from it reached the plan.
- 2026-12-26: Ruling (Krish, 2026-12-26): "yes to all", answering "May the week's mix use your one X slot a day?".
  Decision 20 gave X one post a day and did not say whether a post from the week's mix could be that one. It can.
  Nothing else about X moves: at most one a day counting the piece's own post, saved in Buffer as an unscheduled draft,
  and posted only when Krish approves it there (`docs/MIX.md`). No behaviour changed, because the plan already worked
  this way while the question was open. Nothing was sent, posted, scheduled or spent.
- 2026-12-25: Ruling (Krish, 2026-12-25): "It's not about targets. It's about the idea that I can accomplish anything. I can build empires and dynasties. Nothing is out of my reach and the system needs to make me feel that through every sinew"
  The same day he said: "Yes, start building it into the fleet. Get as far as you possibly can executing your
  recommendations autonomously from here". So what this engine writes about the number says how far there is to go
  and never grades it. The names beside the five levels are the fleet's: on pace
  (U1), nearly there (U2), part way (U3), a long way to go (U4, or "not measured yet" and "the reading is old" when
  that is why it is U4) and needs a new route (U5). Below the week's target the state line's sentence adds the
  distance in subscribers. The runner's ask at U4 or U5 is titled "A new route to the number: ..." and its why opens
  with the last count against its week's target (`engine/run/measure.py`, `engine/divergent.py`). No level, band,
  target, date or reading changed. The reason a machine reads (`urgency_reason`), the protocol's `recovery_play`
  field, the ids and the close events keep their words. NOW.md's own line changes when it is next written. Nothing
  was sent, posted, scheduled or spent.
- 2026-12-15: Ruling (Krish, 2026-12-15): do all the rest (approving the open AI-answers decisions). Three
  decisions. (1) The 20 AI-answer questions proposed on 13 November (proposal
  makeyourmindup:ai-answer-questions:2026-11-13) are approved exactly as proposed and written into
  `config/ai-answer-questions.json` as his yes is written, `approved.source` naming the ruling; the next runner asks
  AEO-Engine to track them and never proposes the set again. The card on his list closes when he presses yes on it.
  (2) AGENTS.md rule 7 now allows pull requests in krishanraja/makeyourmindup for AEO site fixes only (a Markdown copy
  with the same words, an llms.txt entry, an alternate link), which `docs/DISCOVERABILITY.md` says too; he merges
  them. (3) The engine prepares, never sends, one-person placement notes to the editor of a page assistants cite,
  house-bylined, unbylined or data-led, checked by `growth.py check` (placement `aeo-placement-note`). Nothing was
  sent, posted, scheduled or spent.
- 2026-12-10: Krish signed decision 20. Asked "Do you want to sign decision 20 now?", he chose "Sign it today
  (Recommended)". `engine/buffer_channels.py` DECISION_20_SIGNED is now 2026-12-10. In force from merge: Threads,
  Instagram, YouTube and Substack Notes are kept; Facebook's trial runs to 2026-12-27; X takes only unscheduled drafts
  that wait for his approval in Buffer (release and autorelease never schedule it); TikTok takes no Buffer write, since
  he uploads natively. The capability refresh (`growth.py run capabilities`) now writes social/tools/buffer.json. Tests
  of release mechanics on X and TikTok fixtures pin it unsigned (`tests/decision20.py`). Nothing was sent, posted,
  scheduled or spent.
- 2026-12-10: Ruling (Krish, 2026-12-10): "A, use that week's news" (his words, relayed by the coordinating session).
  The option he chose: while makeyourmindup is quiet, each week's story for his own X, TikTok and LinkedIn comes from
  that week's news, sourced and checked the same way, and his personal TikTok ends on his bio link to Brain Food. That
  ending replaces "The full story is free at makeyourmindup.ai." on his personal TikTok only. Nothing was sent, posted,
  scheduled or spent.
- 2026-12-10: Decision 20 follows the personal social media plan Krish locked on 10 December 2026
  (https://claude.ai/artifact/HkL8VC7PM3nnBD9iCwB4JN). His answers there, 9 and 10 December: keep Threads open and fed
  by Buffer (question 1, yes); post on X as himself, one a day, each post approved by him in Buffer, with the 28 weekly
  slots cut to 7 (question 3, yes); TikTok by hand only, with Buffer's TikTok slots taken out (question 4, yes).
  `engine/buffer_channels.py` now keeps Threads, makes X approval-only (an unscheduled draft, never a scheduled post,
  7 slots a week) and freezes only TikTok, still unsigned (DECISION_20_SIGNED None) until he signs it. `docs/PERSONAL-ACCOUNTS-GATE.md` says who
  drafts in his name (content-engine his X and TikTok, growth-mindmake his LinkedIn) and points to check_voice and his
  approval; his voice rules stay in ai-harness krish-voice while he decides where the channel rules live. Nothing was sent, posted, scheduled or spent.
- 2026-12-03: A series piece is never emailed. Substack has no setting that stops section emails or makes a new post
  skip email, so the Monday, Wednesday and Friday pieces are kept out of inboxes by unticking "Send via email and the
  Substack app" at publish. Asked whether to add that as a required step, his words were: "yes to all, go". R133 now
  fails any series post sent to any reader by email (the opt-in section no longer allows one), a Substack series
  article closes against `not_emailed` instead of `email_delivery`, and the Substack crew card and the dated section in
  `docs/PUBLISHING-AUTHORITY.md` carry the step. Nothing was sent, posted, scheduled or spent.
- 2026-11-26: The weekly edition's Substack step follows v5. His words: "send nothing until all this is done".
  `jobs/edition.md` now schedules nothing until `docs/V5-REBRAND.md` section 5 records that the Substack branding
  is v5 (`branding_not_v5`). His handwritten opener and signed footnote (signed Krish, with his signature, headshot,
  krishraja.com and one mindmake.co link; section 3) come only from the package. Codex still uploads nothing: part
  A leaves the email's pictures for him to place (`images_pending`) and part B holds while one or its alt text is
  missing (`images_missing`). Edition one opens draft 226648035. Nothing was sent, posted, scheduled or spent.
- 2026-11-26: The weekly edition goes to all subscribers. His words: "substack weekly should be sent to ALL
  subscribers". On this publication a new Substack post starts as "Paid subscribers only", so `jobs/edition.md` now
  sets the edition post's audience to Everyone in part A and reads it back. Part B schedules nothing on any other
  audience (`wrong_audience`). That post's audience is the one setting the job may change. Nothing was sent, posted,
  scheduled or spent.
- 2026-11-25: One email a week, the weekly edition, and Claude schedules in Buffer. His words, on the weekly edition
  design (pull request 143): "Yes take all recommendations - but Claude now in charge of Buffer scheduling not Codex".
  The publication sends one email a week, "makeyourmindup weekly", Saturday 08:00 New York, only on his Approve for
  send bound to the edition package's sha256; the Monday, Wednesday and Friday pieces go to the web and the app and
  never email the whole list (R133). On the follow-up he chose "Codex, Substack step only": Codex on the worker keeps
  only the edition's Substack editor step (`jobs/edition.md`, written and switched off until he turns it on), and
  Claude schedules every Buffer post. The edition's links carry `utm_source=newsletter` (`specs/subscribe-route.json`,
  `edition`); the Monday read takes the edition's numbers and names any series post that emailed more readers than
  the opt-in section holds. Nothing was sent, posted, scheduled or spent.
- 2026-11-26: Content-engine makes every asset; Growth grows the channel. His words, in the story-engine session:
  "I believe that growth should move all asset production to Content Engine. I see no point in having a separate
  repository produce specific assets. How can you accomplish this and ensure that this is updated absolutely
  everywhere and that there can be no confusion moving forward? This would leave growth in charge of simply growing
  the channel." Then "I want everything to be one harmonious engine." Captions and titles move to content-engine too,
  which retires his 19 Nov ruling that Growth generates every caption. On Canva: "Canva is crap so we don't use that
  anymore." The Canva lane is retired whole (its receipt, quote, scorecard, poll and Story frame formats,
  crew/canva-studio, canva.py and the Canva briefs). The v5 Library in content-engine is locked (he delegated its
  approval and said "I approve the new cover thumbnail systems, go"), so Growth's renderer is deleted, not moved:
  covers and thumbnails come from content-engine's `python scripts/covers/make_covers.py <piece> --out <folder>` and
  carousels from `python scripts/library/make_piece.py <piece> --set <set>`. What stays Growth: posting, scheduling in
  Buffer, the weekly edition's Substack placement (PR 144), distribution, the subscribe route, measurement, learning,
  mix.json and the experiments, and reporting performance back. This supersedes the rulings of 26 Oct (the split),
  27 Oct (the Canva lane), 28 Oct (Growth makes derived carousels, Notes, memes and off-day posts), the Growth-side kit
  route of 13 Nov (R126) and 19 Nov (captions). `invariants/boundary.json` assigns every asset kind to content-engine
  and `tests/test_production_boundary.py` fails if a renderer, template, font, image tool or caption writer comes back.
  Nothing was posted, sent or spent.
- 2026-11-19: ManyChat Pro kept for the keyword-DM test. Asked whether to keep the makeyourmindup.ai workspace on Pro
  when its trial ends on 27 Nov 2026, at $348 a year plus overages, Krish chose "Approve $348/year". Only that workspace
  is used ("only use makeyourmindup.ai account, NOT the other one"). Instagram @makeyourmind.up is already connected
  there. Any payment step ManyChat asks for is his click; no Codex brief touches billing. The Start here Story
  (approved after he saw it) is posted from his phone: the worker's browser bridge cannot attach a downloaded file, and
  Instagram web rarely offers a link sticker.
- 2026-11-19: No Canva. Shown a Canva copy of the story template for Instagram's Start here highlight, Krish said "It
  looks terrible and boring and off-brand, and components are cramped, and it doesn't have anything enjoyable about it.
  It feels like you've not read any of my engines", then "canva drafts are always shitty, forget about canva". So this
  engine makes no draft in Canva for any format (`social/guides/canva.md`, top): every still is built in code from the
  house kit and the publication's real published artwork, and checked at full size before he sees it (lesson
  `real-artwork-not-templates`). Both quotes are filed with his taste engine.
- 2026-11-19: Instagram's profile gets an exit. Krish shared a 28-day read of @makeyourmind.up and asked this engine to
  act on it as its growth lead. A live readback in the worker's Chromium found the funnel is paid: one boosted carousel
  held 173 of 251 profile visits, and 14 unboosted posts earned 934 views and no follow
  (`docs/reviews/2026-11-19-instagram-profile-leak.md`). He pinned three posts himself, approved the bio "Daily AI take.
  Free newsletter ↓" with the three series lines (option A, word for word), and approved one closing line on the three
  pinned captions, "The full breakdown lands free in the newsletter every Mon, Wed and Fri. Link in bio.". Codex saved
  the bio and the Claude Duet caption and read them back; the two boosted posts' captions did not persist and are
  held; the pins were not yet visible on desktop. Three lessons, two planned experiments (`ig-one-take-reel`,
  `ig-profile-follow-reason`) and the guide's "Profile conversion" section record it. Same day, on the worker's tabs:
  "close down the rest of the tabs so you don't waste all the compute. But you don't also close down tabs you need"
  (`BROWSER.md`). Nothing was posted, boosted or spent.
- 2026-11-17: Make Your Mind Up makes no dated-and-scored calls. His words: "I don't do dated-and-scored
  make-your-mind-up pieces because it felt quite tacky and gimmicky. I don't really have the clout such that my opinion
  can hold up in official scores.. Lets get rid of that from the cover page makeyourmindup repo and all documentation".
  The cover's scoreboard and every "dated and scored in public" line are removed in the makeyourmindup repository
  (branch `claude/2026-11-17-drop-scored-calls`); here fix C7 and the playbook row are dropped, the content-engine brief's
  item 7 is withdrawn, the copy doctrine no longer leans on checkable calls, and collaboration offer 3 (the scored call)
  is replaced by the live disagreement. Dated history (logs, the 16 Nov readbacks, the user-supplied corpus copy) stays
  as the record. The live Substack description and profile bio set on 16 Nov still carry the line until he says yes.
- 2026-11-17: The humour engine on call. Asked how this engine could use humour-engine as an on-call consultant,
  Krish said "go ahead on both, makeyourmindup first". `python growth.py humour check|compare|doctor`
  (`engine/humour.py`) reads any line through this engine's own Control Center bearer and holds three house rules: no
  joke at a person on someone else's post, no humour on Mindmake, no joke that needs explaining. Optional install, not a
  release gate, nothing scheduled; the engine stays standard library only. Nothing was posted, sent or spent.
- 2026-11-16: All Make Your Mind Up activity runs on the worker. His words: "because my machine's codex app is using a
  different set of social accounts (heartside), all Makeyourmindup activity will be run on my VPS worker - which has
  codex access as well as is signed in to chromium on all the right accounts", then "the whole point of this set up is
  that YOU manage the codex session and I manage you here", and "just open it all up so you can execute everything".
  Codex runs as `agent` on the worker and drives its Chromium through `chrome-devtools-mcp@1.12.0`, every tool approved
  without a prompt; the approval walls are kept in each brief (`AGENTS.md`, "Make Your Mind Up runs on the worker";
  `BROWSER.md`, "The worker's Chromium"). First reads: the 9 to 15 Nov week had 0 new subscribers, and the two
  boosts (TikTok $24, YouTube GBP 13.90 so far) brought none (`docs/reviews/2026-11-16-what-works.md`).
- 2026-11-16: Boost the top performers this week, as a test. Asked "During this 7-day run, should anything be
  boosted?", Krish chose "Boost the top performers". Each boost still needs his Yes on that exact boost (post, amount,
  duration, audience, destination) immediately before Codex places it; it is a `paid_boost` observation, reported
  apart, and never counts toward the organic North Star. The candidates are posts at least twice their channel's
  interactions per 1,000 at 72 hours with at least one share (`docs/reviews/2026-11-16-what-works.md`). For this
  test it supersedes the 15 Nov line that no campaign is launched; every other spend wall is unchanged. Same day:
  content production stays out of this run ("we dont need to produce more content ... i will just get the content
  engine to use these capabilities for this weeks posts"), and outgoing comments are approved in batches, word for
  word, in his Codex Desktop thread before Codex submits them.
- 2026-11-15: Paid reach is read apart from genuine interest, read only, and nothing here changes an ad account. His
  words: "Improve automated creative production and advertising analysis for Make Your Mind Up" and "Advertising
  account changes must remain draft-only and require explicit approval. No campaign launches or budget changes."
  HyperFrames and Claude Ads were evaluated and neither is installed (`docs/reviews/2026-11-15-hyperframes-and-claude-ads.md`).
  `growth.py run paid audit` reads a saved Buffer capture, native posts included, with the measurement records' paid
  boost readings: it calls a post suspected paid at ten times its channel's organic median with half its interest or
  less, or at a hundred times whatever its rate (at least 1,000 views or impressions, on a channel an ads platform can
  boost), holds paid and suspected-paid posts out of the organic baseline, flags any Substack subscriber from a boosted
  platform in a boost week as not provably organic, and ends every check pass, fail, unknown or not_applicable. Its
  only recommendations are reads, a hold-out, no new boosts and make more of what people stayed with, each a draft for
  his Yes that changes nothing (R131). Thresholds are proposed defaults for his approval. The slideshow video job keeps
  every second asked for when its frames differ in size (a 9:16 cover with 4:5 cards came out 2.03 s for 5 s).
- 2026-11-15: Every video carries its designed cover, a carousel cover looks like a front cover, body cards carry one
  full plain sentence a stranger can follow and use the page centrally, and tall memes are centred. His words: "the
  front cover card does not look like a front cover. It looks like all the rest of the cards", the cards "assume that
  people have a working knowledge", "use too few words" and "aren't using the page space centrally or correctly. They
  look too bland and too plain", "the thumbnail is ridiculously poor, and that must never be the case", and "The POV
  computer meme, it's not centralized on the screen." The Counting rat tails reel went out a second time through
  Buffer on 14 Nov with a null thumbnailOffset and showed frame 0, an AI scene (F133). Buffer takes no cover image, so
  `growth.py run cover append` appends the designed cover as the cut's last second and sets thumbnailOffset to it;
  release, the L0 carry, the maker and the pre-send read refuse or hold any video with no cover frame, and every
  video route closes against its cover (R128). The house cover and body card templates were redrawn, the copy lint
  holds every body card to one full sentence of 8 to 20 words that leans on no other card, the renderer reports
  every line so `growth.py run kit painted` refuses a cover drawn like its body cards, a word outside the safe box or
  a centred line off the centre, and the judges are given each card's own view link (R129). Tall templates keep to
  the clear box every channel leaves (y 270 to 1320, x 200 to 880), and `meme-tall` with `growth.py run meme
  compose` centres a clip by construction (R130). content-engine owns the standard; Growth meets it.
- 2026-11-14: Everything uses krish@mindmake.co. His words: "everything uses krish@mindmake.co as that is what is
  auto connected to every part of the OS". His public contact address (`AGENTS.md`), the podcast pitch sign-off
  (`jobs/pitches.md`), the shared surface check (`docs/CHANNEL_PLAYBOOK.md`) and the one address a committed record may
  carry (`engine/engines/core.py`) are krish@mindmake.co. hello@krishraja.com is still recognised as his, so a record
  quoting it is not refused, and it is never the one written.
- 2026-11-13: All vertical content goes to Instagram, Threads, Facebook, TikTok and X. His words: "saturdays post should
  be instagram, threads, facebook, tiktok, X - all vertical content should be all those platforms". The carousel,
  short-video and meme formats now list all five and Threads and X take carousels (Threads takes shorts too);
  `engine/social.py` refuses a record set where a vertical format misses one of the five, and the run spec warns on a
  vertical post placed on fewer (`vertical_channels_missing`). YouTube Shorts and Substack Notes stay where the strategy
  already uses them. No wall moves and no cap changes: the Threads and Facebook copies go out on the week's go-live (his
  concept approval still covers only Instagram, YouTube, TikTok and X), a held route goes by its alternative, and
  Threads and Facebook keep one post a day until he raises it (`AGENTS.md`, "Vertical content goes to all five").
- 2026-11-13: AEO-Engine's win kits reach Krish through this engine. His ruling, as AEO-Engine's brief records it
  (`krishanraja/AEO-Engine`, `docs/briefs/2026-11-13-aeo-specialist.md`): AEO's win kits reach him through each
  venture's own growth engine. Once Control Center serves `features.ai_answers_detail`, `cc start` keeps the kits in
  the ignored `.scratch/cc/ai-answers.txt` and `jobs/answer.md` reads them first; a kit fix that would put author or
  Person work under his name is dropped (R100). Kits are read highest priority first, as AEO ranks them. The runner
  re-asks AEO whenever the request on file carries a digest that differs from `config/ai-answer-questions.json`
  (flag or none, as Heartside's and Mindmake's engines read it), and, with the detail served, tells AEO of the
  answer pieces marked shipped there. A day Control Center could not read the standing asks nothing and records nothing.
  Nothing changes before Control Center serves the digest or the detail.
- 2026-11-13: Every carousel, meme and Notes image is made in a Claude session, with the Codex plugin building it.
  His words, asked whether to retire content-engine's old carousel commands: "all the carousels should now be done in
  Claude, but using the Codex plug in as per the other usual workflows", then "memes and Notes images should go the
  same way", and "Off-day voiceover shorts should go the same way too". The Saturday art-direction workflow, which ran
  Codex on an API key to build piece kits, is retired with its Codex runner and its key; the kit checks stay as
  `growth.py run kit` (`engine/run/kits.py`), the acceptance of the Codex card a Claude session writes with
  content-engine's `ve card` and queues in `codex/queue/<id>.md` for the Codex lane, and `render/KIT_RULES.md` is that
  card's brief. Memes and Notes images leave the Canva lane for the same route (their format owner is content-engine's
  route, `invariants/boundary.json`, `social/formats/meme.json` and `note.json`); off-day voiceover shorts are made on
  content-engine's ve route. No workflow, cron or runner here makes any of them. The route is content-engine's
  `docs/CAROUSEL-STANDARD.md`, "How a carousel is made".
- 2026-11-13: Krish's personal LinkedIn is growth-mindmake's, not this engine's. Asked "Which engine should own your
  personal LinkedIn posts (you still click every post)?", he answered "growth-mindmake owns it". growth-mindmake
  owns his personal LinkedIn posts (Mindmake's published thinking, about three a week) and replies to everyone who
  engages with them; he still clicks every post, so LinkedIn stays `human_publish_only`. His X and the publication's
  own accounts (Instagram, Facebook, YouTube, Substack, Threads, Substack Notes and TikTok) stay here. The ruling
  also records that the media kit says the publication should not lean on LinkedIn. This engine now drafts, queues,
  taps, schedules and pins nothing there: one owner table (`engine/owners.py`) and the channel record's `owned_by`
  agree, and the social route, the pack check, Control Center reports, the engagement tap queue, the Engagement and
  Publishing engines, the calendar (its four weekly LinkedIn drafts and LinkedIn cap are gone), the spec lint, the
  L0 handoff (go-lives and week packets), the backlog, the board tick, the Buffer channel table and the Buffer
  subscribe gate hook (its channel id, at every urgency) all refuse it, and a tap, or an item on the Engagement
  engine's queue, is LinkedIn's by its label or by the page it opens, read as a browser reads its host. Buffer's
  edit_post names only its post, so the gate goes by the post: a hook records each post's channel when it is read
  (get_post, list_posts, create_post), an edit of a LinkedIn post is refused, and an edit of a post not yet read is
  refused until it is read. A go-live still waiting from before the handover with a LinkedIn line is proposed again
  without it, or taken back when that was all it held. Reading LinkedIn (research, trend reading, what others post,
  and the measure job, the learn job and the ledger judging this engine's own LinkedIn posts from before the
  handover, with no hold) stays (`AGENTS.md`, "Krish's personal LinkedIn is growth-mindmake's"; R125).
- 2026-11-12: Nothing on his list is stale; the engine takes back its own asks once their week or window has passed.
  His words: everything must be "not only up to date but impossible to sprawl over time". His list shows one of this
  engine's asks at a time, and nine older asks (the three-part mix plan for the week of 2 November, which is over,
  the standing plan, four October experiment asks and this week's mix ask) sat ahead of the new AI-answer questions.
  The runner now withdraws, through the protocol's own `withdrawn[]` with a one-line reason, each of its own
  undecided asks whose week or window is over (a past week's mix plan parts and mix ask, the standing plan after
  27 December, an experiment after its `end` day), carries what it took back forward, and never touches an ask he
  decided or one still live; the handoff refuses a mix plan for an ended week, the maker asks nothing about one,
  and every week's mix plan expires with its week (`engine/stale_asks.py`).
- 2026-11-13: The engine proposes the publication's AI-answer questions for his approval. His words, to the offer to
  propose the 20 questions readers most likely ask an AI assistant: "propose them". The 20, found from typed search
  questions with volume (AnswerThePublic), public threads and the 14 published pieces, are in
  `config/ai-answer-questions-proposed.json` with their evidence in `docs/ai-answers/2026-11-13-proposed-questions.md`.
  The runner sends them once as one strategy ask, the questions as its exact words, so he can change any line; on his
  yes, on those words or his amended version (digest checked), it writes exactly the approved questions into
  `config/ai-answer-questions.json`, asks AEO-Engine to track them and reports the ask done, and the control-center
  workflow's commit job commits that one file to main. A question he has not approved is never written.
- 2026-11-13: LinkedIn keeps its profile as it is. His words: "LinkedIn won't let me add that link as a feature, so
  I'm just going to keep it as it is." `jobs/channel-audit.md` no longer asks him to paste a LinkedIn link, and the
  audit never reports its absence.
- 2026-11-12: Every carousel and Short goes through content-engine's 10/10 judges before it is made. His words:
  "Judge them; count passes. Every Growth carousel goes through the same 10/10 judges, and each one that passes and goes live counts." The maker asks the judges (POST /api/board/<Monday>/judge on
  GROWTH_WRITEBACK_TOKEN, `engine/run/judges.py`) before a carousel or a Short is saved in Buffer or handed off; a
  fail is never made and holds loudly as `judges_failed`, its reasons kept on content-engine's record and in the
  ignored `.scratch/judges/`; a pass is bound to its Buffer post, and the board tick reports every sent post so
  content-engine counts each judged post that went live on its North Star.
- 2026-11-12: Every live report the maker sends carries the engine's state. His words: "make sure everything's a
  cohesive system and that the project documentation is 100% up to date with absolutely nothing old or misleading
  left in there". Control Center shows the newest live report's priorities, obsessions and next steps on every place,
  and the W46 ask (sent at 13:00 UTC) went without them; the standing-plan and ask reports now pull the directive
  once a run and carry the state when it is served (`report_state`, engine/run/maker.py).
- 2026-11-12: Every profile link points to the tagged subscribe page. His words: "Happy with your recommendations and yes go for the profile links as well."
  `jobs/channel-audit.md` lists the exact link per account (Instagram, TikTok, X, Threads, Facebook,
  YouTube), saved by the weekly browser audit under its existing alignment authority and verified by
  reopening the page. LinkedIn stays his to change by hand; nothing else on a profile changes.
- 2026-11-12: The colour follows the day. His words: "Close the stuff that's still open." The renderer
  (`scripts/render_mocks.mjs`) gives a job with no tone the house mint, and renders butter, lilac or coral only when
  the job's `date` falls on that series' day (Monday, Wednesday, Friday) or it `carries` the series piece, so an
  off-day post can no longer wear a series colour (content-engine `config/brand-palette.json`).
- 2026-11-12: Growth's templates follow content-engine's brand palette (config/brand-palette.json). His words:
  "I approve the brand palette sheet, but only if it falls in line with the attached." Every carousel ends on the
  house close (the piece's takeaway, Subscribe free, the wordmark small in the bottom right); a new piece kit may
  not ship a close of its own (artdirect gate, OWN_CLOSE), and the five earlier kits and Saturday good news keep
  theirs. Memes carry the wordmark in the bottom right, never at the top. Lilac is a tone, so a Wednesday
  under.the.hood post can wear its colour.
- 2026-11-12: Every post on the engine's Buffer channels carries the subscribe route, whoever drafts it. His words:
  "I think the point is that you fix that moving forward." From 2 to 11 November the eight pinned channels sent
  58 posts through Buffer and none of them asked anyone to subscribe, because hand-run sessions drafted straight
  into Buffer and never ran preflight. A Claude Code hook (`.claude/hooks/buffer-subscribe-gate.py`, check in
  `engine/subscribe_gate.py`) now refuses any Buffer create_post or edit_post on a pinned channel at U4 and U5
  that has no tagged subscribe page (utm_source naming the channel) in its words, its first comment or, on
  Instagram and TikTok, words pointing to the profile link. The hold code is `subscribe_route_missing`. Posts
  already sent and profile links are untouched.
- 2026-11-12: Any off-day post or idea moves to any day at his press, and the move updates every place that names its
  day. His words: "I should be able to fluidly reassign any off-day post or assign any off-day idea to any day at
  will, and that should update the single source of truth everywhere." The day lives in content-engine's
  `offday_items`; this engine binds each approved option to the board's day, hands its own options to the board
  through the same place (`growth.py run board offer`), and writes back every off-day post it made, scheduled or
  posted, from its own record (`growth.py run board posts`), so the board shows Growth's off-day posts out and says
  plainly when one is still scheduled for a day it left. A scheduled post is moved only through the approved posting
  route; every wall is unchanged.
- 2026-11-12: With no approved weekly mix, the maker drafts from the standing plan and asks him once a week
  instead of failing. He asked for it as fix 3 of the maker audit (12 Nov), after the maker had failed every
  run since 30 October with nothing made. Until a week's mix is approved on the board, the maker drafts one X
  text post a day from a piece already published (the standing plan's cadence; Instagram, TikTok and YouTube
  need an edition he approved, so they get nothing), keeps the drafts in Control Center only, never in Buffer
  and never handed to release, and raises "This week's mix isn't approved" on his list once that week. Once
  he approves the mix, the next run makes his plan. A past week with nothing left to make is skipped and
  noted. Release, its gates and every wall are unchanged (docs/MAKER.md, "With no approved mix").
- 2026-11-12: Posts are judged by subscribers, and the verdicts change next week's mix. Same ruling as the
  entry below (Ruling, Krish, 2026-11-12: the engine reads subscribers every week and judges posts by
  subscribers, not engagement). The measure job's verdict for a post is now the GA4 sign-ups on its own
  `utm_content` over its first seven days (one works; none on at least 30 visits fails; otherwise
  insufficient with its reason); engagement against the channel median is kept as supporting evidence only.
  A new L0 workflow, `learn.yml` (Sundays 10:30 UTC, before next week's plan is made), judges the latest
  fully measured week that way, joins each post to its lane through the week's derived index, runs `growth.py
  mix learn --verdicts` and commits `lists/mix-learn/for-<Monday>.json` (tallies only), which `growth.py mix
  plan` reads for that week by itself. Nothing posted, sent or spent; no Claude routine and no model call.
- 2026-11-12: The engine reads subscribers every week. His words: "send 3 and 4 to [this session] and then
  once done, you merge to main" (Fix 4 of the subscriber audit). Ruling (Krish, 2026-11-12): the engine
  reads subscribers every week and judges posts by subscribers, not engagement. A tenth PC automation,
  "Growth: subscribers" (Mondays 06:15 New York, `jobs/subscribers.md`), reads last week's Substack
  subscribers in his signed-in browser (total, new by source, and per post and per Note where Substack shows
  it) and records the week's North Star reading through `growth.py run subscribers ingest`; a read that
  cannot be taken is recorded as unknown with its reason. It stands past W46, because Substack has no
  public API. GA4's `sign_up` event name is verified from Control Center's live Events report and recorded in
  `invariants/ga4.json` with where and when; the paid name stays open. Nothing posted, sent or spent, and no
  Substack setting is changed.
- 2026-11-11: Krish instructs the engine from Control Centre, and its state shows there live. His words:
  "Ensure the priorities, obsessions, and next steps for all the growth engines are feeding live to this
  dashboard, and not just in the growth tab. They are responsible for driving the overall success of each
  venture, so make sure I can instruct each one with my next best action and have it get going (as well as
  always understand the current state of play and what's outstanding)." The engine reads his instruction from
  the directive (protocol 1.20.0), acts on it first in the next workspace job, inside the walls, and acks it by
  id (received, started, done or blocked); every report carries its priorities, his quoted aims and its next
  steps. The words of an instruction never reach this public repository or its logs. Every wall, approval and
  spend rule is unchanged.
- 2026-11-11: Dial up the subscriber push. His words: "have it dial up its urgency in getting me new
  subscribers to my substack." The engine was already at U5 with every volume cap at its bound and one
  new subscriber the week before, so he chose three levers (11 Nov): a conversion push, Substack-native
  outreach and raising the volume walls. At U4 and U5 every run spec slot and social package names a
  tagged subscribe route (`subscribe_cta`; lint, preflight and release refuse one without); Acquisition
  prepares a daily batch of one-person outreach drafts (2, 3 and 5 at U3 to U5), leaning on Substack
  recommendation swaps, cross-posts and guest pieces; Substack Notes rise from two to four a day and U5
  engagement taps from 20 to 25. Zero spend, every approval and the ecosystem route are unchanged.
- 2026-11-05: Make Your Mind Up outreach belongs to this engine, not Control Center. His words: "only
  Outreach for MindMake belongs to Control Center, alongside visibility and networking and events and
  partners. Anything to do with Make Your Mind Up growth belongs to the Make Your Mind Up engine. I'll be
  just running Codex sessions, which are connected to all my tools, to enact things like outreach or
  social engagement rapidly in browser or via the connectors." The Acquisition engine owns this show's
  outreach and Engagement owns social engagement; he enacts both in Codex on the exact approved draft.
  Pitches, partners and swaps packs still never go to Control Center (reason reworded in
  engine/cc_loop.py). Supersedes the 2026-10-21 "Outreach belongs to Control Center" ruling for MYMU.
- 2026-10-30: Channel work runs as the seven channel tasks. Krish asked for each of seven saved Instagram
  growth prompts to be its own task for every specialist, and for a process to the North Star. They are
  defined once in ai-harness `contract/channel-tasks.md`; docs/CHANNEL-TASKS.md maps them here, and
  `crew/registry.json` carries each specialist's `tasks`. Every output names the signal it serves.
- 2026-10-30: Krish approves the week's mix once on the board, and Growth fills it (R124). His words:
  "approve the week's mix once, let Growth fill it".
  - Content-engine's Sunday board (content-engine PR #287) shows "This week's mix", the formats Growth
    proposes for each day from its Off-days file (`growth.py mix offdays`), with one press, "Approve
    this week's mix". Growth reads that press from `GET /api/board/<Monday>/pieces` (`mix`), with the
    GROWTH_WRITEBACK_TOKEN secret board tick already uses; release and the maker only read it.
  - That press is now the approval for the derived (filler) lane, in place of his Control Center yes
    on the mix plan. A derived post is made and released only when the press says approved, its
    hash equals the hash of the mix Growth itself proposes for that week (rebuilt from Growth's own
    plan in Control Center: the plan in force, its parts and its slots record), and the post's day,
    concept and channel:format are one of that day's options. Anything outside the mix never goes
    out. No press holds quietly; a press on another hash holds loudly and the summary carries the
    mix to propose again.
  - Every other gate on a derived post still applies: his no on the plan, a stop, a concept he
    amended away, the concept ready and sourced, its mock and claim, the review at its payload,
    copy lint, the channel lock, caps, the reserved series slot, the Pull and route checks.
  - Series (Monday, Wednesday, Friday) go-lives are unchanged: still his per-post Control Center
    go-live.
  - A past piece's repurposed carousel is not in the board's mix (the Off-days file carries the
    filler lanes only), so it is not made or released through the derived lane until Krish says
    whether the mix should carry it.
- 2026-10-29 (late night): Growth speaks Control Center protocol 1.17.0 (R123). Control Center now
  approves a go-live of posts only after a live report says which Buffer channel id is this engine's
  for each channel (control-center #626).
  - Each go-live's own report carries `buffer_channels` (the pinned table in
    `engine/buffer_channels.py`, and the other ventures' ids as denied).
  - The measure report carries `post_metrics`: each sent post's reach, sends, saves, likes and
    comments as Buffer shows them, null when not shown, never zero.
  - The daily report carries `offdays` (growth-offdays/1) when a mix plan is kept, for his
    "Off-day posts: N ready" item.
  - `growth-offday-topup` (his Clear on that item) is accepted and recorded; nothing is owed back, and
    the maker fills free slots on its own schedule behind every gate.
  - Still open: the ", c of d filler slots filled" suffix on the off-day clock line waits on a record
    of which filler slots were filled.
- 2026-10-29 (night): Growth ticks the publish board (R122). Krish: "Now
  that the growth repo takes care of more or less ALL posting, we need the
  growth repo to keep the publish board check boxes update with what it has
  done and when."
  - `growth.py run board tick --deliver` runs after release every 30
    minutes. For each post Buffer shows sent on a pinned channel at the day's
    piece slot (12:30 New York on the series days, or the slot the board
    names), with a native URL on the channel's own host, it posts
    `{day, piece_id, channel, post_url, posted_at, buffer_post_id}` to
    content-engine's `/api/board/<Monday>/posted` (content-engine PR #267).
    Which piece sits on which day, and which boxes it has, it reads from the
    board itself. A replay answers duplicate, so no ledger is kept. Without
    the GROWTH_WRITEBACK_TOKEN secret it says the board is not configured.
  - The sent-post listing now asks Buffer for `sentAt` (read live on
    29 October). Before this, the measure job's production listing never
    selected it, so suspected: every live sent post was skipped. Only the
    tick's own listing asks for `externalLink`.
- 2026-10-29 (night): one Claude scheduled session is allowed, and Apify is a
  ceiling. His words: "make an exception for makeyourmindup", and "bear in
  mind apify is pay as you go, always - we just need to ensure we don't blow
  out Apify API costs really, by learning whats efficient and useful in there
  for us."
  - The exception is exactly one daily session, "Spend Make Your Mind Up's
    prepaid credit share" (`docs/CREDITS.md`), named in `lanes.json`
    `claude_sessions`. It spends inside the share through Control Center's
    connector and publishes nothing. Every other Claude routine still fails
    `check_lanes`.
  - Apify is pay as you go: its share is the most this engine may spend in a
    cycle, never a target. The session reads `get_apify_learnings` first and
    settles each run with its actor, job, results and results kept.
- 2026-10-29 (late): the Mon/Wed/Fri cadence restarts on 2 November, and
  Krish's answers to the Waves 2 and 3 questions. His words: "23rd and 26th
  never went live, they were only finished yesterday and the growth repo needs
  to move them to next week which is where we start publishing the
  mon/wed/fri cadence again. Until then, we will focus on lighting up the
  other formats (carousels, memes, hannah fry style explainers)." And: "move
  what was recorded on 30th to 2nd (it is kind of a follow the money piece).
  and then move 28th to 4th Nov".
  - The schedule: Mon 2 Nov the 30 Oct recording, Wed 4 Nov the 28 Oct
    recording, Fri 6 Nov the 23 Oct piece, Mon 9 Nov the 26 Oct piece (he
    chose this order). Content-engine moves the publish board; Growth
    releases each piece's posts on its new day. Until 2 Nov the series slots
    stay empty and the mix carries the other formats.
  - Other answers: the 24 Oct Muse/Grok video is the 21 Oct piece; the
    6 Oct Launch is not added as a published record; produce-video stays on
    Sonnet ("Sonnet produced the last character.ai one I believe, and it was
    one of the better ones"); no ElevenLabs for the cut gates ("do not use
    eleven labs for this"); the weekly credit budget is Control Center's and
    ai-harness's to set ("this is now handled by ai-harness and
    control-center"); inspirationhouse stays a shared repository ("it has a
    ledger for every venture"); "merge them all" and "apply them all".
- 2026-10-29 (Wave 2, W2.11 and W2.12; Wave 3, W3.3): one local layout, a
  shorter NOW.md and the chat backstop.
  - W2.11 (R120): `config/studio.json` `local_roots` names the repos,
    worktrees and runtime folders; `engine/studio.py` resolves them and a CI
    test refuses a hard-coded folder on his machine anywhere else. Moving an
    existing clone waits on his consent row (W3.4); the handover no longer
    names a folder.
  - W2.12: NOW.md's older status paragraphs and the 27 and 28 October
    entries moved verbatim to `docs/history/LOG.md`; a test caps NOW.md at
    16 KB.
  - W3.3 (R121): a SessionEnd hook (`.claude/settings.json`,
    `scripts/taste_backstop.py`) keeps only his typed lines a local filter
    flags as a correction or a rejection, scrubbed of anything shaped like a
    key, token, address or number, tagged with the venture slug publication, in the ignored
    `.scratch/taste/backstop.jsonl`, each once. Asked how the lines reach
    Control Center when no session holds the key, Krish chose "Local file,
    runner posts". The runner that posts them waits on Control Center naming
    the route for `taste_reports` (brief of 29 October); until then nothing
    is sent.
- 2026-10-29 (Wave 2, W2.9): the off-day lane. His brief: "First posts on
  Tuesday 10 November" and "0 off-day posts land on Monday, Wednesday or
  Friday". Asked in this session which ruling wins, the off-day weekdays or
  the 29 October flood ruling that runs the same lanes every day, Krish
  chose "Mix wins: every day".
  - No weekday ban: the meme, positive news and level-up lanes run every day.
    The brief's Monday, Wednesday and Friday test is dropped; R97's weekday
    line is superseded (`docs/PUBLISHING-AUTHORITY.md`).
  - The mid-week top-up (R118): `growth.py mix topup` gives the next free
    filler slot for one post from a fresh Buffer readback, never the series
    slot, never a day at the lower of the plan's cap and the live cap, never
    a slot taken and never inside release's 90-minute window.
  - The Sunday Off-days section: `growth.py mix offdays` gives two or three
    options a day (format, source, draft copy, share line) as data for
    content-engine's Sunday board, and says which day is short.
  - The clock facts for Control Center: `growth.py mix clock` gives
    offday_stocked (every filler slot ready by Sunday 20:00 New York) and
    offday_slots_filled.
  - Floor never 2, his words of 29 October: "nothing made up, and every
    number credited to its producer." A filler idea whose claim carries a
    figure (money, a share, a multiple, a large count) and no source is
    refused (R119).
  - `calendar/v1.json` keeps its meme rows as V1's own check; mix.json is
    what lays out which days carry which lane.
- 2026-10-29 (Wave 2, W2.8): Growth posts what he approved. From Krish's
  saved Wave 2 brief (plan of 28 October, amended 29 October): "content-engine
  writes `0 Publish/manifest.json` per piece: Drive ids, sha256, order, exact
  copy per channel, alt text, QA state and the approval digest." And for
  metrics: "Shares or sends per reach, and saves per reach, are the snackable
  lane's measures, marked as hypotheses until his own data confirms them."
  And for the engage queue, his 28 October words: "make sure everything is one
  click copiable and the click through goes precisely where i need to engage."
  - The piece manifest (R115): a go-live dispatch may name content-engine's
    manifest by a direct download link and its sha256 (`piece_manifest`). The
    handoff reads it, refuses one that is not passed QA, unapproved or not
    its sha, and holds any draft that is not exactly the manifest's post for
    its channel: words, assets in order and alt text (`manifest_differs`).
    `engine/run/piece_manifest.py`, schema in
    `specs/schema/piece-manifest.schema.json`.
  - One go-live per post: a slot marked `per_item_review` is already its own
    go-live, so a maker that marks every slot gets one decision per post,
    bound to its payload_sha256, Buffer channel id and due time. His No on
    one post before release schedules it (5 to 90 minutes ahead) is the Pull:
    only that post stays a draft. A No after it is scheduled is loud and is
    never unscheduled by the engine; unscheduling is his call.
  - Exact targets (R116): each engage tap on X, TikTok, Instagram or LinkedIn
    opens the exact post or profile, never a feed, search or short link, and
    a LinkedIn reply carries no link (`engine/engage.py`). The queue says
    when its taps run past the 10-minute queue; the daily cap stays
    intensity.json's.
  - Sends and saves per reach reach the measure report (R117), per channel
    per 1,000 reached, with the hypothesis status; a channel that shows
    none says so, never zero.
  - YouTube long-form is a route (`long-video`), unverified until its first
    real post passes as the capability check he approves on its Monday. A
    Substack article is never released (Buffer's Substack channel is his
    Notes profile): it stays a saved draft for his click.
- 2026-10-29 (late): the code renderer draws every post; Codex art-directs
  one visual idea per piece. Krish judged a blind bake-off of three makers
  (the code renderer, Codex and Canva) on the same seven images and picked the
  renderer. Of Canva he said: "Canva feels more like a powerpoint designer did
  it rather than a designer". Then: "the most stunning visual art direction
  I've seen thus far comes from the AI Passports post. I am pretty sure that
  was Codex? If so, we need to find a way of combining strengths". So each
  Saturday `artdirect.yml` has Codex invent one visual idea per piece as a
  piece kit (`render/pieces/`, house colours and fonts only), the renderer
  draws every post from it with its checks as the gate, and his concept
  approval binds the exact mock hashes. Canva is read-only reference. On the
  lane: "keep it in L0", so art direction runs in GitHub Actions though it
  runs a model.

- 2026-10-29 (evening): the prepaid credits share is read, and its spending is
  a procedure. The runner reads `credits` and spends nothing
  (`engine/credits.py`, `tests/test_credits.py`). `docs/CREDITS.md` is how a
  session with the ElevenLabs and Apify connectors spends the share through
  Control Center. Krish chose "Scheduled sessions" for every engine, but this
  repository's 29 Oct ruling allows no Claude schedules, so no schedule runs it
  here until he says which one does.
- 2026-10-29 (later): flood the four short-form channels, approve the idea
  and the mock. Krish: "For Make Your Mind Up I think the engine needs to
  strategize how to repurpose all the previous posts into carousels and
  intertwine them with the memes, positive news pieces, and the other filler
  pieces that we decided on. When it comes to Instagram, YouTube, and TikTok,
  I am more than happy to pump out three or four posts a day on all three of
  those platforms. Same with X and Twitter. I just need to be in control of
  the idea and the mocks and then I'm happy to let you let that engine just go
  for gold. The more we flood these channels right now, the faster we learn.
  Simple as."
  - Approval moves to the idea and the mock (R101). He approves each concept
    (its idea, its one claim and its mock files, bound by concept_sha256)
    once, in the week's mix plan. That yes lets release post every post made
    from it on Instagram, YouTube, TikTok and X with no per-post digest,
    through the same release gate and Buffer channel lock, only while the post
    matches its mock and claim (`engine/concepts.py`). A post that departs is
    held. His no, or a stop on a concept, stops all of its posts. LinkedIn
    stays his click; every other channel still signs post by post.
  - Volume (R102): Instagram, YouTube, TikTok and X take four posts a day with
    a floor of three (`social/channels`, `engine/social.py`). No urgency caps
    them below three; walls, spend and approvals are unchanged.
  - The weekly mix (R103): `growth.py mix plan` turns every past piece into
    carousel concepts, oldest unamplified first, and interleaves them with
    memes, positive news and level-up advice (the 28 October off-day lanes)
    at a ratio of 50, 25, 15 and 10 (`mix.json`), three or four a day per
    channel, no piece twice on a channel in a week. Its concepts go to him as
    one plan proposal; `run new --mix` carries the ready ones into the week's
    spec. `growth.py mix learn` joins each post's What-Works verdict to its
    concept and lane, and the next plan moves a lane one step (`docs/MIX.md`).
  - Review fixes, same day: a concept post also needs a passing review at its
    own payload and room under its channel's four a day across every run; an
    unmatched decline holds every concept post; the signature must name the
    week's mix plan.
  - The readback (R104), same day: in the loop's own run, right after it
    reads his decisions, his yes on the week's mix plan (or his amended
    version) writes `decision.json` `concepts`, `concept_manifest` and
    `stopped_concepts` and the spec signature (`engine/run/decision.py`,
    `growth.py run decide`; fields in `docs/CONCEPT-MANIFEST.md`). A line he
    deletes or changes stops that concept; his no stops them all, for good.
    With no go-live for the week the decision is concept-only: the approved
    plan is the go-live for posts made from its concepts, and any other post
    still needs the week's go-live. The release budget rises to 45 calls for
    about 16 posts a day plus readbacks (`docs/RUN.md`). Built and wired, not
    yet activated.
  - Review fixes to the readback, same day: his no is read before the plan
    file is trusted; an amended version that changes any plan line other
    than a concept's approves nothing; a declined check-in not yet matched
    to its plan holds every concept, and the loop now records stops and
    unmatched declines in the go-live ledger each run; a yes on another plan
    digest approves nothing; every run rewrites decision.json and fails
    closed with the reason in `concept_hold`. The plan states each channel's
    most posts a day, and release keeps under it too.

- 2026-10-29: Buffer stays. Krish: "OK, I will keep Buffer for heartside
  and makeyourmindup for now", and of Full Time: "I can add fulltime when
  ready to launch that, its a while away still". The memo he asked for
  ("it is on you to prove Buffer's ROI to me by then") applied the rule fixed
  on 27 October: Buffer is the only working route for the channels the plan
  needs (every route goes through Buffer, 28 October), the free plan holds 3
  channels against this engine's 8, and Essentials keeps every capability the
  engine uses (Team's approval workflows answered the routines, which are
  gone). Early results (10 Buffer-sent posts, 26 to 29 October) are too few to
  judge either way. The plan purchase is his click.

- 2026-10-29: No Claude routines: the make, plan and watch routines are removed
  under Krish's 29 Oct ruling ('I want zero Claude routines. No Claude
  schedules of any kind in this architecture'); GitHub Actions jobs remain the
  only schedules; making is done by sessions and the PC automations under the
  same walls; the taste procedure moves to docs/TASTE.md.

- 2026-10-29: "At U3 to U5, engines and Control Center may raise volume caps
  up to each repo's existing policy bounds without a signed week spec. This
  is volume only: walls unchanged." The engagement doctrine moves from
  "fewer good candidates beat quota fillers" to as many as clear the bar,
  batched as one copy and open ask on his list (docs/ENGAGEMENT-LOOP.md,
  jobs/radar.md). The backlog (`growth.py backlog`) and the ecosystem route
  on every run spec slot (`ecosystem_cta`) come from the same day's plan.

- 2026-10-29: no content names Krish. Krish, 28 October: "Remember, no
  content refers to Krish, ever. I still see that popping up from time to
  time. Even articles written are not authored by Krish. My face only, for
  assets and the video format." On 29 October he answered the questions it
  raised. Articles speak as "We", the publication; scripts he speaks keep
  "I". Of his personal accounts: "No, personal stays personal", so first
  person stays there, but never his name in the text. Of another person
  called Krish: "Yes, block it", so the name rule has no override.
  - content-engine owns the pattern (`no_name`, copy lint version
    2026-10-29.3, which also adds the `article_body` surface that only the
    name rule reads). This engine re-vendored it unchanged, and its reader
    knows the new surface, since an unknown one raises and holds every
    release.
  - Every public word Growth writes runs it: slot words in run lint,
    captions and alt text in social preflight, words, carried alt text and
    titles in release, drafted pack replies, autonomous audit repairs, and
    each post draft the Control Center loop would propose.
  - The publication's own lanes and proof speak as the publication ("we");
    his personal accounts speak as him ("I"), never naming him
    (`knowledge/COPY-DOCTRINE.md`, `docs/ACCOUNT-VOICE.md`). Buffer channel
    names and account handles are his to change and stay as they are.

- 2026-10-28: built to be sent. Krish: "for the growth repo, think about
  virality in the content, I dont think there is enough of it at the moment.
  that comes from the shareability from one human to another in a "you will
  like this" kind of way. I am not talking about just saying "share this with
  your friends" in the comments, I am talking about ensuring all the produced
  snackable content is likelier to be shared for a specific reason."
  - Every snackable package (meme, carousel, single image, short video, Story,
    Note) declares a share block: a specific sender and receiver, one job from
    a fixed list, the exact DM line the sender would type, the everyday moment
    that brings it to mind and a standalone check
    (`social/schemas/package.schema.json`, `social/share.json`).
  - Generic share calls to action in snackable post copy are refused where
    they open a sentence; three that a true sentence about other people does
    not contain ("share it with your team", "please share", "someone needs to
    see this") are refused anywhere. The share comes from the content, never
    a request.
    Whether text posts, articles and daily and radar drafts are refused too is
    Krish's decision (`share_cta_scope` in `social/share.json`).
  - Each snackable format names its share mechanic in its delivery checks; for
    content-engine's formats it is a proposed hook in Growth's brief, never a
    production standard Growth holds. `hooks.json` gains a share formula, a
    house hypothesis like the rest.
  - A blind send-test reader (`crew/send-test/`) sees only the post, staged
    under blind names, and must name the declared receiver and job before
    Krish sees it. Its answer is bound to that exact revision by
    `request_sha256`, so a revised post needs a fresh reader. A snackable run
    slot carries the same share block, and its review is the send test
    (`docs/RUN.md`).
  - Sends per reach and saves per reach become the snackable lane's primary
    measure in What-Works, house hypotheses until MYMU's own dated data
    confirms them.

- 2026-10-28: Krish approved the plan "Make Your Mind Up: one weekly chain
  that runs on time", and with it these rulings for this engine (his words,
  28 October; approving the plan was his yes to recording them):
  - Growth makes carousels: "take over posting as well as creating new
    assets like carousels". Growth makes derived carousels to
    content-engine's standard. This supersedes the 26 October production
    split for carousels only (`docs/ENGINE-BOUNDARY.md`).
  - Go-live: "Approve each day Monday". Approving a day on the Monday final
    board authorises scheduling exactly those posts; Growth reads them back
    and he can pull each one until its slot (`docs/PUBLISHING-AUTHORITY.md`).
  - Routes: "buffer is connected to youtube and substack". Every route goes
    through Buffer, and each route's first real post is a capability check
    he approves on that Monday. LinkedIn stays his click.
  - Never the Full Time or Heartside channels: release is pinned to this
    engine's eight Buffer channels by channelId, and the other ventures'
    channels in the same Buffer organisation are denied by id.
  - Engagement: "10 min daily queue is fine, add Instagram and LinkedIn to
    this, and make sure everything is one click copiable and the click
    through goes precisely where i need to engage." Still prepared only:
    he submits every reply.
  - Copy: "don't add stupid eyebrow text and asterisks and "generated by
    AI" and "Krish's take" verbal diahorrea like you tend to. This needs to
    feel like a world class media channel". content-engine owns the copy
    lint; this engine vendors it (`vendor/content-engine/copy-lint`) and
    run lint, social preflight and release refuse any copy that hits it.
  - The off-day lane: "I also want the Make Your Mind Up Instagram, TikTok,
    and YouTube Shorts to post on days that are not mon/weds/fri, with
    memes, positive uplifting AI news carousels, or simple valuable advice
    on how to level up with AI ... the growth repo should be accountable
    for this and this should show me quickly for approval, and when I one
    click green light it puts it in the next available slot". And: "I'm
    happy to plan the Tuesday, Thursday, Saturday, and Sunday content
    within the Sunday ideas session if you give me a few options to
    approve as you do the Mon/wed/fri".
  - Rhythm: "record the entire week on a Sunday, but it does not go live
    until the Monday after (8 days later)". Pieces go live Monday,
    Wednesday and Friday of the week after recording.
  Later the same day, on labels: "It's just the ones that
  say "Krish's read" or "illustrative" that are stupid because they add no
  value to the content." content-engine owns the patterns and added both
  (copy lint version 2026-10-29.1, `take_label` and `illustration_label`);
  this engine re-vendored that version unchanged.

- 2026-10-27 (late): the engine reads Inspiration House, robustly, both ways.
  Krish: "Make sure you're wiring into the Inspiration House repository in a
  way that is incredibly robust because that's where I put in videos or
  content. I put it in when I either love the production, it could be a
  template for us, or I like the specific content. I'm always commenting in
  detail on why I like something in there." He approved the plan in which a
  maker may read his production examples (cards he routed to study the style,
  and his form signals) as context for making, never a rule and never to
  judge. `routines/taste.md` is how the routines read his approved rules and
  examples and report back; `tests/test_taste_wiring.py` keeps every judge
  away from taste; the Control Center tool and the Inspiration House rule line
  are briefs in `docs/briefs/2026-10-28-*`.
- 2026-10-27 (evening): three rulings on what the engine may do alone.
  - Standing approval for derivatives: "Derivatives of approved pieces.
    That actually includes Instagram as well as YouTube and TikTok. Once I'm
    happy with the publish board (article, the assets and video recordings),
    you should be able to just go for gold everywhere else. I would say that
    for the first 4 weeks you need to show me before you post. However I
    think you're going to be creating new formats like carousels. The last
    one that went up on Make Your Mind Up Instagram was good but could have
    been better. It wasn't plain English and human and humble enough."
    `invariants/authority.json` holds it as data: the derivative formats
    that post on every channel once he approves a piece's publish board;
    each batch shown to him first through 2026-11-29 (W45 to W48, four
    weeks from the first signed week); carousels, memes, opinion, reactive
    posts and any other new format need his eyes item by item; carousel and
    caption copy passes the plain-English lint (`engine/run/plain.py`).
  - Keys: "Surely we can have a less fragile way of doing this than a
    session engine token ... Give me the bulletproof version of this. Same
    for the cost baseline." No session holds the engine key. Control Center
    traffic runs only from the GitHub Actions runner, which reads the key as
    a repository secret, and every run meters its own cost.
  - Lanes: "set yourself daily autonomous tasks that don't really rely on
    me. Separate your daily autonomous work ... from the things that you
    need my eyes on to just approve versus the things that you need me to
    push manually, like my personal LinkedIn posts that you've drafted."
    `lanes.json` puts every job in exactly one lane: L0 code on GitHub
    Actions (no model), L1 Claude routines (make, plan, watch), L2 his eyes
    (one press in Control Center) and L3 his hands (LinkedIn, the Buffer
    plan, one-time set-up). The nine automations keep running until the W46
    cut-over. `calendar/v1.json` is the V1 posting calendar built on those
    lanes, checked by `growth.py run calendar lint`.

- 2026-10-27 (later still): "apply the Control Center change yourself". For
  this one change only, rule 7 (stay in this repository) is lifted: the
  session implements the GA4 brief in krishanraja/control-center on branch
  `claude/growth-mymu-ga4-engine` (a utm_content and event breakdown in the
  mymu snapshot, and `web_analytics` in this engine's directive, protocol
  1.10.0). Every other Control Center rule still holds.

- 2026-10-27 (later): three more rulings.
  - Google Analytics: "just get google analytics from control center, might
    be easier." Control Center already reads GA4 property mymu
    (G-VC5V9LDE17) daily but does not pass it to engines or break it down by
    `utm_content`. The exact change is briefed in
    `docs/briefs/2026-10-27-control-center-ga4-read.md` (primary route). The
    direct reader stays as an unused fallback with no credentials set.
  - Substack handle: "substack handle should be mindmake". Checked 27 Oct:
    @mindmake already belongs to a Substack profile named Mindmake that is
    neither of the two profiles tied to makeyourmindup (mindmakerlive, the
    owner, and krishraja1). The rename waits until Krish confirms that
    profile is his and frees the handle, or names another.
  - Audit authority: "yes extend". The 2026-10-21 existing-field audit
    authority (titles, captions, descriptions, links, broken profile links,
    subscription-link alignment) now also covers the Facebook Page and
    Threads. LinkedIn stays his own: the engine never edits it. Bio,
    positioning, pins, creative and re-uploads still need his approval.

- 2026-10-27: Krish adopted the reference architecture for this engine
  (`docs/plans/2026-10-27-engine-architecture.md`) and ruled, in one
  question batch and three messages:
  - Channels: he chose to add **Substack Notes** and **Threads**. This
    supersedes the 2026-10-14 "I don't think I need Substack notes" ruling
    and the 2026-10-26 line that Threads is not in scope merely because
    Buffer connects it.
  - Go-live: "Sign the week, but I am likely to want to add in meme style
    instagram and youtube and tiktok posts randomly too, so these need to be
    queued properly even at short notice - I'll have an idea, send it
    through, then the engine will build, show me for approval, and then
    queue and post autonomously. content.krishraja.com can be expanded to
    help me manage all of this stably and reliably with minimal copy
    pasting or manual asking". LinkedIn stays his own final click.
  - Canva: "yes its important you create a FULL brand kit in Canva for
    use, You choose whatever the content-engine is not covering, and gives
    maximum amplification and speed". For that Canva lane only, this
    supersedes `docs/ENGINE-BOUNDARY.md`'s no-parallel-production line;
    content-engine keeps its formats and standards.
  - "you can create the brand kit in Canva with computer use on my PC -
    assets are all in H drive in Ventures folder. you can spin up a cowork
    prompt to do it and I can open the right H Drive folder and log in to
    Canva" (prompt: `docs/briefs/2026-10-27-canva-brand-kit-cowork.md`).
  - Targets: he chose secondary targets (daily followers per channel,
    weekly paid subscribers), proposed after two weeks of measured
    baseline; the North Star stays the one number.
  - "knowing what works and what doesnt is CRITICAL, make someone an owner
    of that, or build a specialist for it in the engine if there is not
    already one": the What-Works Analyst owns it.
  - His aim for the engine: "obsessed with getting this media channel as
    many subscribers on every channel possible, paid subscribers to my
    substack and be my world class social media manager ensuring my use of
    every social media platform is autonomously able to drive up followers
    every single day".
  Nothing in these rulings authorises a new connection, spend or
  automation by itself; those stay his at the time (plan, "Decisions").
  Later the same day: "You have Google Analytics installed already and
  Control Centre can see that. Make sure this is a part of your
  Measurement Specialist." GA4 property G-VC5V9LDE17 runs on
  home.makeyourmindup.ai through Substack's native integration. It is now
  the Measurement Specialist's per-post attribution source, joined on
  `utm_content`; Substack Growth sources remain the North Star source.
  He then offered: "Happy to let you read Google Analytics directly if you
  prefer." The engine reads GA4 directly with a read-only service account
  (Viewer on that one property); the Control Center brief
  (`docs/briefs/2026-10-27-control-center-ga4-read.md`) is kept as the fallback.
  Also that day he connected Substack in Buffer and added the existing
  engine key to the cloud environment for scheduled cloud runs.

- 2026-10-26: Control Center's daily directive (protocol 1.5.0, control-center
  PR #561) now carries `taste`: the voice rules Krish approved or reworded in
  Control Center. `growth.py cc start` prints them as a block headed
  "KRISH'S APPROVED VOICE RULES" and keeps it in `.scratch/cc/voice-rules.txt`.
  The drafting steps of every job (`AGENTS.md`, "His approved voice rules")
  follow them for how a draft is written, never to choose what it is about.
  They never feed `growth.py check`, a rubric, the breakout score, the queue
  or the report. An empty list means none is approved yet and none is
  invented; absent means they could not be read. The engine accepts any 1.x
  directive; the report stays at 1.0.0.

- 2026-10-21 (later): Krish: "surely you can leave notes in the growth
  repos for those engines, do the makeyourmindup one yourself". The setup
  he would otherwise do by hand is now an "Open setup" list at the top of
  `AGENTS.md` for whichever session can do it: scheduling the ninth job,
  and carrying each answer piece's question to AEO-Engine (the `answer`
  job now prints it). The website half of the host checklist was applied
  on www.makeyourmindup.ai in krishanraja/makeyourmindup#23; its status
  is recorded in `docs/CHANNEL_PLAYBOOK.md`.

- 2026-10-21: Krish asked, across his repositories, for a favicon, social
  cards, a GEO and AEO strategy, AI crawler access and a recurring AEO
  "blog" strategy visible to Google and AI (his request as relayed to this
  session). This repository has no website, so the strategy and a host
  checklist he applies himself went into `docs/CHANNEL_PLAYBOOK.md`
  ("Search and AI answers: GEO and AEO"), with a pointer in `PLAYBOOK.md`.
  A ninth job, `jobs/answer.md` (Saturday 09:00, kind `daily`), drafts one
  answer-first piece a week from a real reader question and a published
  piece; `check` enforces its shape and evidence. A planned
  `answer-first-pieces` experiment and an `answer_piece` hook surface were
  added. Nothing is published; the new scheduled task exists only after he
  says "create the automations" again.

- 2026-10-21: Krish approved making the two named recent articles free,
  correcting the About schedule and linking the Muse and Suno Shorts to
  their matching full videos. He then ruled: "disable for now but as we get
  more followers we are going to need to implement a paid benefits strategy".
  Disable automatic archive paywalling for now; retain paid benefits as a
  future owner decision. These exact approvals do not broaden the standing
  weekly repair authority or authorise changing subscription prices.
  Saved YouTube descriptions can be read back in the reopened native-ID
  Studio editor because public watch pages truncate visible link text.

- 2026-10-21: Krish: "I signed in through your browser. Can you use those
  existing sessions so we can get on with the audit?" Reuse the existing
  Codex in-app browser tabs. Do not infer their authentication from a
  separate cloud session or require another login. YouTube Studio native-ID
  matching now joins the public post to its real editor. A proved no-op save
  can retry once after readback; unknown writes still cannot retry.

- 2026-10-21: Krish agreed: "Fix broken profile links and align subscription
  links autonomously, but bring bio, positioning and pinned-content changes
  to me for approval. Let's get going." He also authorised existing post
  titles, captions, descriptions and links, with creative replacements and
  re-uploads held for approval. Weekly audits must inspect actual pages in
  browser. Start with profiles, pins and 30 days; then new posts and older
  ones still getting attention. Target senior business leaders who are
  themselves publicly visible on AI. This narrow ruling supersedes earlier
  blanket browser read-only text, without changing unrelated authority.
  jobs/channel-audit.md uses the conversion slot; growth.py audit checks
  scope, private receipts, interrupted writes and complete-channel windows.

- 2026-10-19: Krish: "all of these growth engines need to be imbued with this
  knowledge". Preserved The Copywriting, Offers and Demand Corpus and its
  summary byte for byte under `knowledge/corpus/`, added both to the
  manifest, and added a test that checks every manifest file's bytes and
  SHA-256. `knowledge/COPY-DOCTRINE.md` applies the corpus to makeyourmindup
  and lists where his rules override it. `PLAYBOOK.md` and the drafting jobs
  (daily, radar, pitches, partners, swaps, conversion, report) read it at
  the drafting or review step. Schedules, automations, the envelope and the
  Control Center protocol are unchanged.

- 2026-10-19: Krish: "make each engine adopt its brief now". The engine
  reports through the Control Center growth engine protocol
  (`docs/CONTROL-CENTER-BRIEF.md`): every scheduled job starts with
  `growth.py cc start` and ends with `growth.py cc finish`, and
  `.github/workflows/control-center.yml` answers the morning
  `cc-growth-directive` dispatch with an offline check and an honest report.
  Development sessions still make no Control Center writes. Posts, pitches
  and asks go to Krish as proposals with their exact words; nothing sends.

- 2026-10-18: Krish: "Make sure the corpus I gave you is stored inside the
  repo as well for future reference if needed." Preserved the three uploaded
  Markdown originals under `knowledge/corpus/` and indexed all four uploads
  in `knowledge/README.md`. The uploaded Word document is byte-identical to
  the existing `knowledge/10k-operating-system.docx`; retained that canonical
  original. The manifest records paths and checksums. Archiving source
  instructions does not activate them or change the operating rules.

- 2026-10-14: no Substack Notes or WhatsApp. Krish: "I don't think I need
  Substack notes or WhatsApp to be honest, right now." (`research.md` still
  describes a Notes pack; it does not run.)
- 2026-10-14: the engine runs from Codex, apart from the content engine.
  Krish: "I'm going to run the growth engines from codex, so ensure the
  growth pack is set up to be fully self contained and a completely
  different system. Content Engine needs nothing to do with it, but Control
  Center certainly does."
- 2026-10-14: the 10K operating system becomes the engine's doctrine.
  Krish: "store as well as properly propogate this knowledge through the
  growth-maeyourmindup repo engine so it is ready to do its job 10/10 from
  day one with browser access to each channel". Stored in `knowledge/`,
  applied in `PLAYBOOK.md`, browser rules in `BROWSER.md`. New jobs:
  partners (the 100-account map and ask ladder) and the front door
  (conversion). Numbers run daily from the dashboards. Every own link is
  tracked. Notes stay off (his 14 Oct ruling).

- 2026-10-15: The AI-visibility check (AEO-Engine) goes fortnightly and is named in AGENTS.md as this engine's visibility measure, read from Control Center. Krish: "happy with the fortnightly AI visiblity check, but I think stuff like that needs to move to the growth-makeyourmindup repo? That is now the dedicated growth engine?" The machine stays in its own repo because it holds model keys and spends; this engine owns reading it.

- 2026-10-17: Krish: "you are not to do any actual work in control-center,
  only pass me a brief once you have completed your work". Complete and
  verify growth-repository changes locally, then provide the handoff.
  This task makes no Control Center writes and no changes to other repos.
  V2 adds evidence records, asset and placement identity, late-publication
  recovery, honest metric windows, relationship events, experiments and a
  shared daily queue. Existing eight schedules remain unchanged.

## 2026-11-13: Threads always targets the publication account

Ruling (Krish, 2026-11-13): "all are done - threads should always post to makeyourmindup".
Current Threads inventory, audit target and release identity now require
`https://www.threads.com/@makeyourmind.up`. The personal account is no longer
the destination. Historical plans and rulings remain as evidence; they do not
override this destination. Existing voice and creative approvals are unchanged.
Buffer must expose the branded account and its verified channel ID before release;
the old personal connection fails the release name check. No connection change or
publication was made by this correction.

## 2026-11-13: branded Threads Buffer connection verified

Krish confirmed the correct Threads connection and instructed: "commit all the new updates to the repo, overwriting all old stale material completely". Live Buffer list and detail reads confirmed @makeyourmind.up connected and unlocked. The engine pins the new channel ID and rejects the old one. Current operating labels, channel-audit tracking instructions and handover are reconciled. Frozen approval payloads and dated evidence remain historical; their former account naming cannot override the current branded target. Connection proof does not establish posting capability or delivery.
