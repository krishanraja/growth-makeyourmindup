# What counts as an organic subscriber?

A sent post can establish distribution. GA4 can associate a signup signal with
a tagged link. Only the publication can confirm a new subscriber. Keep the
three readings separate, even when the numbers happen to agree.

| Question | Evidence and owner | Limit |
|---|---|---|
| Was the post published? | Growth Publishing matches the actual sent time, post, channel, payload and link to the approved placement. | A draft, due time or approval proves no delivery. |
| Did the link carry a signup signal? | Measurement checks the sent post against Control Center’s daily GA4 breakdown. | A raw event, session, click or redirect cannot identify a new subscriber. |
| How many people subscribed organically this week? | Measurement uses the settled [Substack Growth sources read](../jobs/subscribers.md) and [approved classification](../invariants/sources.json). | A weekly source cannot identify the specific post. Label Control Center’s separate notice count with its own source and dates. Never add the two. |
| Which placement brought a confirmed new subscriber? | The publication must provide permissioned, deduplicated aggregate evidence for the same placement and reader cohort. | Without that evidence the conversion rate and subsequent return are unknown. No identity export or new tracking is needed to run these tests. |

Use America/New_York for the Monday to Sunday reporting week. Retain one
verified reading for each window. Count a subscriber once at the deepest
applicable source. Keep email, imports and direct visits unattributed and
exclude paid exposure. Unmapped sources and overlapping populations require
reconciliation. See the [measurement job](../jobs/measurement.md) and the
[weekly target](NORTH_STAR.md). Spend, activity and tests are separate from
the outcome.

## How a post earns a verdict

The [measurement job](../engine/run/measure_auto.py) and the
[Sunday learner](../engine/run/learn.py) share the same judge. The learner
checks key ownership across the posts it read before selecting the judged
week. A native post can share a key and prevent credit without being
judged itself. Only eligible mix posts from that week can affect lane weights.
The two jobs can read different sets of posts. Neither proves uniqueness
outside its own read.

1. **Find the link.** Use the sent text, first comment, attachment or story
   link that Buffer actually returned. Require a recognised HTTPS host,
   unambiguous tags and the correct channel. A repeated identical link on
   one post is fine. Reject a key shared across posts, reused by a rejected
   own link or assigned to competing routes. Profiles cannot identify a post.
   Credit edition links separately to `newsletter`.
2. **Match the route.** Follow the [route contract](../specs/subscribe-route.json).
   The legacy link carries `utm_source`, `utm_medium`, `utm_campaign` and
   `utm_content`. New legacy links use `social` and `growth`. Historical
   `organic` links and the older Notes source `notes` remain readable.
   The counted `/go/subscribe` route carries `from`, `src` and `utm_content`.
   Its [redirect](https://github.com/krishanraja/makeyourmindup/blob/16c79b7dd6dd38e8723ceff062197d8c820f0d70/apps/cover/lib/go.ts)
   sets the GA4 source to the short door code, medium to the post key in
   `src` and campaign to `go-subscribe`. A direct capture must match those
   dimensions. Control Center supplies only content, source and event in
   this breakdown. Do not infer a campaign, medium or absence of paid
   exposure from that block. Reading a route never enables it.
3. **Check the daily totals.** Validate the measurement ID, any supplied
   property label and the [verified event names](../invariants/ga4.json).
   A property mismatch withholds even the raw summary. Each
   [Control Center row](control-center/ENGINE-PROTOCOL.md) has a date and
   `content|source|event`. Split at the first and last bars. Within one
   read, count identical totals for that date and value once. Different
   session, user or key-event totals for the same key invalidate the read.
   Never pick a winner by row order. Preserve genuinely different dates.
4. **Check the whole post window.** Start with the actual send’s New York
   date and end six calendar dates later, inclusive. Wait at least 168
   elapsed hours as well. Require `through` to reach the end without
   falling in the future. Require both
   `coverage.dates.source_medium` and `coverage.dates.utm_content` to list
   every day, plus actual per-post rows on each date. The rows can belong
   to other placements. A quiet day with no breakdown is indistinguishable
   from a failed capture. A gap outside these seven dates need not invalidate
   them. A daily bucket cannot exclude visits earlier on the send date.
5. **Count the signal.** For a verified non-key event, use sessions in
   which it fired. For a verified key event, use its key-event totals.
   Missing or contradictory event metadata cannot establish a signal.
   Take the largest session count across events for each date, source and
   placement, then sum those groups. This is a lower bound. Never sum users
   across events or use sessions as unique eligible readers.

| Mature post with complete evidence | Existing verdict |
|---|---|
| At least one GA4 signup signal | `works` |
| Zero signals on at least 30 sessions | `fails` |
| Zero signals on fewer than 30 sessions | `insufficient` |

Missing evidence or an immature post always yields `insufficient`. The
[thresholds](../engine/run/measure.py) are unchanged. Raw whole-block totals
may include partial days or dates outside a post’s window. They describe
only the joined subset. The weekly number, eligibility, confirmation,
consented return and incremental lift cannot be derived from these verdicts.

## What to do when a reading fails

Use the most recent completed report and its source dates. Keep previously
verified results as history. An absent directive cannot be replaced by an
old cached file. Never rerun a send, signup or scheduled job to obtain proof.

| Signal | First check | Safe next action |
|---|---|---|
| `no_tracked_link` or `shared_link` | Compare the actual sent field with the approved channel, route and unique key. | Growth Publishing checks the next authorised placement. Leave past posts alone. |
| `ga4_unread` or `ga4_join_unavailable` | Inspect the property, row shape, sources and conflicting daily totals. | Measurement waits for the next scheduled read. A failed whole-block join leaves the report degraded even if the keyword ledger succeeded. |
| `event_unverified` | Check event configuration and the supplied key-event flags. | Reconcile with the authorised source. Never guess an event or replace it with a click. |
| `not_seven_days` or `days_not_read` | Check the send instant, newest available day and both sets of coverage dates. | Wait for maturity or a verified complete window. Keep missing totals unknown. |
| `too_few_visits` | Check verified sessions against the existing threshold. | Retain the existing mix. Adding a post solely to fill a gap would change the comparison. |
| No plan or no delivery receipt | Follow [the weekly handoff](../jobs/mix.md) and [maker states](MAKER.md). | A missing plan belongs to Growth Publishing. Ask for approval only when a real, current decision exists. |

### Is a Saturday promise supportable?

The [publication status](https://www.makeyourmindup.ai/.well-known/publication.json)
and the [edition readiness checks](../jobs/edition.md) answer different
questions. A stale, missing, future-dated or contradictory status cannot
support a timing claim. A passing subscribe gate checks routing, not the
truth of a cadence promise. The maker’s profile fallback can still mention
Saturday. Hold affected wording and return it to Content Engine. Require
fresh evidence and exact approval for any replacement. Do not silently edit
an approved caption, enable the worker or infer that a scheduled issue sent.
The test fixture demonstrates this review. It does not enforce a new live gate.

## One proposed comparison, currently inactive

Use the same approved five-whys piece in one existing branded Threads slot
(control) and one existing Substack Note. Notes readers may already expect
a newsletter. A difference could also reflect audience, consent, native
format or lost referrals. This is an observational comparison.

**Before enrolment.** Use six preselected pairs across two consecutive
existing weekly cycles. Require each pair to share the claim, destination,
ask and New York day, with actual sends at most two hours apart. Keep
separate exact approvals, channels and placement keys. Threads carries its
subscribe link in text and Notes in the attachment. Neither borrows the
four-channel mix approval. No extra slots, rescheduling, Sunday posts,
paid traffic or new cash spend. Skip the test if it cannot fit. Never replace
a missing pair after observing outcomes.

**Evidence.** The publication must support safe, complete aggregates.
A reader can subscribe without agreeing to measurement. Count the first
eligible organic landing once across both arms. Keep the original referral
through internal steps. Exclude existing subscribers, repeat signups, bots
and suppressed readers. Withhold ambiguous matches. Never export identities
to Growth. The landing, explicit request and confirmation must be in order
after actual publication and before local date seven starts.

| Report by pair and pooled arm | Numerator | Denominator |
|---|---|---|
| Landing coverage | Assessable tagged landing events | All observed tagged landing events |
| Primary rate | First confirmed new free subscribers among eligible readers | Unique, permissioned, eligible referred readers |
| Return coverage | Confirmed readers with separate return consent and complete follow-up | All confirmed readers in the cohort |
| Return rate | People who read again on local days 1 to 30 after confirmation | Confirmed readers with return permission and complete follow-up |
| Unsubscribe rate | Distinct unsubscribes in the complete 30-day cohort | All confirmed readers in the cohort |

Keep clicks, refusals, pending requests and confirmations distinct.
Repeated events and copies of one confirmation count once. Report missing
events and exclusions by reason. A verified zero requires a complete
confirmation source and an explicit matching zero. Missing confirmation
or a zero denominator leaves the rate unknown. Stop tracking immediately on
withdrawal, suppression or unsubscribe. Never count an email open as a return.

**Proposed review rule.** Check the first ten permitted handoffs per arm for
instrumentation faults. Do not inspect performance early. Wait for all
six pairs and all 30-day windows. Require a positive eligible denominator
for every placement, at least 100 eligible readers and 10 readers in the
return denominator per arm. Both coverage rates must reach 90% in each arm
with gaps of at most five percentage points. These are review floors.
An incomplete sample, unknown loss or missed floor is inconclusive.

Stop expansion if the Notes return rate is lower or its unsubscribe rate
is higher. Otherwise retain the mix unless Notes leads by at least one
percentage point on the pooled primary rate and wins at least five pairs.
Stress that lead by treating each missing Threads landing as a different
subscriber and each missing Notes landing as a different non-subscriber.
If this could erase the lead, call it inconclusive. These assumptions bound
observed missing events only. The Measurement Specialist reconciles the
readings and the What-Works Analyst reviews them. Any decision remains
with Krish through Control Center. No lesson, allocation or permission
changes automatically.

Stop immediately on a hold, missing approval, broken destination, unsupported
promise, paid contamination or a consent or suppression failure. A test cycle
defaults to off and permits one explicit read with zero retries. Restore the
last verified evidence only as history. Resume on a new authorised read.

## Reproduce without credentials

From the repository root, use the synthetic [five-whys fixture](../tests/fixtures/referral/five_whys.json).
It contains fictional placements, inert URLs and test-only approvals.
No provider, audience or real subscriber is involved.

```sh
python -m unittest discover -s tests -p "test_referral*.py"
python growth.py --self-test
python growth.py doctor --offline
python growth.py dry-run
python growth.py closeout check
```

[Measurement tests](../tests/test_referral_evidence.py) exercise both
consumers across 128 coverage patterns each with and without a signup,
300 shuffled replays and 100 conflicts. A synthetic replay should give one signal on 35 sessions.
A conflicting replay or missing day gives no verdict beyond `insufficient`.
[Handoff tests](../tests/test_referral_handoff.py) show two GA4 signals and
one independent confirmation. Removing the confirmation feed makes
attribution unknown. [Comparison tests](../tests/test_referral_comparison.py)
exercise the proposed thresholds. The fixture logic stays under `tests/`.

For a regression, suspend interpretation of affected reads. Revert the
specific change on a branch through the normal checked pull request path.
Use the same offline tests and compare the disputed cases against the
previous revision. Preserve the dated readings and later unrelated work.
Never rewrite main, edit past approvals or replay an operating job to undo
a measurement change.
