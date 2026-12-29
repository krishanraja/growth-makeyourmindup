# Job: pitches

**Current (29 December 2026).** Weekly outreach candidates from this job
are sent to Control Center, the Mindmaker OS / control-center system, for
tracking and management (`AGENTS.md`, "Outreach for Make Your Mind Up").
This job still drafts and feeds the Acquisition engine (`jobs/acquisition.md`).
Outreach messages are drafts that Krish sends himself, on the exact draft
he approves. Current code still holds the pack on `cc finish` and
`post --deliver` still refuses it; that skip is unchanged.

Kind `pitches`. Read the shared instructions and `docs/ENGINE.md`.

First, before reading any source: `python growth.py cc start --job pitches --deliver`.
Read the directive it prints ("Reporting to Control Center" in `AGENTS.md`).
Before choosing a target, follow [the weekly partner decisions](acquisition.md#ranking-a-route).
Reuse open picks, respect skipped ones and require a receipt before treating a pick as sent.

1. Read recent published pieces. Find at most three genuinely relevant shows
   or newsletters taking guests, with a recent episode or article read in
   full. Candidate sources include the `pitches` candidates in the ignored
   `.scratch/cc/ai-answers.txt` (AEO's win kits; `docs/DISCOVERABILITY.md`,
   "Off-site citation routes"): a page assistants cite first
   whose editor could include the publication (`comparison_inclusion`) or
   take a guest piece (`guest_piece`: house-bylined, unbylined or data-led,
   never bylined by Krish, R100). Each is still one named person, citing
   something they made, read in full first (rule 5). The ignored `.scratch/cc/placement-notes.json` lists the candidates a one-person placement note can serve; a note drafted from one goes in the envelope as placement `aeo-placement-note` and `growth.py check` holds it to outreach_errors, rule 5 and R100 (`docs/DISCOVERABILITY.md`, "Placement notes, prepared for his send"). Preserve the host's source and a literal excerpt, plus the MYMU
   finding offered. No invented subscriber counts or warm introductions.
2. Check partner and pitches lists. Suppress confirmed sends within 90 days
   using `growth.py relationship EVENTS.json PERSON_ID --cooldown-days 90`.
   Unsent drafts do not mean the host was pitched. Respect declines and
   pending conversations. Do not redraft the same unsent offer every week.
3. Write it under Krish's approved voice rules (`.scratch/cc/voice-rules.txt`, "His approved voice rules" in `AGENTS.md`): how it is written only, never what it is about, and never in a score or review.
   One personalised draft under 150 words, built on the direct outreach
   structure and proof hierarchy in `knowledge/COPY-DOCTRINE.md`: a precise point from their work,
   a listener problem, supported talk points, a real companion asset from
   the published finding/source list and one easy next step. No promise to
   create an unapproved editorial asset. Sign: "Krish Raja, makeyourmindup.ai,
   krish@mindmake.co". Track the listener landing and placement distinctly.
   Before it goes in the envelope, pass the subject and body through Control Center's one voice check (`check_voice` with channel `email`, or `Client.voice_check(body, 'email', subject)`; Ruling, Krish, 2026-11-09); rewrite once on a hard fail, else hold it with the reason.
4. Prepare the offer in the local envelope, never a platform compose box.
   A Gmail draft is optional only in a separately authorised scheduled job
   with that capability; this implementation makes no such external write.
5. Record `drafted` in `lists/pitches.md`, not sent. A later human-confirmed
   event with evidence starts the cooldown. Merge the day's work, select
   within budget, check and follow `AGENTS.md`'s delivery rule.
6. Last, report the run to Control Center (its drafts are held there, not
   proposed) with this run's actual file names:
   `python growth.py cc finish --job pitches --envelope .scratch/pitches.json --queue .scratch/queue.json --deliver`.
   It must print "readback digest matches" and "attempt succeeded". If it
   prints a failure code instead, name that code in the final message.
