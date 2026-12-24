# Verify a Growth handoff

## Before merging

From the repository root, run the [self-test job](../.github/workflows/check.yml) commands and preview the closeout.

```sh
python growth.py --self-test
python growth.py doctor --offline
python growth.py dry-run
python growth.py closeout check
python growth.py closeout fold --dry-run
```

Check the pass, fail and skip counts. The full suite includes synthetic
services. Some release fixtures simulate earlier channel settings. Check
[the signed restrictions](PUBLISHING-AUTHORITY.md#current-channel-rules)
separately. Never take a fixture approval into a live session.

| Question | What to inspect |
|---|---|
| Does a recent source qualify across New Year? | [Date boundaries](../tests/test_mix.py) and the [original-source rule](MIX.md#which-source-dates-qualify) |
| What happens when the standing plan ends? | [Maker holds](MAKER.md#with-no-approved-mix) and [tests](../tests/test_run_maker.py) |
| Can a weekly approval override an individual choice? | [Competing approvals](../tests/test_board_mix.py) and [moved items](../tests/test_board_moves.py) |
| Can a failed run leave drafts behind? | [Readback after a partial save](MAKER.md#when-it-holds) and the [signed-channel replay test](../tests/test_run_maker.py) |
| Can a signup signal be counted twice? | [Replay, missing evidence and confirmation checks](REFERRAL-EVIDENCE.md#reproduce-without-credentials) |

Check all runs for the exact proposed commit. The test matrix covers Python
3.9 and 3.12 on Linux and Windows. On pull requests, also check the
[shared font rule](https://github.com/krishanraja/ai-harness/blob/main/.github/workflows/font-rule.yml)
and the `manual` job, which holds the [quality manual](QUALITY_MANUAL.md) to the
files and workflows it names (`node scripts/check-quality-manual.mjs`).
The font rule checks additions against the base. A skipped font job on a branch push
is expected. Use the pull request result. Record independent review
separately. No test here verifies a live send, eligible reader or new subscriber.

## After merging

1. Fetch `main`. Verify the merge commit is an ancestor and compare the
   changed files with the tested revision. Verify the pull request is merged
   and its branch is gone.
2. Read the existing [fold job](../.github/workflows/check.yml) on `main`.
   A merge by the Actions bot can leave the note for the hourly fold.
   Check that [NOW.md](../NOW.md) shows the new status, next action and
   dated North Star check, the folded note is gone and any retired text
   reached the [history log](history/LOG.md). Preserve the last verified
   subscriber reading until a newer one has evidence.
3. Validate the updated checkout. For the documentation checks below,
   `HARNESS` points to a separate, reviewed checkout of
   [ai-harness](https://github.com/krishanraja/ai-harness/tree/16e5ebb2015701e9ca5bdc89db3c2e104d1f708c).
   Use a checkout with enough local Git history to resolve the head stamped
   in `NOW.md`. Neither command needs a credential or runs a publishing job.

```sh
node "$HARNESS/scripts/steward/validate.mjs" . --strict --repo growth-makeyourmindup --fleet "$HARNESS/docs/steward/fleet.json"
node "$HARNESS/scripts/steward/audit-now.mjs" .
```

Fetch `main` again before closing. A later commit can leave the status
behind even when the earlier fold passed. If the strict check reports a
newer change, inspect it and check for a pending note. Verify the next
fold against the combined changes. If a note is missing, use the
[closeout procedure](../AGENTS.md#closeout). Never edit the head stamp by hand.

Inspect warnings even on a pass. Recheck a dated claim against its owner
before retiring it. Keep the original text of archived material below a
historical banner and index it in the log. The local checks establish the
state of these files only. They cannot prove a nightly workflow is running.

## Historical record of 17 October 2026

The rest of this page describes the first upgrade. Its counts and access
limits apply to that run. Current reporting follows the [Control Center
protocol](control-center/ENGINE-PROTOCOL.md).

Completed locally on 17 October 2026. The implementation is in the growth
repository only. No Control Centre write, deployment, credential change,
social publication, outreach send or platform setting change was performed
in this implementation. The earlier audit's pre-correction report is
acknowledged in the handoff.

## Checks completed

| Check | Result |
|---|---|
| `python growth.py --self-test` | 85 regression tests pass |
| `python growth.py doctor --offline` | Ready; no token or network needed |
| `python growth.py dry-run --out .scratch/final-offline` | Complete; replay creates no new tasks; draft does not advance contact |
| `python growth.py dry-run --live --out .scratch/public-acceptance` | Complete using the real public feed; no external write |
| `prepare` and `check` against labelled fixture | Complete with explicit fixture clock |
| Python byte compilation and JSON parsing | Pass |
| `git diff --check` | Pass |
| Legacy export against read-only CC parser snapshot | Pass for all eight kinds, extra-field loss, unchanged/edited status carry, bad date/action refusal |

The compatibility snapshot was read from an existing read-only local copy
of Control Centre main `379d193052027fe290bafca4f37f9ef902a0b112`. No private
Control Centre source is bundled here. `tests/contract.mjs` can repeat that
check with an independently available snapshot; it does not call the API.

CI uses the same tests, offline doctor and offline acceptance flow on
Ubuntu and Windows, Python 3.9 and 3.12. GitHub's check workflow records the
remote matrix outcome on the branch/PR. CI has no secrets or external writes.
The `automations.json` schedule/prompt definitions are unchanged.

## What the real feed run established

Observed at 09:55 UTC on 17 October:

- Nine recent feed items within the requested 30-day lookback.
- Eight readable bodies and one missing body, explicitly held pending.
- No article/video pair verified from a unique explicit published link in
  that sample. The engine did not guess a pair from a similar title.
- Replaying the same input produced zero new discovery tasks.
- One local source-review envelope, compatible pack and two-minute queue
  were produced. This was a review card, not a social campaign.

Artifacts remain in ignored `.scratch/`. The offline fixture has visibly
invented test text and a fixed 18:00 UTC fixture clock; its values are not
real analytics or a publication recommendation.

## Meaningful regression coverage

- UTC/New York date difference, both DST transitions, Windows without IANA
  data and invalid/naive timestamps.
- UTM replacement, encoding, functional/referral parameters, fragments,
  placement identity and original acquisition preservation.
- Late and revised publications, replay identity, missing body, ambiguous
  pairing, corrupt feed and lock/atomic-write behaviour.
- House rules, UTF-16 API limits, weighted X text, complete/matching link
  tags, LinkedIn comment restrictions and radar freshness.
- Required sources, literal excerpt/quote checks, forged or changed copy,
  future evidence, duplicate item identity and explicit API projection.
- Null/zero distinction, units, source/scope matching, duplicate captures,
  overlapping/gapped windows, snapshot refusal and attributed yield.
- Immature retention cohorts, incomplete/undersampled experiment decisions,
  shared daily/Sunday budgets, expired/blocked/handled work and bad estimates.
- Draft/contact distinction, real confirmation/evidence, send cooldown,
  inbound reply, decline and future relationship events.
- Credential-free development, explicit write gate, approved origin,
  redirect refusal and safe remote-error handling.

## Practical limits preserved in the handoff

The local runtime did not contain a bound growth token or a signed-in
social-dashboard session. This upgrade does not claim private subscriber,
source, cohort or retention values, nor a tested authenticated pack delivery.
Those are separately dated runtime access checks. GitHub secrets are not
readable values; Vercel access is not native social insight access.

The linter checks provenance and declared literal quotes. A human still
compares each paraphrased claim to the source. X emoji/URL parsing is
conservative, not a full twitter-text implementation. RSS may expose less
history than requested. Website instrumentation and social settings are
handoff actions, not changes already deployed. The current Control Centre
API drops rich fields; local envelopes retain them until the receiving
implementation is built.
