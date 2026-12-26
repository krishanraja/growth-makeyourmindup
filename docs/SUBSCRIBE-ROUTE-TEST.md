# Proving the counted subscribe link

The counted link goes through our own site, `makeyourmindup.ai/go/subscribe`, so a
sign-up can be matched to the post that brought it. It is built and it is off
(`specs/subscribe-route.json`, `live`). It stays off until one person has walked the
whole path and Krish says to turn it on (`docs/GET-GOING.md`, Y5).

**North Star part it moves:** new subscribers a week from posts. Today a sign-up is
matched to a post only by older tags.

## Before the test

- Nobody runs this while `site-vs-substack-signup` is running. That experiment
  compares two profile links, and a third would spoil it.
- Use a phone that is signed out of Substack, in a private window, and an email
  address that has never subscribed. Krish has one, or lends the job to someone.
- The test makes one real sign-up. Write down the day: that week's count is one too
  high, and whoever reads the week says so.

## The walk, about ten minutes

Use this link, sent to the phone in a message to yourself, not posted anywhere:

`https://makeyourmindup.ai/go/subscribe?from=ig&src=route-test&utm_content=route-test-ig`

| Step | What to do | It passes when |
|---|---|---|
| `followed` | Tap the link | The subscribe page opens, and its address still says `utm_content=route-test-ig` |
| `subscribed` | Type the email address and subscribe, choosing the free plan | The page says you are in, and never asks for a card to go on |
| `welcomed` | Open the inbox | The welcome email arrives within ten minutes, from the publication, and not in spam |
| `unsubscribed` | Tap unsubscribe at the foot of that email | Substack says you are unsubscribed, with no sign-in needed |
| `counted` | On a computer the next day, open Substack's Growth sources page | The new subscriber shows. Write down the source label it carries, word for word |

If a step fails, stop there and write down what the screen said. That is the result.

Then repeat the first step only, once for each of the other four channels
(`from=fb`, `yt`, `sn`, `tt`, with the same ending on `utm_content`).

## Writing it down

Add one line to `results` in `specs/subscribe-route-proof.json`:

```json
{"on": "YYYY-MM-DD", "device": "iPhone, signed out", "passed": ["followed", "subscribed", "welcomed", "unsubscribed", "counted"], "channels": ["instagram", "facebook", "youtube", "substack-notes", "tiktok"]}
```

Never the email address: this repository is public. Also give each path in
`journeys.json` that the walk covered a `checked_on` date and what was seen.

## Turning it on, once Krish says so

All in one pull request, labelled `keep`, because it changes what readers tap:

1. `live` to true in `specs/subscribe-route.json`, and `counted_route_live` to true in
   `intensity.json`. A test refuses either without a full passing line in the proof
   file, and refuses one without the other.
2. The new sha256 in `specs/vendored-copies.json`.
3. The same day, a pull request in content-engine with the new file and hash, in
   every place `specs/vendored-copies.json` lists.
4. Two tests that expect the switch to be off change with it:
   `tests/test_subscribe_route_spec.py` and `tests/test_keyword_ledger.py`.
5. The two profile links, Instagram and TikTok, which Krish sets.

To turn it off again, set both back to false. The switch only decides which link new
posts carry. It changes nothing already posted.
