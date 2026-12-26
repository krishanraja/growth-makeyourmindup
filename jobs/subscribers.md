# Job: subscribers (the weekly Substack read)

Ruling (Krish, 2026-11-12): the engine reads subscribers every week and judges posts by subscribers, not
engagement. This job is the weekly read. The automation "Growth: subscribers" (`automations.json`, Mondays
06:15 New York) runs it on the worker, in the browser there that is signed in to Substack (Ruling, Krish,
2026-11-16), because Substack has no public API. It is never created on Krish's PC. Follow it exactly. It reads; it never changes anything in Substack.

Read `BROWSER.md` first. The walls for this job:

- Read only. Never change a setting, a page, a post, a Note, an email, a recommendation or a subscriber.
- Never export or open a subscriber list, an email address or a subscriber's profile. Counts only.
- Never read, copy, store or print a cookie, a password, a login code or a session token. If Substack asks
  you to sign in, stop and record `signed_out`: Krish signs in himself.
- Every number is one you read on the page today, exactly as shown. Missing is null with its reason, never
  zero and never an estimate.
- The capture holds private figures. It stays in the ignored `.scratch/substack/`; never commit it.

## Steps

Run each command on its own line (`python3` where `python` is missing).

1. Get the latest: `git pull --ff-only`.
2. Make this week's capture file:
   `python growth.py run subscribers template`
   It writes `.scratch/substack/week-<Monday>.json` for last week, Monday to Sunday in New York, and prints
   its path. Fill that file in the steps below; keep every field it has and add none.
3. Open the Substack dashboard for the publication in the signed-in browser
   (`https://home.makeyourmindup.ai/publish/home`), then its subscriber stats. Write down the address of
   each page you read; you need it below. If the browser is not signed in to Substack as Krish, set
   `"captured_at"` (now, with its offset), `"read": "not_taken"` and
   `"not_taken": {"code": "signed_out", "detail": null}`, save, and go to step 9. Do the same, with its own
   code, whenever a later step cannot be done: `browser_unavailable`, `substack_unreachable`,
   `page_changed`, `not_settled` or `window_unavailable`, and put back `growth_sources` null, `items`
   empty, and `edition` and `series_posts` as the template wrote them, so nothing half read is recorded.
4. **New subscribers by source.** First check `.scratch/cc/subscribers.json` (kept by the runner and the measure
   job from today's directive when Control Center serves `features.subscriber_sources`; audit 2026-11-14, I-09).
   When it holds last week's `week_of`, Control Center has already counted last week by source from Substack's own
   notices, so this step is a cross-check: read the view below and fill the capture as written, then name in
   your final message each source whose count differs from the file's (its name only, never a count). When the file is missing or names another week, this
   step is the reading, as before. Open the view that shows new subscribers by source (Substack calls it
   growth by source or growth sources). Choose the window **Monday to Sunday of last week**, the dates in
   the file's `week_of` and the six days after it: a custom range if the page offers one; otherwise the
   preset whose dates the page shows as exactly those days; otherwise "Last 7 days". Wait until the
   selected window's label and the table under it agree: the label changes before the old table goes
   (F54). Then fill `growth_sources`:
   - `kind` `substack_growth_sources`, `metric` `new_subscribers`, `captured_at` now with its offset,
     `source_url` the page's address;
   - `window`: `label` exactly as the page shows it, `start` and `end` the first and last day the page says
     it covers (`YYYY-MM-DD`), `tz` `America/New_York`;
   - `settled`: `label_seen` the label you saw above the values you copied, `values_seen_after_label` true;
   - `rows`: one per source, `source` exactly as shown, `new_free` and `new_paid` as shown (null where a
     column shows nothing). Where the page shows a parent and its child category (Substack, then Notes
     under it), record the child under its own label and the parent with the child's count taken off, so
     every subscriber is in one row;
   - `total_new_free`: the total the page shows, or null if it shows none. The rows must add up to it.
   If the page offers no window that covers last Monday to Sunday, record the one it does offer exactly:
   the ingest step decides whether it counts. If the view is not there, record `page_changed`; if the
   label and values never agree, `not_settled`.
5. **Total subscribers.** From the dashboard's subscriber count, fill `total_subscribers`: `value` (all),
   `free` and `paid` as shown, `source_url` the page's address, `reason` null. If it is not shown, `value`,
   `free` and `paid` null and `reason` saying what the page showed.
6. **Per post and per Note.** Check whether Substack shows new subscribers for each post or each Note
   (the post's stats, the Notes stats). Set `items_view`:
   - `per_item` if it does: add one `items` row for each post and each Note published last week, with
     `kind` (`post` or `note`), `url` (the post's or Note's own address on Substack), `window_label` (the
     period the page says the number covers, such as "All time") and `new_free` and `new_paid` as shown;
   - `category_only` if it shows subscribers only by source or category: leave `items` empty;
   - `not_checked` if you could not check: leave `items` empty.
6a. **Renewals.** Open the paid subscribers view and check whether Substack shows renewals and paid
   cancellations by the month each subscriber first paid. If it does, fill `renewals`: `cohorts`, one row per
   first-paid month shown, `first_paid_month` (`YYYY-MM`), `renewed` and `cancelled` exactly as shown (null
   where the page shows nothing), `source_url` the page's address, `reason` null. If it does not, leave
   `cohorts` empty and set `reason` to what the page showed (for example "no renewals view"), with
   `source_url` the page you checked or null. Counts only: never open a paid subscriber's row or export the
   list. After two weeks read this way, tell Krish: a normal range can be proposed, and only they set it.
6b. **The weekly edition, Brain Food** (Krish, 2026-11-25: one email a week, Saturday 08:00 New York; named Brain
   Food on 2026-12-01). Find the edition post that went out on the Saturday of last week, by its "Brain Food:" title, the date the file already holds in
   `edition.edition_date`. If none went out, set `edition.reason` to "no weekly edition went out that week" and
   leave every number null. Otherwise open that post's own stats page and fill `edition`: `url` the post's own
   address, `source_url` the stats page's address, `reason` null, then each number exactly as the page shows
   it: `recipients`, `unique_clicks`, `click_rate` and `open_rate` (the number before the percent sign, as
   written), `unsubscribes` (from that email) and `new_subscriptions` (the subscriptions Substack credits to the
   post). For each one the page does not show, leave it null and add its reason to `not_shown` under the same
   name (for example `"open_rate": "the stats page showed no open rate"`); `not_shown` names every null number
   and only those. If the stats page cannot be read, set `reason` to what happened and leave every number null
   and `not_shown` empty.
6c. **Each series post's recipients.** Only the weekly edition emails: a Monday, Wednesday or Friday piece goes
   to the web and the app and is never emailed, not even to an opt-in section (R133; Ruling, Krish, 2026-12-03).
   Until the first weekly edition has gone out, leave `series_posts.section` null and `posts` empty, set
   `series_posts.reason` to "before the first weekly edition", and go to step 7. From then on:
   - Open Settings, Sections, and fill `series_posts.section`: `name` the opt-in section's name as shown,
     `subscribers` its subscriber count as shown, `source_url` the page's address, `reason` null. If the count
     is not shown, `subscribers` null and `reason` what the page showed. If the publication has no such
     section, `name`, `subscribers` and `source_url` null and `reason` "the publication has no opt-in section".
     Never open the section's subscriber list.
   - For each series post published last week, add one `posts` row: `day` (`mon`, `wed` or `fri`), `url` the
     post's own address, `recipients` as its stats page shows it (0 when the page says it was not sent by
     email) and `reason` null; or `recipients` null and `reason` what the page showed.
   - Set `series_posts.reason` null. `ingest` names any series post that went to any reader by email: a failure
     the Sunday report shows. The section's count is read only so the report can say who a section send reaches.
7. Set `"captured_at"` (now, with its offset), `"read": "taken"` and `"not_taken": null`, and save.
8. Check it without writing:
   `python growth.py run subscribers ingest .scratch/substack/week-<Monday>.json`
   If it prints `"valid": false`, fix the field it names from what the page showed. Never change a number
   to make it pass: if the page does not add up, record what it shows and null the part it does not show.
9. Record it:
   `python growth.py run subscribers ingest .scratch/substack/week-<Monday>.json --write`
   It updates the North Star state line in `NOW.md` through the same code as `growth.py run northstar`
   (when that loses no newer or measured reading) and appends the week's reading to
   `lists/northstar-history.jsonl`, once. A read not taken is recorded as unknown with its code, never as
   zero. The total, the sources, the per-post rows, the edition's numbers and the series check stay in
   `.scratch/substack/weekly.jsonl`.
10. Commit and push only those two files, to `main`:
    `git add NOW.md lists/northstar-history.jsonl`
    `git commit -m "subscribers: weekly Substack read for the week of <Monday>"`
    `git push`
    If nothing changed, there is nothing to commit. If it cannot push, put the new ledger line in the final
    message so the next session commits it.
11. Final message, four lines: the week read; its new subscribers (all sources and organic, or why not
    counted) against the week's target and the urgency; whether Substack shows subscribers per post or
    per Note; and the two lines `ingest` printed for the weekly edition and the series emails (counts only,
    never a percentage).

## What reads it

The North Star line in `NOW.md` is what Control Center and every session read (`docs/NORTH_STAR.md`). The
Measurement engine (`jobs/measurement.md`) and the weekly report (`jobs/report.md`) read the ledger and
`.scratch/substack/weekly.jsonl`. The classification of sources into organic, unattributed and paid counts
because Krish approved `invariants/sources.json` on 12 November 2026; the line carries the organic count, with
the all-source count beside it in its source. The daily numbers job (`jobs/numbers.md`) still
reads this week's progress; this job reads the whole week once it has ended.
