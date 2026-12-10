# Krish's own accounts: who drafts, and the gate

Status: Current
Owner: Krish Raja
Last verified: 2026-12-10

Source: the personal social media plan Krish locked on 10 December 2026
(https://claude.ai/artifact/HkL8VC7PM3nnBD9iCwB4JN). It covers his own accounts, which post in his name, never the
brand's: X @TheRealKrisho, TikTok @therealkrisho and LinkedIn /in/krish-raja. Krish, relayed by the coordinating
session on 10 December 2026: "I'm going to be incredibly precious about my voice and tolerate absolutely nothing that
is unacceptable."

## Who does what

| Account | Drafts the words | Runs the channel |
|---|---|---|
| X @TheRealKrisho, one post a day from 14 Dec 2026 | content-engine | this engine: each post saved in Buffer as a draft that waits for Krish's approval, 7 slots a week (decision 20, `engine/buffer_channels.py`); Krish approves the week in one sitting and writes his own replies |
| TikTok @therealkrisho, three videos a week from 14 Dec 2026 | content-engine (scripts and captions) | Krish records and uploads natively in TikTok; never Buffer (decision 20); this engine measures |
| LinkedIn /in/krish-raja, two posts a week from 22 Dec 2026 | growth-mindmake | growth-mindmake; Krish publishes by hand |

Why content-engine drafts X and TikTok: the one-engine ruling of 26 November 2026 gives content-engine every asset and
every caption, and this repository writes none (`docs/ENGINE-BOUNDARY.md`, R132). Content-engine already owns the
script rules these videos need (SCRIPT_CLOSE, SCRIPT_CLOSE_LINE and LISTENING). Writing in Krish's name changes who
approves, not who writes. LinkedIn stays with growth-mindmake (Ruling, Krish, 2026-11-13).

## The question every post serves

In public, Krish owns one question about AI in media, entertainment, sport and creative work: who did which bit? Each
week one story is told three ways in his own first-person voice: a TikTok reveal, a thread on X, a LinkedIn teardown.
He is willing to take a side. makeyourmindup keeps reporting and never names him.

## The gate

A draft reaches Krish only after all four steps.

1. **Source.** Every number, quote and event traces to a source on file, given beside the draft. Every first-person
   moment is one he did or gave us. Nothing is invented.
2. **Voice check.** Control Center `check_voice` on the channel (`x`, `linkedin`, or `script` for a TikTok script and
   `caption` for its caption). On a hard fail, rewrite only the sentences it names and check again. A draft that fails
   twice is dropped. The score (distance) and fixes sit beside each draft.
3. **Hand checks.** The machine misses these, so a person or agent reads for them:
   - no "Not X, Y" in either order, including "X, not Y" and "it's not X, it's Y";
   - no rhetorical question outside LinkedIn;
   - no list of three by habit;
   - no joke at a person;
   - no invented scene or premise;
   - no Mindmake on X or TikTok; no makeyourmindup on LinkedIn;
   - never Krish in the third person;
   - none of what his saved posts do that his voice does not: launch hype ("It's wild"), a borrowed quote over a pile
     of links, or a giveaway as the call to action.
4. **Krish approves every post.** Each edit or word he gives is sent verbatim to the taste engine
   (`report_to_taste_engine`, kind `krish_words`, lane `voice`).

Two rules sit on top:

- **Silence beats a bad post.** If nothing passes, nothing posts.
- **The cadence drops before the bar does.** The drafters' number is the share of drafts Krish approves unchanged,
  counted from the first draft and reported weekly. If an account's share is under half by 31 January 2027, that account
  posts less until it recovers.

## Channel rules

- **X.** One post a day as Krish, no link in the post, no rhetorical question, no Mindmake. Once a week that day's post
  is the teardown as a short thread. Bio link: `makeyourmindup.ai/go/subscribe?from=mym&src=x-bio`.
- **TikTok.** The reveal: a song, ad, clip or sports moment people know, then what the machine did and what people did,
  with his face or voice. About a minute (question 7 decides 45 to 90 s). Follows content-engine's SCRIPT_CLOSE and
  LISTENING rules; "who did which bit" may sit in the close. Caption 50 to 150 characters, in the words people search
  for. No Mindmake. Bio link: `makeyourmindup.ai/go/subscribe?from=tt&src=bio`.
- **LinkedIn.** Post 1 is the teardown: the week's story taken apart into who did which bit, which tools, what it cost
  or saved, and the decision it puts in front of a leader. Post 2, if Krish says yes to question 6, is the builder's
  note: one thing he built, broke or measured with AI and the rule he took from it, from a real artifact he gives;
  never invented. Mindmake only in his profile or a P.S., never makeyourmindup. Link:
  `mindmake.co/ai-brain?from=ask&src=li-bio`.

## Text for the other two teams

This repository cannot change content-engine or growth-mindmake (AGENTS.md, rule 7). The two blocks below are written
to be pasted into their instructions by a session working there.

### For content-engine (its AGENTS.md)

> **Krish's own X and TikTok (personal social media plan, locked 10 Dec 2026).** Content-engine drafts Krish's own X
> posts (@TheRealKrisho, one a day from 14 Dec) and TikTok scripts and captions (@therealkrisho, three a week from 14
> Dec), in his first-person voice, on one question: who did which bit? growth-makeyourmindup only runs the channels.
> Every draft passes the gate in growth-makeyourmindup `docs/PERSONAL-ACCOUNTS-GATE.md` before Krish sees it: sources
> on file, `check_voice` (x, script or caption; one rewrite of the named sentences, then drop), the hand checks, then
> his yes, with his words sent verbatim to the taste engine. Silence beats a bad post. No Mindmake on either account.

### For growth-mindmake (its AGENTS.md, beside the personal LinkedIn ruling)

> **The gate for Krish's LinkedIn (personal social media plan, locked 10 Dec 2026).** Two posts a week from Tue 22 Dec:
> the teardown, and the builder's note only with Krish's yes to question 6 and a real artifact from him. Every draft
> passes four steps before he sees it: every number, quote and event sourced on file and every first-person moment one
> he did or gave; `check_voice` on linkedin, rewriting only the named sentences once and dropping a second fail, with
> the score and fixes beside the draft; the hand checks (no "Not X, Y" in either order, no list of three by habit, no
> joke at a person, no invented scene, no makeyourmindup, never Krish in the third person, no launch hype, no borrowed
> quote over links, no giveaway as the call to action); then his yes, with each edit sent verbatim to the taste engine
> (krish_words, voice). Silence beats a bad post. The drafters' number is the share approved unchanged, reported
> weekly; under half by 31 Jan 2027 means fewer posts. Mindmake only in the profile or a P.S. This repository is
> public: no live names and nothing from Mindmake's never_publish list.
