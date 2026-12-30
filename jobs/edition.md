# Job: edition (the weekly edition's Substack step)

Ruling (Krish, 2026-11-25): the publication sends one email a week, Brain Food (named by Ruling, Krish, 2026-12-01:
"Agreed with Brain Food"; content-engine's folder label stays "makeyourmindup weekly"), every Saturday at
08:00 New York, and nothing is sent until he presses Approve for send on the edition. His words, taking every
recommendation of the weekly edition design: "Yes take all recommendations - but Claude now in charge of Buffer
scheduling not Codex". On the follow-up the same day he chose "Codex, Substack step only": Buffer's Substack
channel posts Notes only, so the edition is built and scheduled in Substack's own editor, and that one step is
Codex's. Everything in Buffer, the Saturday Note included, is Claude's (`AGENTS.md`, "Claude and Codex: who does
what"; `docs/PUBLISHING-AUTHORITY.md`, 25 November 2026).

content-engine writes the edition; this job never writes a word of it. It turns content-engine's edition package
into a Substack draft, schedules that draft once Krish has approved exactly that package, and reads back that it
went out.

**v5 (Krish, 26 Nov 2026).** Read `docs/V5-REBRAND.md` first, section 5 above all: the Saturday email is real text
and real links, its only pictures are the photos and the sign-off, each with alt text, and nothing sends until Krish
has said the Substack branding is finished (he did on 30 December 2026). Where a line below disagrees with that file, that file wins.

## Where and when it runs

Codex on the worker, as the `agent` user in `~agent/work/growth-makeyourmindup`, driving the worker's signed-in
Chromium (`BROWSER.md`, "The worker's Chromium"). A Claude session starts it with `scripts/codex_thread.mjs`,
names the session to Krish and checks what it reports (`AGENTS.md`, "Make Your Mind Up runs on the worker").

| Part | When (New York) | What |
|---|---|---|
| A. Draft | Friday, about 19:00 | Build the Substack draft from the package, send Substack's test email to the publication owner only, read the draft back. |
| B. Schedule | Saturday 07:30 | Schedule the draft for 08:00 with "Schedule time to email and publish", only on his press bound to the package's sha256. |
| C. Read back | Saturday 08:30 | Read back that the edition was published and emailed. |

**Not running yet.** No automation runs this job until Krish turns it on. `automations.json` has no field that
holds an entry switched off, so the three runs are not listed there; `lanes.json` names this job with source
`worker` and status `off-until-krish`. When he turns it on, a session adds them to `automations.json` (names
"Growth: edition draft", "Growth: edition schedule" and "Growth: edition read-back"; prompt "Run jobs/edition.md,
part A as AGENTS.md says", and so on), moves the `lanes.json` entry to `automations.json`, and creates them on the
worker as "When Krish says: create the automations" in `AGENTS.md` says.

## The walls

Read `BROWSER.md` first. Its never-cross list binds except for the three acts this job names: typing the package's
own words into one Substack draft (a new one, or the edition's draft that already exists), sending Substack's test
email to the publication owner, and scheduling that one post after his press. Nothing else.

- **No press, no schedule.** Schedule only when the board's edition item shows Krish's Approve for send bound to
  exactly the sha256 recorded in part A. No press, a press bound to another sha256, or a press you cannot read:
  nothing is scheduled, and the record says why.
- **Never publish now.** Never "Publish now", "Send now" or "Send to everyone now". The only send this job makes is
  "Schedule time to email and publish", for 08:00 New York on the edition's Saturday.
- **Never edit a sent post.** Once a post has gone out, or is scheduled and it is 07:55 New York or later, leave it.
- **Never touch Buffer.** No Buffer page, no Buffer connector, no Note. The Saturday Note is Claude's.
- **No upload: the pictures are Krish's to place.** The worker browser's upload tool refuses every local file path,
  so Codex uploads nothing. Each piece goes in as Substack's own post card (paste the piece's tagged link; the card
  shows its cover); every other line is text and links; the email header is the one set once in Substack's email
  settings. v5 puts pictures in the email (the photos and the sign-off, each with alt text: `docs/V5-REBRAND.md`,
  section 5), so part A builds the text and links, then records each picture slot it left empty, with the alt text
  the package gives it, for Krish to place (`images_pending`). Part B schedules nothing while the draft lacks any of
  those pictures or its alt text (`images_missing`).
- **Only the package's words.** Type nothing that is not in the package. makeyourmindup never names Krish,
  mind/make, Mindmake or CTRL, with one exception (Krish, 26 Nov 2026; `docs/V5-REBRAND.md`, section 3): the
  Saturday email carries his handwritten opener and a signed footnote, signed "Krish", with his signature, his
  headshot, krishraja.com and one line that links mindmake.co. Those come only from the package and nowhere else:
  this job never writes, adds or completes them. His headshot and signature files are private: never commit them or
  copy them into a shared folder.
- **Nothing sends until the Substack branding is finished.** Krish, 26 Nov 2026: "send nothing until all this is done"
  (`docs/V5-REBRAND.md`, section 5: the email banner is the one masthead on every email). Until
  that section records, in a dated line with Krish's words, that the publication's Substack branding is finished (the one
  form is in "Readiness" below, check 2), part B schedules nothing and records `branding_not_finished`. Part A may still build the draft and send the test email to the
  owner: neither reaches a subscriber.
- **Test email to the owner only.** Use Substack's "Send test email" as it fills itself for the signed-in owner.
  Never type an address and never add a recipient.
- **No settings, one exception.** Never change a publication setting, a section, the email header or footer, the
  welcome email, a recommendation, the referral programme or a price. The one exception is the edition post's own
  audience. Krish, 26 Nov 2026: "substack weekly should be sent to ALL subscribers". That is Substack's audience
  **Everyone** (every subscriber, free and paid, by email; anyone on the web), with "Send via email and Substack app
  inbox" on. A new post here starts as "Paid subscribers only", which would email only paid subscribers. So part A
  sets Everyone and reads it back, and part B schedules nothing on any other audience.
- **No secrets.** Never read, copy, store or print a cookie, a password, a login code or a session token. If
  Substack asks you to sign in, stop and record `signed_out`: Krish signs in himself.
- **No Drive, no ai-harness, no board writes.** Codex never writes to Google Drive or ai-harness. It records what
  it did in the ignored `.scratch/edition/` and hands it to the Claude session, which checks it, ticks the board
  and files what needs filing.

## The record

One file per edition: `.scratch/edition/<edition_date>/record.json`, never committed. It holds `edition_date`,
`package_sha256`, `draft_url`, each part's `at` (with its offset) and `outcome`, the scheduled time as the page
showed it with its zone, that time in New York, and `post_url` and `sent_at` (the send time Substack shows, with
its offset) once published. Outcome codes: `draft_built`,
`draft_changed`, `images_pending`, `images_missing`, `branding_not_finished`, `not_ready`, `no_package`, `package_refused`,
`no_press`, `press_mismatch`, `press_unreadable`, `too_late`, `scheduled`, `schedule_mismatch`, `wrong_audience`,
`published`, `not_published`, `editor_changed`, `signed_out`, `browser_unavailable`. Every part ends with a final
message of three lines: the edition date, the outcome with its reason, and the draft or post link.

## Readiness: the four send preconditions

Before anything is scheduled, four things must hold. One command lists them for a Saturday, each as ready, not
ready or unknown, with the one thing that closes it:

    python3 growth.py run edition readiness --date <edition_date> --item .scratch/edition/<edition_date>/card.json

(`--live` instead of `--item` reads the card itself where Growth's key, `GROWTH_WRITEBACK_TOKEN`, is set: one GET,
never a write. `--json` prints the same list as data.) It exits 0 only at 4 of 4. Missing evidence is never a pass:
a record that cannot be read is unknown, and unknown is not ready. Run it on Friday so Krish sees the list before
part A, and again at the start of part B. Nothing is scheduled below 4 of 4.

1. **The live banner** (`docs/V5-REBRAND.md` section 5: nothing sends until the Substack branding is finished). Krish
   places the masthead as the email header himself: this job uploads nothing and changes no setting. A browser
   session then reads, and only reads, the publication's email settings on `home.makeyourmindup.ai`, compares the
   header with `site/email-banner.png` in makeyourmindup's brand kit, and saves `.scratch/edition/banner-read.json`:

       {"schema": "edition-banner-read/1", "read_at": "<ISO time with its offset>",
        "page": "https://home.makeyourmindup.ai/<the settings page it read>",
        "header_is_live_masthead": true, "compared_with": "<the file it compared against>"}

   Ready only when read within the 7 days before 08:00 New York on the edition's Saturday, on that host, saying
   what it compared against, with `header_is_live_masthead` true. A header that is not the masthead is not ready.
2. **The dated section 5 line.** When Krish says the Substack branding is finished, a session adds exactly one line to
   section 5 of `docs/V5-REBRAND.md`, his own typed words in the quotes, in this form and no other:

       - **Substack branding is finished:** Krish, YYYY-MM-DD: "<his words>"

   Never on a session's own judgement, never paraphrased, never dated after the day he said it. This is the line
   part B's branding gate reads (the walls, "Nothing sends until the Substack branding is finished").
3. **The edition job's `lanes.json` status.** Not ready while `lanes.json` holds this job `off-until-krish`. The three
   edition automations ("Growth: edition draft", "Growth: edition schedule", "Growth: edition read-back") wait in a
   pull request labelled `keep`, which only Krish merges; then a Codex session creates them on the worker ("Where
   and when it runs" above).
4. **The Saturday card's package sha256.** Part A step 2 saves the package's exact bytes. Save the card too: the
   week's edition item, `GET /api/board/<Monday>/edition` on Growth's key, to
   `.scratch/edition/<edition_date>/card.json`. Ready only when the package is `content-engine-edition/2` for this
   Saturday, the card's `sha256` equals the sha256 of the saved bytes, and any draft already built (`record.json`)
   was built from that same package. A `record.json` that cannot be read, or that names no `package_sha256`, is
   unknown, so not ready.

Krish's Approve for send is printed on its own line beside the four and is not one of them: it is his press, read
in part B step 2.

## Part A. Friday: build the draft (never publish)

1. Get the latest: `git pull --ff-only`.
2. **Find the package.** The week's board shows the edition as a Saturday item with its preview and its draft:
   content-engine's `edition.draft.json` (schema `content-engine-edition/2`, format 2 from the edition of 5 Dec 2026:
   Ruling, Krish, 2026-12-02, "Go but switch over now"; content-engine `docs/GROWTH-HANDOFF.md` section 1), filed in
   the library at
   `3 Posts/<edition_date> Sat edition - makeyourmindup weekly/0 Publish/`, and served on Growth's key by the engine
   API as `GET /api/board/<Monday>/edition/draft` (content-engine PR 980). Save its exact bytes to
   `.scratch/edition/<edition_date>/edition.draft.json` and take its sha256 over those bytes:
   `python -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" .scratch/edition/<edition_date>/edition.draft.json`
   No package by 19:00: record `no_package` and stop. content-engine's second run may still write it; part A can
   be run again once it has.
3. **Check it before typing a word.** Refuse it, record `package_refused` with the check that failed, and stop,
   unless all of these hold: `schema` is `content-engine-edition/2`; `edition_date` is this coming Saturday;
   every value in `checks` that is not `words` is `pass`, and `words` is at most 1,100; the sections are, in this
   order, `opener`, `contents`, `thread`, one to three `piece` sections in day order, `numbers`, at most one `news`,
   `pass_it_on`, `close`; the `thread`'s `question` ends in a question mark; every `news` group is headed by a question
   or is "Good news", which comes last; every claim (`thread.evidence`, `numbers.items` and every news item) carries
   `source_name`, an https `source_url` and its `quote`; every link of the edition's own carries all four edition tags
   with utm_content `edition-<edition_date>-<place>` (`specs/subscribe-route.json`, `edition`; `engine/route.py`
   `edition_tags` reads one), except a `save_url`, which is `https://www.makeyourmindup.ai/?save=<id>&from=bf&src=edition-<edition_date>`
   exactly (content-engine `config/weekly-edition.json` `save_links`; it lands on the site, which counts by from and src); the subject starts "Brain Food: " and never contains "AI Brain" (Ruling, Krish,
   2026-12-01); no em dash and no exclamation mark.
4. **Open Substack** in the worker's Chromium (`https://home.makeyourmindup.ai/publish/home`). Signed out:
   record `signed_out` and stop. If a draft for this `edition_date` already exists, open it instead of starting a
   second one; otherwise start a new post (a text post, never a Video post). Edition one already exists as draft
   226648035 (one test went to Krish's own address): part A opens that draft and never starts a second.
5. **Build it, section by section, in the package's order:**
   - Title: `subject`. Subtitle: `preview_text`.
   The section heads are content-engine's own words, `config/weekly-edition.json` `section_heads`, typed exactly:
   "In this edition", "This week's pieces", "The week in numbers", "Also worth knowing" and "Pass it on". No other
   words are typed but the package's.
   - `opener`: its `text` as one paragraph. When `signed` is true the words are Krish's own: type them as given, and
     his signature block (signature, headshot, krishraja.com, the mindmake.co line) is a picture slot after them:
     leave it for him (the walls, "No upload").
   - `contents`: "In this edition" as a small heading, then each line as its own line.
   - `thread`: its `question` as a heading, then each of its `paragraphs` as a paragraph. Under the last, one line of
     its sources: each `evidence` item's `source_name` linked to its `source_url`, separated by " · ". `quote` and
     `checked_at` are for the check and are never typed.
   - "This week's pieces" as a heading, then each `piece`: `label` as a small heading, then `title` and `summary` as
     text, then the tagged `url` pasted on a line of its own so Substack makes its post card, which shows the cover.
     If it stays a plain link, keep it as a link whose text is `title`; never upload the cover. If `video_url` is not
     null, one line "Watch the video" linked to it. If the piece carries `save_url`, one line "Save" linked to it.
   - `numbers`: "The week in numbers" as a heading, then each item as one line: its `figure` in bold, then its `text`,
     then its `source_name` linked to its `source_url`. Then one line from `counts`, exactly as content-engine's
     preview writes it: "The daily editions carried <stories> stories this week: <industry> <stories>, ..." listing
     only the industries above zero, in the package's order, ending in a full stop.
   - `news` (only when the package has it): "Also worth knowing" as a heading, then each group's `topic` as a small
     heading, then each item's `text`, with `source_name` linked to its `source_url`, then, when the item carries
     `save_url`, " · " and the word "Save" linked to it.
   - **Save links** (format change of 8 Dec 2026, makeyourmindup Build 4): a package carries `save_url` only once
     Krish has approved the Save link in the edition's format (content-engine `config/weekly-edition.json`
     `save_links.on`, with his words in `approved_by`). Never add one the package does not carry, and never change one.
   - **Figures are left out, for now.** `thread.figure`, each piece's `figure` and `numbers.card` are not placed and are
     not picture slots: `docs/V5-REBRAND.md` section 5 says the email's only images are the photos and the sign-off,
     and the format 2 figures wait on Krish's call (content-engine PR 1080). Record each one left out, with its alt
     text, as `figures_left_out` in part A's record, so the Claude session can put the choice to him. They never hold
     part B.
   - `pass_it_on`: "Pass it on" as a heading, then its `text`, linked to its `url` (the tagged subscribe link, place
     `forward`).
   - `close`: its `text`. Substack's own footer stays as it is.
   - **The signed footnote**, when the package carries one (`docs/V5-REBRAND.md`, section 3): its words and links
     exactly as the package gives them, as text, signed "Krish". His signature and headshot are picture slots:
     leave them for him.
   - **Picture slots.** His signature block, when `opener.signed` is true, is the only slot you leave empty, at its
     place. Note it for him. The figures are not slots (above).
   - **Audience:** Post settings (the gear at the foot of the editor), Audience: **Everyone**, then Done.
6. **Read it back** from the saved draft: every heading, sentence and link address equals the package's, in
   order, nothing else is there except the pictures in the slots left for Krish, and the audience reads Everyone.
   A difference you cannot fix by retyping the package's words or choosing Everyone again: record `editor_changed`
   with what differs and stop.
7. **Send the test email** with Substack's "Send test email", to the owner only (the walls). It sends nothing to
   subscribers.
8. Record `draft_built` with `package_sha256`, `draft_url` and the time. If any picture slot is left for Krish, record
   `images_pending` instead, with the same fields and each slot's place and alt text, and name them in the final
   message so the Claude session can ask him to place them.

If part A runs again after a newer package: retype the draft from the newest package, read it back, send the
test email again and record its new sha256. A press bound to the older sha256 then no longer matches, and part B
holds.

## Part B. Saturday 07:30: schedule, only on his press

1. Get the latest and read the record. No `draft_built` or `images_pending`: stop, recording the reason part A gave.
   Then run the readiness check ("Readiness" above) with this week's card read. Below 4 of 4, schedule nothing:
   record `branding_not_finished` when check 1 or 2 is not ready or unknown (the walls), otherwise `not_ready` with each
   failing check's code, and stop.
2. **Read the press.** Read the week's edition through the engine API, `GET /api/board/<Monday>/edition` on
   Growth's key (content-engine contract 1.35.0, PR 980; the same item the board's view carries as
   `days[sat].edition`). Go on only if its `state` is `approved` and its `approved_sha256` and `sha256` both equal
   `package_sha256` exactly. `state` `waiting`: `no_press`. `state` `changed`, or any sha256 that differs:
   `press_mismatch`. The read fails, or there is no edition for the week: `press_unreadable`. Each one stops here,
   and nothing is scheduled. Never read approval from a page, a message or a note: only from that item. Until
   content-engine PR 980 is live the read fails, so record `press_unreadable`.
3. **Check the draft still matches.** Read the draft back as in part A step 6. Any difference from the package:
   record `draft_changed` and stop. Any picture slot still empty, or a picture with no alt text or alt text that is
   not the package's: record `images_missing` and stop.
4. **Check the clock.** If it is 07:55 New York or later, schedule nothing: record `too_late`. Krish can press
   Publish on the prepared draft himself.
5. **Convert the time.** Substack schedules in the time zone of the device that schedules it, so read the worker
   browser's zone (in the page: `Intl.DateTimeFormat().resolvedOptions().timeZone`), then convert 08:00 New York
   on `edition_date` into it:
   `python -c "import datetime as d, zoneinfo as z; t=d.datetime.fromisoformat('<edition_date>T08:00').replace(tzinfo=z.ZoneInfo('America/New_York')); print(t.astimezone(z.ZoneInfo('<browser zone>')).isoformat())"`
6. **Schedule.** Publish settings: the audience must read Everyone, with "Send via email and Substack app inbox"
   on. If it reads anything else, schedule nothing: record `wrong_audience` and stop. Then choose "Schedule time
   to email and publish", enter the converted date and time, and confirm.
7. **Read back the schedule.** Read the scheduled time Substack now shows and its zone, convert it back to New
   York, and check that it is 08:00 on `edition_date`. Any other time: unschedule it at once, so it returns to a
   draft and nothing is sent, record `schedule_mismatch` and stop. Otherwise record `scheduled`, with the time as
   shown and in New York.

## Part C. Saturday 08:30: read back the send

1. Read the record. Not `scheduled`: stop; there is nothing to read back.
2. Open the post's public address and the publication's posts list. Check that it is published, dated
   `edition_date`, and that Substack shows it was sent by email to all subscribers (its audience is Everyone and its
   stats show recipients, or the post says it was emailed). Read only: never edit it.
3. Record `published` with `post_url` and `sent_at`, the time Substack shows the email went out, with its offset,
   or `not_published` with what the page showed. Do nothing else: never
   publish now, never resend. The Claude session reads the record, ticks the board, and schedules the Saturday
   Note in Buffer once Krish has signed it. The Monday read (`jobs/subscribers.md`, step 6b) takes its numbers.

## Phase 0 check V1 (read and leave; publish nothing)

Substack documents the "Send via email and Substack app inbox" box for posts and podcasts, not for Video posts,
and every series piece is a Video post. V1 reads a Video post's publish screen and records two things: is "Send
via email and Substack app inbox" there, and is Advanced, "Only send to a specific audience segment" there. Then
it leaves the screen without publishing, scheduling or saving anything.

**Not settled yet.** A Video post's publish screen opens only with a video attached, and the worker browser
cannot upload a file, so Codex cannot attach one itself. V1 is read the first time a Video post's publish screen
is open with a video attached, and recorded in the weekly edition plan's folder (pull request 143). Until then the
series pieces keep their current publish step, and content-engine's web-only step (its C1) stays held. From 3
December 2026 that step includes unticking the email box (R133; `docs/PUBLISHING-AUTHORITY.md`, 3 December 2026),
so V1 is read at the same moment: the person publishing the next series piece records whether the box is there.
