# makeyourmindup.ai: discoverability by search and AI engines

Krish, 26 November 2026: "make sure that this page is the most discoverable page by search engines and AI engines and hand growth the job of improving that from there over time. Feel free to co-opt the Answers engine for this too."

Growth owns this from 26 November 2026. The site itself lives in the `makeyourmindup` repository and its daily news in content-engine's hub; Growth measures, asks and proposes, and changes the site itself only through the narrow pull requests in "Site fixes by pull request" below (AGENTS.md rule 7). It moves the North Star through discovery: a reader who finds a desk, an edition or the Creative 24 from a search or an assistant answer, and subscribes.

## What is live (1 December 2026)

- **The front door.** The homepage leads with "Today, in three", each story with a question to sit with picked by content-engine's curation judge; on phones it is the card edition; a first-visit splash reads "Brain Food for visionaries and creatives"; Brain Food sign-up is one step from every screen (makeyourmindup #73 to #77). The daily Edition stalled from 27 Nov to 1 Dec 2026; the weekly reading now flags an edition more than two days old (`engine/run/discoverability.py`, `STALE_DAYS`).

- **Pages.** Dated editions at `/edition/YYYY-MM-DD` (the first automatic one is 27 November, 06:00 UTC), six desks (`/music`, `/film-tv`, `/gaming`, `/sport`, `/publishing-media`, `/art-design`), `/creative-24` (a schema.org Dataset), `/editions`. makeyourmindup #57.
- **Discovery files.** `sitemap.xml` (every edition date), `news-sitemap.xml`, `/edition/feed.xml`, `llms.txt` and `llms-full.txt`, and a `robots.txt` that names and allows every AI crawler.
- **The apex redirects to www.** `makeyourmindup.ai` answers 308 to `www.makeyourmindup.ai`, and every canonical, sitemap URL and feed link uses `www`. Keep it that way.
- **Search consoles.** Search Console has held makeyourmindup.ai as a verified Domain property since 25 September 2026, which covers `www`, the apex and `home.makeyourmindup.ai`. Bing Webmaster Tools verified `https://makeyourmindup.ai/` on 10 November 2026, and Control Center's Bing key already reads it. On 19 November Search Console warned of "Page with redirect" and "Duplicate, Google chose different canonical than user" for pages in a submitted sitemap; its indexing report names the pages. Control Center's Search Console service account has no access to the property yet, so its daily read holds no Google rows for the publication.
- **answers-engine's six site gates**, checked by hand on 26 November against the live site: `www.makeyourmindup.ai` passes all six (both bot gates, home page 200, server-rendered, one H1, sitemap present). `home.makeyourmindup.ai` is Substack's page and has no H1 on its home page, which Growth cannot change.
- **IndexNow.** The site's `POST /api/indexnow` (guarded by `INDEXNOW_SECRET`) submits the day's edition, the home page and the desks. content-engine #987 calls it right after the 06:00 UTC edition saves. Both secrets were set on Krish's yes on 26 November: one shared value, stored as sensitive in each Vercel project's production environment (`INDEXNOW_SECRET` on makeyourmindup, `MAKEYOURMINDUP_INDEXNOW_SECRET` on content-engine). Each project reads it from its next production deploy. A refused or failed call is logged as `failed` and never stops the edition.

## The weekly reading

`.github/workflows/discoverability.yml` runs `python growth.py run discoverability --deliver` every Monday at 07:41 UTC and reports to Control Center (run id `makeyourmindup:<date>:discoverability`):

| Part | Objective keys | Source | Served today? |
|---|---|---|---|
| Pages submitted | `sitemap_pages` | the live sitemaps | yes |
| Pages in Google, pages in Bing's index | `pages_in_google`, `pages_indexed_bing` | Control Center's search signals | not yet: `docs/briefs/2026-11-26-search-signals-for-growth.md` |
| Impressions and clicks by desk | `search_impressions`, `search_clicks`, by-desk activity line | the same | not yet |
| AI citations by engine | `ai_questions_asked`, `ai_cited_first`, `ai_cited_any`, by-engine activity line | answers-engine's research, the directive's `ai_answers` | once AEO asks the publication's questions |
| New subscribers from search, AI and the site | `subscribers_from_search`, `subscribers_from_ai`, `subscribers_from_site` | the directive's `subscribers`, by Substack's own label | yes, when Control Center has read Substack's notices |
| AI assistant visits | `ai_visits` | GA4 source rows in `web_analytics` (the Substack host) | yes |
| Markdown copies and llms.txt | activity line only: desk and newest edition pages with a `text/markdown` alternate, and with an `llms.txt` entry | public GET of each page and of `/llms.txt` (`markdown_part`) | yes, counts only |

A part that is not served is unknown with its reason, never zero. The numbers live in Control Center only: this repository is public, so its log says which parts were read and never a number. Read a past week with `GET reports/<run id>`.

## Improving it over time

Each is a proposal to Krish, or, for the three site fixes below only, a pull request in `krishanraja/makeyourmindup`. Words on the site go through `check_voice`.

1. **Desk titles and descriptions from real queries.** Once Search Console rows flow, take each desk's top queries by impressions over 28 days. Where a desk is shown for a query its title does not say, propose one new title or description for that desk, one change at a time, and read it again four weeks later.
2. **Internal links from the pieces to the desks.** Each Substack piece on `home.makeyourmindup.ai` that covers a sector links to that desk. A link from a high-traffic piece is the cheapest way to get a desk crawled and ranked.
3. **Earned links to `/creative-24`.** The index is the site's one citable data asset. Offer it, with its method, to writers who cover creative-industry stocks; a draft goes to Krish and nothing is sent without his yes.
4. **`llms.txt` current.** It carries the day's stories from the hub, so it stays current as long as the edition runs. The weekly reading flags the sitemap's newest edition when it is more than two days old; check `llms.txt` against it.
5. **answers-engine.** Its research runs fortnightly. Each run audits the publication's hosts and asks the questions Krish approved (`config/ai-answer-questions.json`). Its site fixes are acted on here, or by pull request in the site repository when they are one of the three below; any other fix is a proposal to Krish. A win kit is a strategy ask and needs Krish's yes before a page ships for it.

## Site fixes by pull request (Ruling, Krish, 2026-12-15)

Krish's "do all the rest" approved this, and AGENTS.md rule 7 records the same exception: Growth may open pull
requests in `krishanraja/makeyourmindup` for AEO site fixes, and only these three:

- a Markdown copy of a page (`text/markdown`) carrying the page's own words, the same words and nothing added;
- an `llms.txt` entry for a page that is live;
- an alternate link (`<link rel="alternate">`) from a page to its Markdown copy.

Nothing else outside this repository: no copy, design, title, description, schema, redirect or setting change in the
site, and no pull request in content-engine, Control Center or any other repository. A fix that is not one of the
three is a proposal to Krish. The weekly reading's Markdown part counts what these change. A merge in the site
repository publishes the site, so merging stays Krish's decision: the pull request carries the `keep` label, so it never merges itself, and he merges it.

## Off-site citation routes (Ruling, Krish, 2026-12-15)

`cc start` writes answers-engine's win kits into the ignored `.scratch/cc/ai-answers.txt`. Its section
"Off-site candidate targets for Acquisition" lists the third-party pages assistants cite first for
a buyer question the publication loses, each with its route and the job that drafts it
(`engine/ai_answers.py`, `candidate_targets` and `desk_for`):

- `comparison_inclusion` and `guest_piece` go to `jobs/pitches.md`; on a newsletter, to
  `jobs/swaps.md` as a newsletter recommendation or swap.
- `listing` and `correction` stay with Acquisition (`jobs/acquisition.md`): a directory entry Krish submits, or a factual correction
  to the page's owner.
- `answer_thread` goes to Engagement with `commission_comment`, in the publication's voice.
- An older kit with no route is judged by Acquisition from its host and source type.

A candidate is a source to research, never a list to send to. Each becomes at most one draft for
one named person who made or edits that page, citing something they made, with no follow chasing
(rule 5). No placement is bylined by Krish (R100): a guest piece is house-bylined, unbylined or
data-led. The route, the page and the reason it wins are evidence for `fit_evidence`, never proof
of access. Candidate words stay in `.scratch/`; committed records carry counts and digests only.

**Placement notes, prepared for his send (Ruling, Krish, 2026-12-15).** `cc start` also writes the ignored
`.scratch/cc/placement-notes.json` (`engine/ai_answers.py`, `placement_notes`): the candidates a one-person note can
serve, a page AEO names by address on the `comparison_inclusion`, `listing`, `guest_piece` or `correction` route (an
answer thread stays Engagement's comment). The pitches, swaps or acquisition job drafts at most one note per page, to
the one named person who edits it, citing something they made, in its local envelope with metadata placement
`aeo-placement-note`, the candidate's `aeo_candidate`, a `byline` of `house`, `unbylined` or `data_led`, and the
note's `parts`. `growth.py check` refuses it unless `outreach_errors` passes on the parts and each part is in the
draft word for word, the target is the candidate page, one digest names its recipient, it cites evidence from that
page's site, and no part but the introduction names Krish (`engine/engines/acquisition.py`,
`placement_note_errors`). `check_voice` on channel `email` comes before the envelope, as `jobs/pitches.md` says.
The engine never sends one: Krish sends from his own session, on the exact draft he approves.

## Rules

- The site never names Krish, mind/make or CTRL. No badges and no em dashes, British spelling.
- Nothing is sent, published, posted or spent, and no account setting is changed, without Krish's yes for that action. Setting a secret, adding a DNS record, submitting a sitemap and starting a paid AEO run each need it.
