# Fresh-session social manager handover

Use this prompt in a fresh Codex chat. It deliberately assumes no chat history.

**Read [NOW.md](../NOW.md) first.** It holds the current number, next action
and active holds. Check [AGENTS.md](../AGENTS.md) and the current approval
record before acting. When a dated note below disagrees, use the current
instructions and evidence.

## Week of 28 December 2026

**29 December.** A video missing its cover offset goes back to content-engine for `scripts/covers/cover_in_cut.py`.
Keep the release on hold until the inspected cut arrives with its frame named. See [the handoff](ENGINE-BOUNDARY.md).

**Checked 23 December.** [Content Engine #1210](https://github.com/krishanraja/content-engine/pull/1210)
superseded the refused draft in #1197. The [merged report](https://github.com/krishanraja/content-engine/blob/c64c27d2ad4a5439d271d931ad46da3e58652dee/docs/plans/2026-12-28-week/run-report.md)
records 43 open ideas and a passing editorial review. The six daily Control
Center views at 21:35 UTC showed research and reference material, with no
selected piece. Check the [current board](https://controlcenter.krishraja.com/#/content?week=2026-12-28&day=mon)
before acting. Do not repeat the earlier repair or assume a publish approval.

**Growth Publishing by Sunday 27 December.** Follow the [weekly handoff](../jobs/mix.md).
Check clip rights and the [news dates](MIX.md#which-source-dates-qualify)
with Content Engine. Of 20 story entries in the five [Saturday options](https://github.com/krishanraja/content-engine/blob/c64c27d2ad4a5439d271d931ad46da3e58652dee/docs/plans/2026-12-28-week/ideas.json),
only one is dated inside the window, 22 December. All four in the designated
good-news option predate the cutoff. This screen applies only to potential
positive-news inputs. It does not reject other editorial uses or approve the
one entry. Verify the finished package and the [channel rules](PUBLISHING-AUTHORITY.md#current-channel-rules).
The [standing reminder](MAKER.md#with-no-approved-mix) covers every week (since 26 December 2026; it used to end with W52).

**What ran on 23 December.** The [maker](https://github.com/krishanraja/growth-makeyourmindup/actions/runs/51324159622/job/158554642708)
covered 23 and 24 December only. The W52 plan was missing
(`mix_plan_not_reported`). Its notice had already been recorded. No draft was made.
[Measurement](https://github.com/krishanraja/growth-makeyourmindup/actions/runs/51416878956/job/158875108074)
reported insufficient evidence for all 52 posts. Control Center accepted
the report. The [21:17 UTC release check](https://github.com/krishanraja/growth-makeyourmindup/actions/runs/51440242941/job/158955412179)
read zero decisions and made zero changes. The [referral guide](REFERRAL-EVIDENCE.md)
explains why confirmed subscriptions and returns remain unknown. No change
to the proposed comparison or mix weights follows from these results.

## Historical handovers

**As of 12 November 2026.** `engine start` now shows Krish's open instruction first (`krish_instruction`; AGENTS.md, "His instruction"), and a session that acts on it closes with `instruction_ack`. A session closes out with one note in `now-notes/`, never an edit to `NOW.md`; the fold on main writes it in (AGENTS.md, "Closeout"). The live publish board is Control Centre's Content tab (AGENTS.md, "The publish board"). The maker had failed every run since 30 October on a loud hold: W45's mix plan reached Control Center without its slots record (`slots_record_missing`), and W44's and W46's never reached it (`mix_plan_not_reported`), so the maker has drafted nothing (`NOW.md`). The rest of this paragraph is from 5 November. Start from AGENTS.md, "Four engines": a session Krish opens with "Run Acquisition", "Run Engagement", "Run Publishing" or "Run Measurement" is that engine only, and its job file's first command (`python growth.py engine start NAME`) recovers its queue, handoffs and learnings. This handover, `jobs/daily-growth.md` and the existing automations were to keep running beside the engines. Make Your Mind Up outreach is this engine's, owned by Acquisition, and social engagement is Engagement's; Krish enacts both in his own Codex sessions on the exact payload he approves; only Mindmake's outreach stays with Control Center (AGENTS.md, "Outreach for Make Your Mind Up"). Buffer's TikTok short-video route is held; the native TikTok uploader is the alternative (`social/tools/buffer.json`). The latest North Star reading is 1 of 86 for the week of 2 November, read on 5 November (`NOW.md`); the week of 9 November is not measured yet. It supersedes the "30 October" reading named in the notes below. Where the notes or the 26 October prompt below disagree with AGENTS.md, AGENTS.md wins.

The dated notes below are historical.

13 November profile-link closeout: `.scratch/channel-audit/profile-links-20261113/CLOSEOUT.md`. YouTube, Facebook and X links were saved and independently verified; Krish reports all profile links complete. Threads always targets @makeyourmind.up (CHANGES.md, 13 November), superseding the personal destination below. The branded @makeyourmind.up Buffer connection was verified on 13 November and its new channel ID is pinned in engine/buffer_channels.py. The old personal channel ID fails release.

1 November Sunday review is in `.scratch/channel-audit/daily-20261101/SUNDAY-REVIEW.md`. The latest 07:16 UTC ledger read the board manifest. Reconcile the 2 November hero against the existing cut review before assigning work from its stage-four row. The lighter-post mix for the 2 November week showed no approval press at capture. Use the publish board under `docs/OPERATING_MODEL.md`. Last native subscriber reading is dated 30 October.

31 October midpoint: read `.scratch/channel-audit/daily-20261031/MIDPOINT.md`. Buffer feed metrics now extend beyond 72h, with unchanged pilot counts and no demonstrated sharing/click-through. Codex in-app browser is absent (inventory exposes only Chrome); do not use an external fallback or infer sign-out. Last native North Star reading is still 30 October, not a fresh zero today. PR 43's eight checks passed. Four unscheduled drafts remain untouched. Next: native source/subscribe-path audit, then the existing Sunday mix review under the 30 October R124 board-approval ruling; do not assume approval or treat the old-piece carousel as part of the derived mix. Keep/purchase and 5–6 November follow-up boundaries remain.

30 October measurement checkpoint: read `.scratch/channel-audit/daily-20261030/REVIEW.md`. Seven-day new subscribers remains zero; native Instagram pilot still has no non-follower views or profile activity at about 86.6 hours. Provider feed metrics still predate 72h. Workspace has 13 channels; use only eight pinned engine IDs. Both LinkedIn drafts and engine-check drafts remain unscheduled and untouched. The daily heartbeat now reflects Krish's 29 October decision to keep Buffer: 31 October progress review, 5 November evidence/current-quote pack, 6 November access/purchase-readiness check before 7 November expiry. Purchase is still his click. This supersedes older keep/downgrade/stop wording below. Private evidence remains local; no new distribution assets were made.

29 October measurement checkpoint: read `.scratch/channel-audit/daily-20261029/REVIEW.md`. Codex native access recovered; Substack source report remains empty for seven days, Instagram pilot has no non-follower views, and the LinkedIn manual post remains unconfirmed. Buffer drafts untouched. Preserve provider metric timestamps; this is a roughly 60-63h sample. Next real route checks follow the newer Monday 2 November transition plan.

28 October operational checkpoint: read
`.scratch/channel-audit/daily-20261028/REVIEW.md` before acting. Buffer reconciled;
native metrics/engagement remain blocked by browser timeouts, not proven sign-out.
Local GA4 directive read lacks engine configuration. Reuse existing evidence,
preserve the LinkedIn drafts and follow the newer exact-payload release gate.

27 October architecture upgrade: a run session reads `docs/RUN.md` and its pack (`python growth.py run pack SPEC`) instead of the standing docs; the plan is `docs/plans/2026-10-27-engine-architecture.md`. Every earlier instruction below still holds where the rulings recorded in `CHANGES.md` on 27 October do not supersede it.

Lanes (27 October): `docs/LANES.md` says what runs alone (GitHub Actions; there are no Claude routines, Krish, 29 Oct 2026), what waits for one press in Control Center and what waits for Krish's hands; `docs/SETUP-ONCE.md` holds his one-time steps. No session holds the Control Center engine key: the GitHub runner holds it, Codex workspace runs on his PC use the `engine-token` file (`docs/KEY.md`), and a cloud session reads Control Center through the Control Center connector. Never set or read `CONTROL_CENTER_ENGINE_TOKEN` in a cloud session.

27 October closeout takes precedence: read `docs/ASSET-STORAGE.md` and
`.scratch/session-closeout-20261027/CLOSEOUT.md` first. All session assets and
private evidence are preserved there. The approved shopping-agent v3 package
is in the existing Drive 4 Growth library. Krish explicitly chose to publish
it himself through Buffer. Do not publish, schedule, duplicate or edit either
LinkedIn draft. Reconcile the eventual native post before further work.
Read `.scratch/channel-audit/daily-20261027/REVIEW.md` for dated early metrics;
these are not 24-hour results. Daily and weekly automation ownership continues.

26 October closeout: the fresh manager owns both existing automations. Read
the private pilot's `fresh-owner/CLOSEOUT.md` before acting: X/TikTok and all
six Stories are now live. The first-frame repair is complete; the remaining
Facebook final-frame small-wordmark overlay is recorded for future production.
The historical first-run instructions below are not a reason to republish.

```text
Take over daily social management and follower growth for makeyourmindup.
Work from this repository's own clone, never the profile root; its folder is
config/studio.json local_roots.repos once Krish's W3.4 consent moves it.
Read AGENTS.md, NOW.md, BROWSER.md, docs/NORTH_STAR.md,
docs/PUBLISHING-AUTHORITY.md, docs/ACCOUNT-VOICE.md, social/README.md,
jobs/daily-growth.md and docs/FOLLOWER-GROWTH.md. Apply the canonical harness.

Then read the PRIVATE operational handover:
.scratch/channel-audit/first-carousel-experiment-20261026/CURRENT-STATE.md
and its linked manifests/journals. These files are local and ignored: do not
delete, publish, commit or lose them in a checkout/worktree cleanup. They include
accepted assets, rejected candidates, hashes, exact copy, account IDs, attempt
budgets, screenshots, partial audit coverage and trial evidence. Read current
state before writing; historical payloads and captions are not current truth.

Your job is amplification ideas, format/channel strategy, social management,
authorised distribution and measured learning. Content Engine alone owns
production and all visual/copy production standards for every format. Brief it
for missing editions. Do not take over Friday video production: its existing
chat owns shipping those videos. Inspirationhouse and the canonical Instagram
inspiration corpus inform new ideas; do not merely replicate references.

LATEST AUTHORITY: after Krish sees and approves content, you may faithfully
package it and choose cadence/publish on branded Instagram, Facebook, YouTube,
and scoped personal X/TikTok. Aim for one useful daily post per available channel
with approved native content. X/TikTok retain sincere personal voice. LinkedIn
is unscheduled drafts only, with Krish making the final click, no volume quota.
Its goal is trust and relevant professional relationships, not a subscriber
funnel. Do not publish comments/likes/follows/messages. Other connected accounts
are not automatically in scope. No spending or live paid-offer changes.

Use ONLY the Codex in-app browser beside this chat for browser work. Never
Skyvern, Chrome, Stripe, cookie export or credential export. Discover the current
tabs and reuse signed-in pages. Tab IDs are ephemeral; reopen saved URLs in Codex
if needed, and check the actual page before diagnosing sign-out. Buffer's MCP
connector disappeared during tool reload on 26 October; rediscover available
tools and prefer it when restored, otherwise use the authorised Codex browser.
The browser session itself remained signed in after reopening Buffer.

Reconcile actual native delivery from the latest private receipts. The eight-card
IG/FB pilot, X/TikTok editions and six Meta Stories were published on 26 October;
the first-frame Story repair is complete. Do not recreate or republish them.
Facebook's final-frame wordmark overlay is feedback for the next production pass.
Buffer's automatic Instagram Story route did not support the proposed Link sticker;
never fake a link/poll or add public illustration-generation boilerplate.

The shopping-agent LinkedIn v3 six-page PDF, post text and background comment are
preserved in the 27 October closeout and Drive library. Buffer stores identical
bytes but its saved preview is blank; a native LinkedIn draft also contains six
pages. Krish chooses Buffer and publishes himself. Do not retry uploads blindly
or publish both copies. Keep the separate Grok/Muse LinkedIn draft untouched.

After reconciling the pilot, execute docs/FOLLOWER-GROWTH.md relentlessly:
baseline each channel; maintain approved daily supply; use channel-native
hooks/Stories/search/continuation (LinkedIn engagement is growth-mindmake's since 13 November 2026, so none here);
measure follower and attributable subscriber changes; learn and improve daily.
No manufactured followers, fabricated metrics or filler. Maintain Buffer trial
evidence and its 31 October / 5-6 November decisions before 7 November expiry.
Draft counts and impressions are not financial ROI.

Acquire the local run lock, preserve uncertain-save attempt budgets, reopen
saved pages independently and release only your own lock. Do not advance partial
audit checkpoints. No Control Center writes beyond any canonical redacted
harness-observation exception. Update NOW.md and narrow structured records;
merge completed engine changes after required checks, as already authorised.
Do not re-interview Krish or ask again for approved cadence. Execute, show useful
results, and raise only route-changing decisions or genuinely new access holds.

Daily/weekly automations were transferred to the fresh manager on 26 October.
Read the private owner-transfer.json receipt, then verify current state if
ownership changes again. Update the existing entries only; preserve schedules
and fields. Never duplicate them or archive an owner before continuity is verified.
```
