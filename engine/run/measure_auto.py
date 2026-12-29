"""`growth.py run measure auto [--deliver]`: the scheduled measure job.

Runs on GitHub Actions three times a day (.github/workflows/measure.yml):

1. reads this engine's sent posts on its seven pinned Buffer channels, and its
   posts on Krish's personal LinkedIn from before it went to growth-mindmake on
   13 November 2026, judged as history with no hold, with Buffer's per-post
   metrics where present (engine/run/buffer_reads.py);
2. reads Control Center's `web_analytics` rows: from the directive it pulls
   itself with --deliver, or from .scratch/cc/web-analytics.json (kept by the
   runner or `cc start`) on a dry run;
3. joins them on utm_content (engine/run/ga4.py join_directive);
4. gives each post a verdict by its GA4 signup signal (Ruling, Krish,
   2026-11-12: judge posts by subscribers, not engagement): the GA4 sign-ups
   on its own utm_content over its first seven New York days
   (engine/run/ga4.py link_window, engine/run/measure.py judge_subscribers:
   works at one sign-up, fails at none on enough visits, otherwise
   insufficient with why; association, not cause). Its engagement against its
   own channel's median (measure.judge, every channel insufficient for its
   first 14 days) stays beside it as supporting evidence only;
5. reports the aggregates to Control Center by the existing report path
   (engine/cc_loop.py run: attempt, directive, report and readback,
   decisions, attempt end);
6. then keeps every post's own counts, each Note's free subscriptions among
   them, as the source clock record (engine/run/source_clock.py), a report of
   its own, so post_metrics stays schema-valid;
7. keeps the keyword ledger (the plan Krish approved on 8 Dec 2026, M2): the
   cover counter's go:subscribe and signup by from and src, served by Control
   Center behind features.site_counts, joined to each armed post in
   specs/keywords.json, to its Buffer views and comments and to GA4 by the
   DM's utm_content (engine/run/measure.py keyword_ledger). One row per armed
   post goes to the ignored .scratch/measure/keyword-ledger.json and a
   counts-only summary to the report; a cell nobody read is unknown with why.

The numbers go only into the Control Center report and the ignored local
copy. The log carries counts per verdict, notes and the cost line. Without
--deliver nothing is sent to Control Center. Nothing here posts, sends,
publishes or spends.
"""
import argparse
import datetime as dt
from pathlib import Path
import sys

from .. import divergent, engine_state, intensity, meter
from ..cc_loop import (STATE_DIR, boosts_objective, count, WEB_ANALYTICS_FILE, keep_subscribers, keep_web_analytics, revision, run, summary,
                       web_analytics_activity, web_analytics_block, web_analytics_summary)
from ..control_center import SLUG, STATE_MAX, build_report, iso, objective
from ..core import instant, ny_time, read_json, today, write_json
from . import buffer_reads, outcome, reconcile, source_clock
from .ga4 import (days_covered, directive_rows, join_directive, link_window, load_config, matches_property,
                  own_links, placement_keys, profile_window, reserved_keys)
from . import measure
from .measure import SUBSCRIBER_WINDOW_HOURS, judge, judge_subscribers, monday, share_rates
from ..buffer_channels import BUFFER_CHANNEL_ID

ROOT = Path(__file__).resolve().parents[2]
VERDICTS = ('works', 'neutral', 'fails', 'insufficient')
# Judge windows from the crew table (docs/plans/2026-10-27-engine-architecture.md, section 3).
WINDOW_HOURS = {'substack-notes': 24, 'threads': 48, 'x': 48, 'linkedin': 48,
                'instagram': 72, 'facebook': 72, 'youtube': 72, 'tiktok': 72}
# Proposed default for Krish's approval at G-A: the channel's leading indicator is
# the first of these Buffer shows on its posts, so a channel is judged on one measure.
INDICATORS = ('impressions', 'views', 'reach')
NEW_CHANNEL_DAYS = 14
# Why a post is insufficient by subscribers, in the order the report says it (counts only).
INSUFFICIENT = {'no_tracked_link': 'no tracked own link', 'shared_link': 'shared or ambiguous tracking key',
                'ga4_unread': 'GA4 unavailable or inconsistent', 'event_unverified': 'sign-up event or basis unverified',
                'not_seven_days': 'seven days not passed', 'days_not_read': 'days with no GA4 capture',
                'too_few_visits': 'no sign-up on too few visits to call'}
LOOKBACK_DAYS = 56
NEW_CHANNEL = 'new channel: its first 14 days are a baseline with no verdicts'
COMMAND = 'measure'
NOT_MEASURED = ('The measure job reads Buffer and the GA4 rows Control Center sends, not the Substack '
                'dashboard, so the North Star is measured by the numbers job')


def run_id(now):
    return SLUG + ':' + today(now) + ':' + COMMAND + '-' + instant(now).strftime('%H%MZ')


def _median(values):
    values = sorted(values)
    if not values:
        return None
    middle = len(values) // 2
    value = values[middle] if len(values) % 2 else (values[middle - 1] + values[middle]) / 2
    return int(value) if float(value).is_integer() else value


def engagement_verdicts(posts, now):
    """Supporting evidence only: each post's engagement against its own channel's median, as before
    Krish's 12 November ruling made subscribers the verdict. {post_id: result}, {channel: aggregate}."""
    now = instant(now)
    by_channel = {}
    for post in posts:
        by_channel.setdefault(post['channel'], []).append(post)
    results, channels = {}, {}
    for cid in sorted(by_channel):
        rows = by_channel[cid]
        first = min(p['sent_at'] for p in rows)
        indicator = next((name for name in INDICATORS if any(name in (p['metrics'] or {}) for p in rows)), None)
        window = WINDOW_HOURS[cid]

        def elapsed(post):
            return (now - post['sent_at']).total_seconds() / 3600

        mature = [p for p in rows if indicator and indicator in (p['metrics'] or {}) and elapsed(p) >= window]
        new = now - first < dt.timedelta(days=NEW_CHANNEL_DAYS)
        tally_ = dict.fromkeys(VERDICTS, 0)
        for post in rows:
            value = (post['metrics'] or {}).get(indicator) if indicator else None
            if new:
                result = {'verdict': 'insufficient', 'reason': NEW_CHANNEL}
            elif value is None:
                result = {'verdict': 'insufficient', 'reason': 'Buffer shows no ' + (indicator or 'count metric')
                          + ' for this post'}
            else:
                row = {'channel': cid, 'format': 'all', 'indicator': indicator, 'value': value}
                history = [{'channel': cid, 'format': 'all', 'indicator': indicator, 'value': p['metrics'][indicator]}
                           for p in mature if p is not post]
                result = judge(row, history, window, elapsed(post))
            tally_[result['verdict']] += 1
            results[post['post_id']] = {'indicator': indicator, 'value': value, 'verdict': result['verdict'],
                                        'median': result.get('median'), 'ratio': result.get('ratio'),
                                        'reason': result.get('reason')}
        channels[cid] = {'posts': len(rows), 'indicator': indicator, 'window_hours': window, 'new': new,
                         'median': _median([p['metrics'][indicator] for p in mature]), 'mature': len(mature),
                         'verdicts': tally_}
    return results, channels


def subscriber_verdicts(posts, now, block, config, reserved=()):
    """The subscriber proxy (Ruling, Krish, 2026-11-12) counts GA4 sign-ups on each post's own
    utm_content over its first seven New York days, from Control Center's web_analytics block. A post with no
    tracked link, a link another post shares, an unverified event name or days nobody read is insufficient,
    with why. {post_id: result}."""
    now = instant(now)
    config = load_config() if config is None else config
    routed = [(p, own_links(p['words'])) for p in posts]
    _, disputed = placement_keys((links for _, links in routed), reserved)
    out = {}
    for post, links in routed:
        start = ny_time(post['sent_at']).date()
        end = start + dt.timedelta(days=6)
        part = link_window(block, links, config, start.isoformat(), end.isoformat(), post['channel'])
        shared = disputed.intersection(part['utm_content'])
        elapsed = max(0.0, (now - post['sent_at']).total_seconds() / 3600)
        if shared:
            code = 'shared_link'
            result = judge_subscribers(None, None, elapsed, reason='its utm_content is shared or ambiguous')
        elif part['sign_ups']['value'] is None:
            code = ('no_tracked_link' if not part['utm_content'] else 'ga4_unread' if part['reason']
                    else 'event_unverified')
            result = judge_subscribers(None, None, elapsed, reason=part['reason'] or part['sign_ups']['reason'])
        else:
            covered, why = days_covered(block, start.isoformat(), end.isoformat(), now)
            result = judge_subscribers(part['sign_ups']['value'] if covered else None,
                                       part['sessions'] if covered else None, elapsed, covered, why)
            code = (None if result['verdict'] != 'insufficient'
                    else 'not_seven_days' if elapsed < SUBSCRIBER_WINDOW_HOURS
                    else 'days_not_read' if not covered else 'too_few_visits')
        result['code'] = code
        result['utm_content'] = part['utm_content']
        out[post['post_id']] = result
    return out


def profile_verdict(posts, now, block, config, channel='instagram'):
    """One verdict for a channel's whole week, for a channel whose posts can carry no link of their own (Instagram:
    docs/GET-GOING.md, Y8). Its posts point to the profile link, so what they brought together is the sign-ups through
    that link over the last whole New York week. The same rule judges it (measure.judge_subscribers). It credits no
    single post, and a post with its own keyword link keeps its own row in the keyword ledger."""
    config = load_config() if config is None else config
    now = instant(now)
    start = monday(ny_time(now).date()) - dt.timedelta(days=7)
    end = start + dt.timedelta(days=6)
    count_ = sum(1 for p in posts if p['channel'] == channel and start <= ny_time(p['sent_at']).date() <= end)
    out = {'channel': channel, 'week_of': start.isoformat(), 'posts': count_}
    if not count_:
        return dict(out, verdict='insufficient', sign_ups=None, sessions=None, reason='no post went out that week')
    part = profile_window(block, config, start.isoformat(), end.isoformat(), channel)
    covered, why = (False, part['reason']) if part['reason'] else days_covered(block, start.isoformat(),
                                                                               end.isoformat(), now)
    result = judge_subscribers(part['sign_ups'] if covered else None, part['sessions'] if covered else None,
                               SUBSCRIBER_WINDOW_HOURS, covered, why)
    return dict(out, **{k: result[k] for k in ('verdict', 'sign_ups', 'sessions', 'reason')})


def profile_line(found):
    """The report's line: Instagram's week, judged by its profile link."""
    return ('Instagram as a whole, week of ' + found['week_of'] + ': ' + found['verdict'] + ' by sign-ups through the '
            'profile link, over ' + count(found['posts'], 'post') + ' (' + str(found['reason']) + ')')


def verdicts(posts, now, block=None, config=None, reserved=()):
    """One verdict per post by subscribers, with its engagement beside it; channels with their aggregates.

    The verdict is the subscriber one (subscriber_verdicts); the channel's own engagement median stays only
    as supporting evidence (`engagement`, engagement_verdicts)."""
    by_subscribers = subscriber_verdicts(posts, now, block, config, reserved)
    by_engagement, channels = engagement_verdicts(posts, now)
    results = []
    for cid in sorted(channels):
        tally_ = dict.fromkeys(VERDICTS, 0)
        for post in (p for p in posts if p['channel'] == cid):
            mine = by_subscribers[post['post_id']]
            tally_[mine['verdict']] += 1
            results.append({'post_id': post['post_id'], 'channel': cid, 'sent_at': post['sent_at'],
                            'verdict': mine['verdict'], 'basis': 'subscribers', 'sign_ups': mine['sign_ups'],
                            'sessions': mine['sessions'], 'reason': mine['reason'], 'code': mine['code'],
                            'utm_content': mine['utm_content'], 'engagement': by_engagement[post['post_id']]})
        channels[cid]['engagement_verdicts'] = channels[cid]['verdicts']
        channels[cid]['verdicts'] = tally_
    return results, channels


def tally(results):
    counts = dict.fromkeys(VERDICTS, 0)
    for item in results:
        counts[item['verdict']] += 1
    return counts


def post_metrics(posts, now):
    """Each post's numbers as Buffer shows them, for Control Center (protocol 1.17.0 post_metrics), at most 60,
    newest first. A number the post does not show is null, never zero. A sent post is not matched back to its
    go-live here, so proposal_id is null and slot_id is its Buffer id; url waits on the board tick's listing."""
    rows = []
    for post in sorted(posts, key=lambda p: p['sent_at'], reverse=True)[:60]:
        metrics = post.get('metrics') or {}
        try:
            rates = share_rates(post['channel'], metrics)
        except ValueError:
            rates = {}

        def whole(value):
            return int(value) if isinstance(value, (int, float)) and not isinstance(value, bool) \
                and float(value).is_integer() and 0 <= value <= 10 ** 10 else None
        rows.append({'proposal_id': None, 'slot_id': 'buffer:' + post['post_id'], 'channel': post['channel'],
                     'posted_at': iso(post['sent_at']), 'url': None, 'measured_at': iso(now),
                     'reach': whole(rates.get('reach')), 'sends': whole(rates.get('sends')),
                     'saves': whole(rates.get('saves')), 'likes': whole(metrics.get('likes')),
                     'comments': whole(metrics.get('comments'))})
    return rows


def share_part(posts):
    """Sends and saves per 1,000 reached, by channel, over the posts that show both (W2.8).

    The snackable lane's primary measure (measure.share_rates, Krish, 2026-10-28),
    labelled with its status: a house hypothesis until MYMU's own dated data
    confirms it. A channel that shows no sends, saves or reach says so, never zero.
    Returns (activity lines, {channel: aggregate})."""
    by_channel = {}
    for post in posts:
        try:
            rates = share_rates(post['channel'], post['metrics'] or {})
        except ValueError:
            continue
        by_channel.setdefault(post['channel'], []).append(rates)
    out, lines = {}, []
    status = None
    for cid in sorted(by_channel):
        rows = by_channel[cid]
        status = rows[0]['status']
        agg = {'posts': len(rows)}
        for key in ('sends', 'saves'):
            shown = [r for r in rows if r[key] is not None and r['reach']]
            reach = sum(r['reach'] for r in shown)
            agg[key + '_per_1000_reached'] = round(sum(r[key] for r in shown) * 1000 / reach, 1) if reach else None
            agg[key + '_posts_shown'] = len(shown)
        out[cid] = agg

        def say(key):
            value = agg[key + '_per_1000_reached']
            return (key + ' not shown' if value is None
                    else key + ' ' + str(value) + ' per 1,000 reached over ' + count(agg[key + '_posts_shown'], 'post'))
        lines.append('Built to be sent, ' + cid + ': ' + say('sends') + '; ' + say('saves'))
    if lines:
        lines.append('Sends and saves per reach are the snackable lane\'s measure: ' + str(status))
    return lines, out


def ga4_part(block, posts, config, reserved=()):
    """(activity lines, hold or None, joined result or None). Unknown is said, never zero."""
    if block is None:
        return ["GA4: today's directive carried no web_analytics block, so no post was joined"], None, None
    config = load_config() if config is None else config
    if not matches_property(block, config):
        return [], {'reason': 'GA4 property mismatch', 'detail': 'Verify the configured site and measurement ID.'}, None
    try:
        rows = directive_rows(block)
    except ValueError as exc:
        return [], {'reason': 'GA4 rows from Control Center could not be read', 'detail': str(exc)}, None
    lines = []
    if rows is not None:
        groups = {}
        for r in rows:
            key = (r['date'], r['source'], r['content'])
            groups[key] = max(groups.get(key, 0), r['sessions'])
        lines.append('GA4 per-post rows: ' + str(len({r['content'] for r in rows})) + ' utm_content values, about '
                     + str(sum(groups.values())) + ' sessions (a lower bound across event rows)')
    if not posts:
        return lines, None, None
    try:
        slots = [{'slot_id': p['post_id'], 'words': p['words'], 'channel': p['channel']} for p in posts]
        joined = join_directive(block, {'slots': slots}, config, reserved)
    except ValueError as exc:
        return lines, {'reason': 'GA4 rows could not be joined to the posts', 'detail': str(exc)}, None
    slots = joined['slots']
    tracked = [s for s in slots if s['utm_content']]
    measured = [s for s in tracked if s['sessions'] is not None]

    def outcome(key):
        values = [s[key]['value'] for s in measured]
        if not measured:
            return 'not joined'
        if any(v is None for v in values):
            reason = next(s[key]['reason'] for s in measured if s[key]['value'] is None)
            return 'not counted (' + str(reason)[:160] + ')'
        return str(sum(values))

    sessions = str(sum(s['sessions'] for s in measured)) if measured else 'unknown'
    lines.append('GA4 joined on utm_content: ' + str(len(tracked)) + ' of ' + str(len(slots)) + ' posts carry a tracked own link; '
                 + sessions + ' sessions on them; sign-ups ' + outcome('sign_ups')
                 + '; paid subscriptions ' + outcome('paid_subscriptions') + '; coverage '
                 + ('complete' if joined['coverage']['complete'] else 'incomplete')
                 + '. Raw window totals for ' + count(len(measured), 'joined post') + ' only.')
    return lines, None, joined


def build(posts_read, block, now, root, mode, config, directive_pulled, state=None, counter=None, keep=None):
    """The report and its work error. posts_read is buffer_reads.sent_posts output, or a {'note'} or {'error'}.

    counter is (the cover counter block or None, why unknown), as measure.counter_block reads it; None reads as not
    served. keep, a dict, receives the keyword ledger under 'ledger' for the caller to write locally, and the keyword
    posts waiting to be armed under 'arm_steps': they go first in the report's next_steps (1.20.0), or, with no
    state to carry them, in one hold, so the step reaches Krish through Control Center and never the public log."""
    activity, holds, work_error = [], [], None
    if directive_pulled:
        activity.append({'line': "Pulled today's directive before reading any source"})
    posts = posts_read.get('posts') or []
    if 'note' in posts_read:
        missing = posts_read['note'] == buffer_reads.NOT_INSTALLED  # a fix to the checkout, not Krish's key
        holds.append({'reason': posts_read['note'], 'detail': 'Measured the GA4 part only; '
                      + ('restore engine/run/buffer_api.py' if missing else 'set BUFFER_API_KEY') + ' for posts'})
    if 'error' in posts_read:
        holds.append({'reason': 'Buffer could not be read', 'detail': posts_read['error']})
        work_error = 'buffer_read_failed'
    for item in posts_read.get('held', []):
        status = item.get('status')
        if status in ('disconnected', 'locked'):
            action = ('Reconnect the channel' if status == 'disconnected' else 'Check the channel lock')
            holds.append({'reason': 'Buffer channel ' + status, 'detail': item['channel'] + ': ' + action
                          + ' in Buffer, then rerun measurement. Posts on this channel were left out.'})
        else:
            holds.append({'reason': 'Buffer channel not pinned', 'detail': item['channel'] + ': ' + item['reason']})
    reserved = reserved_keys(posts_read.get('native') or [])
    results, channels = verdicts(posts, now, block, config, reserved)
    counts = tally(results)
    if 'listed' in posts_read:
        pinned = [c for c in channels if c in BUFFER_CHANNEL_ID]
        history = posts_read.get('history') or 0
        activity.append({'line': 'Read ' + str(len(posts)) + ' sent posts from Buffer on ' + str(len(pinned)) + ' of '
                         + str(len(BUFFER_CHANNEL_ID)) + ' pinned channels over the last ' + str(LOOKBACK_DAYS) + ' days ('
                         + str(posts_read['imported']) + ' imported posts left unjudged, '
                         + str(posts_read['get_post_reads']) + ' per-post reads'
                         + (', ' + str(history) + ' of them from before a channel was handed to another engine, judged'
                            ' as history' if history else '') + ')'})
        quiet = [m['channel'] for m in posts_read.get('missing', [])]
        if quiet:
            activity.append({'line': 'No sent posts seen on: ' + ', '.join(quiet)})
    for cid, info in sorted(channels.items()):
        activity.append({'line': cid + ': ' + count(info['posts'], 'post') + '; by sign-up signals '
                         + ', '.join(k + ' ' + str(v) for k, v in info['verdicts'].items())
                         + '; engagement, supporting only, on ' + str(info['indicator'] or 'no metric')
                         + ' at ' + str(info['window_hours']) + ' hours, channel median '
                         + ('not available' if info['median'] is None else str(info['median'])) + ' over '
                         + count(info['mature'], 'settled post') + ('; baseline, new channel' if info['new'] else '')
                         + '; ' + ', '.join(k + ' ' + str(v) for k, v in info['engagement_verdicts'].items())})
    activity.append({'line': 'Verdicts by sign-up signals, not confirmed subscribers (GA4 sign-ups on each post\'s own utm_content over its first 7 '
                     'days; Ruling, Krish, 2026-11-12): ' + ', '.join(k + ' ' + str(v) for k, v in counts.items())
                     + '. Association only. Confirmed organic subscriptions per eligible referred reader and '
                     'consented return are unknown. These sources lack a verified reader and confirmation join.'})
    if 'listed' in posts_read:
        activity.append({'line': profile_line(profile_verdict(posts, now, block, config))})
    why = {}
    for item in results:
        if item['code']:
            why[item['code']] = why.get(item['code'], 0) + 1
    if why:
        activity.append({'line': 'Insufficient by sign-up signals because: '
                         + ', '.join(INSUFFICIENT[k] + ' ' + str(why[k]) for k in INSUFFICIENT if k in why)})
    engaged = dict.fromkeys(VERDICTS, 0)
    for item in results:
        engaged[item['engagement']['verdict']] += 1
    activity.append({'line': 'Engagement against each post\'s own channel median, supporting evidence only: '
                     + ', '.join(k + ' ' + str(v) for k, v in engaged.items())})
    activity += [{'line': line} for line in share_part(posts)[0]]
    if posts:
        activity.append({'line': source_clock.line(source_clock.record(posts, now))})
    if 'listed' in posts_read:
        found = reconcile.check(posts_read, now, root)
        activity.append({'line': found['line']})
        if found['alarm']:
            holds.append({'reason': 'Posts with no tracked subscribe route',
                          'detail': str(found['alarm_by']['buffer']) + ' made in Buffer and '
                          + str(found['alarm_by']['native']) + ' made natively since the route check went live, '
                          + str(found['untracked_alarmed']) + ' of them with a subscribe link GA4 cannot credit '
                          '(without all four tags, sent from 14 November); each post needs a four-tag subscribe link (engine/route.py) '
                          'or, on Instagram and TikTok, words pointing to the profile link'})
    if 'scheduled' in posts_read:
        early = reconcile.presend(posts_read['scheduled'], intensity.state(root, now)['urgency'], root)
        activity.append({'line': early['line']})
        holds += reconcile.presend_holds(early)
    elif posts_read.get('scheduled_error'):
        holds.append({'reason': 'Scheduled posts not checked for a subscribe route',
                      'detail': posts_read['scheduled_error'] + '; the next run reads them again'})
    lines, analytics_hold, joined = ga4_part(block, posts, config, reserved)
    activity += [{'line': line} for line in lines]
    if analytics_hold:
        holds.append(analytics_hold)
    else:
        activity.append({'line': web_analytics_activity(web_analytics_summary(block))})
    keep = keep if keep is not None else {}
    lines, hold = keyword_part(posts_read, counter, block, config, now, root, keep, len(activity))
    activity += [{'line': line} for line in lines]
    if hold:
        holds.append(hold)
    activity.append({'line': meter.cost_line('before this report')})
    activity.append({'line': 'Posted, sent, published and spent nothing'})
    objectives = [objective('new_subscribers', reason=NOT_MEASURED), boosts_objective(root, now)]
    status = 'degraded' if work_error or analytics_hold or hold else ('ready' if posts or joined else 'held')
    if status == 'held' and not holds:
        holds.append({'reason': 'Nothing to measure this run', 'detail': None})
    if work_error:
        row = outcome.row('blocked', work_error, 'lookup filed: the next run reads Buffer again; if it fails twice, '
                          'check BUFFER_API_KEY with growth.py run keys')
    elif analytics_hold:
        row = outcome.row('held_below_bar', 'ga4_join_unavailable',
                          'Check the GA4 block on the next scheduled read. Keep earlier readings separate.')
    elif posts or joined:
        row = outcome.row('advanced', str(len(posts)) + ' posts measured, ' + str(sum(counts.values())) + ' verdicts')
    elif 'note' in posts_read and posts_read['note'] == buffer_reads.NOT_INSTALLED:
        row = outcome.row('blocked', 'buffer_not_read', 'fix queued: engine/run/buffer_api.py is missing from this '
                          'checkout, so restore it from main; the GA4 part ran without it')
    elif 'note' in posts_read:
        row = outcome.row('blocked', 'buffer_not_read', 'ask queued: BUFFER_API_KEY in the measure workflow\'s '
                          'secrets is Krish\'s to add; the GA4 part ran without it')
    else:
        row = outcome.row('nothing_to_do', 'no sent post on the pinned channels in ' + str(LOOKBACK_DAYS)
                          + ' days and no GA4 rows joined')
    activity.append({'line': outcome.line(row)})
    # 1.20.0: the engine's state rides on this report too (engine/engine_state.py), so the newest live report
    # always carries it; acks are the runner's and the workspace jobs'. A keyword post waiting to be armed goes first
    # among its next steps: that is how the step reaches Krish, never the public log (measure.arm_steps).
    steps = keep.get('arm_steps')
    if steps and state is not None:
        seen = {step['line'] for step in steps}
        state = dict(state, next_steps=(steps + [step for step in state.get('next_steps') or []
                                                 if step['line'] not in seen])[:STATE_MAX['next_steps']])
    elif steps:
        holds.append({'reason': 'A keyword post waits for Krish to arm in ManyChat',
                      'detail': '; '.join(step['line'] for step in steps)[:900]})
    report = build_report(run_id(now), mode, now, revision(root), now, status, objectives, activity, [], [], holds,
                          post_metrics=post_metrics(posts, now) or None, state=state)
    return report, work_error, counts


# The report holds at most 40 activity lines; these come after the ledger's.
TAIL_LINES = 3
MAX_ACTIVITY = 40


def keyword_part(posts_read, counter, block, config, now, root, keep, used):
    """(report lines, hold or None) for the cover counter and the keyword ledger. Counts only in the lines."""
    counter_value, counter_why = counter if counter is not None else (None, measure.COUNTER_OFF)
    lines = [measure.counter_line(counter_value, counter_why)]
    try:
        rows = measure.armed_posts(root)
    except (ValueError, OSError) as exc:
        return lines, {'reason': 'Keyword ledger not kept: specs/keywords.json armed_posts could not be read',
                       'detail': str(exc)[:900]}
    if 'note' in posts_read or 'error' in posts_read:
        buffer_why = 'Buffer was not read this run (' + str(posts_read.get('note') or posts_read.get('error')) + ')'
    else:
        buffer_why = None
    ledger = measure.keyword_ledger(rows, counter_value, counter_why, posts_read.get('posts') or [], buffer_why,
                                    block, now, config)
    if keep is not None:
        keep['ledger'] = ledger
        keep['arm_steps'] = measure.arm_steps(posts_read.get('posts') or [], rows, root)
    room = MAX_ACTIVITY - used - TAIL_LINES  # never past the report's 40 lines, whatever came before
    return (lines + measure.ledger_lines(ledger, room - len(lines)))[:max(0, room)], None


def read_buffer(client, note, now):
    if client is None:
        return {'note': note}
    try:
        read = buffer_reads.sent_posts(client, instant(now) - dt.timedelta(days=LOOKBACK_DAYS), now)
    except Exception as exc:  # an outside module: keep only its name or code, never its words
        return {'error': _code(exc)}
    try:  # before it goes out: whoever scheduled it (engine/run/reconcile.py presend)
        read['scheduled'] = buffer_reads.scheduled_posts(client, now)
    except Exception as exc:
        read['scheduled_error'] = _code(exc)
    return read


def _code(exc):
    code = getattr(exc, 'code', None)
    return code if isinstance(code, str) and code.isidentifier() else type(exc).__name__


def main(argv=None, make_client=None, buffer=None, out=print, root=ROOT, environ=None):
    parser = argparse.ArgumentParser(prog='growth.py run measure auto', description=__doc__.split('\n')[0])
    parser.add_argument('--deliver', action='store_true')
    parser.add_argument('--mode', choices=('live', 'synthetic'), default='live')
    parser.add_argument('--now')
    args = parser.parse_args(argv)
    root = Path(root)
    clock = (lambda: instant(args.now)) if args.now else (lambda: instant())
    now = clock()
    client, note = buffer if buffer is not None else buffer_reads.buffer_client(environ)
    if note == buffer_reads.NOT_CONFIGURED:
        out('Buffer not configured: measuring the GA4 part only')
    elif note:
        out(note + ': measuring the GA4 part only')
    config = load_config(root)
    seen = {}

    def work(directive, pulled):
        block = web_analytics_block(directive) if pulled else _local_block(root)
        counter = measure.counter_block(directive) if pulled else _local_counter(root)
        if pulled:
            keep_web_analytics(root, directive)
            keep_subscribers(root, directive)
            _keep_counter(root, counter[0])
        state = engine_state.fields(root, intensity.state(root, clock(), directive), directive) if pulled else None
        posts_read = read_buffer(client, note, clock())
        seen['posts'] = posts_read.get('posts') or []
        report, error, counts = build(posts_read, block, clock(), root, args.mode, config, pulled, state, counter, seen)
        seen['counts'] = counts
        return report, error

    if not args.deliver:
        report, error = work(None, False)
        write_json(root / STATE_DIR / 'report-measure.json', report)
        _keep_live(seen['posts'], now, root)
        if seen['posts']:
            write_json(root / STATE_DIR / 'source-clock.json', source_clock.record(seen['posts'], now))
        out(_counts_line(seen['counts']))
        _keep_ledger(root, seen.get('ledger'), out)
        out('Dry run: report ' + report['status'] + ', payload_sha256 ' + report['payload_sha256'] + '; written to '
            + str(STATE_DIR / 'report-measure.json') + '; no Control Center call')
        out(meter.cost_line('in all'))
        return int(bool(error))
    if make_client is None:
        import growth
        make_client = growth.engine_client
    cc = make_client()
    outcome = run(cc, COMMAND, run_id(now), lambda d: work(d, True), now - dt.timedelta(days=7), clock)
    if outcome.get('report'):
        write_json(root / STATE_DIR / 'report-measure.json', outcome['report'])
    if outcome['status'] == 'succeeded':
        _post_source_clock(cc, seen.get('posts'), now, root, out)  # logged; the next run retries, never fails this one
        line = divergent.record_live(cc, seen.get('posts'), now)  # counts only; a refusal is a line, never a failure
        if line:
            out(line)
    _keep_live(seen.get('posts'), now, root)
    if 'counts' in seen:
        out(_counts_line(seen['counts']))
    _keep_ledger(root, seen.get('ledger'), out)
    for line in summary(outcome, public=True):
        out(line)
    out(meter.cost_line('in all'))
    return int(outcome['status'] != 'succeeded')


def _post_source_clock(cc, posts, now, root, out):
    """Post this run's source clock record after the measure report (a record report carries no state, so it
    never blanks the engine's state). Returns an error code, or None. Counts and codes only in the log."""
    if not posts:
        return None
    try:
        report = source_clock.report(posts, now, revision(root))
        if report is None:
            return None
        posted = cc.post_report(report)
    except Exception as exc:  # an outside call: keep only its name
        out('source clock: not recorded (' + type(exc).__name__ + ')')
        return 'source_clock_failed'
    if not posted.get('accepted'):
        out('source clock: not accepted')
        return 'source_clock_refused'
    out('source clock: recorded ' + str(len(source_clock.record(posts, now)['posts'])) + ' posts')
    return None


def _keep_live(posts, now, root):
    """The live posts' words, links removed, newest first, kept locally (ignored) as the mix plan's obvious hooks."""
    words = divergent.live_words(posts, now, LOOKBACK_DAYS)[:divergent.MAX_OBVIOUS]
    if words:
        write_json(root / divergent.LIVE_FILE, words)


def _keep_counter(root, block):
    """Keep today's counter reading in the ignored .scratch/cc/, replaced each pull and removed when none came, so
    an old reading never stands in for today's on a dry run."""
    path = Path(root) / STATE_DIR / measure.COUNTER_FILE
    if block is not None:
        write_json(path, block)
    elif path.exists():
        path.unlink()


def _local_counter(root):
    path = Path(root) / STATE_DIR / measure.COUNTER_FILE
    if not path.is_file():
        return None, measure.NO_DIRECTIVE
    try:
        kept = read_json(path)
    except (ValueError, OSError):
        return None, 'the kept counter reading could not be read'
    return measure.counter_from(kept)


def _keep_ledger(root, ledger, out):
    """Write the keyword ledger to the ignored .scratch/measure/ and log its shape only, never a figure."""
    if ledger is None:
        return
    write_json(Path(root) / measure.LEDGER_FILE, ledger)
    out(measure.ledger_public_line(ledger))


def _local_block(root):
    path = Path(root) / STATE_DIR / WEB_ANALYTICS_FILE
    return read_json(path) if path.is_file() else None


def _counts_line(counts):
    return 'measure: ' + ' '.join(k + '=' + str(counts[k]) for k in VERDICTS)


if __name__ == '__main__':
    sys.exit(main())
