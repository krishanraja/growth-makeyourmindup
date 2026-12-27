"""The weekly mix: past pieces as carousels, interleaved with memes, positive news and level-up posts.

Ruling (Krish, 2026-10-29): "For Make Your Mind Up I think the engine needs to
strategize how to repurpose all the previous posts into carousels and
intertwine them with the memes, positive news pieces, and the other filler
pieces that we decided on." Three or four posts a day on Instagram, YouTube,
TikTok and X, and Krish approves each idea and its mock once.

Deterministic and offline. From the backlog inventory (engine/backlog.py,
oldest unamplified first), the lanes in mix.json and this week's ideas, it
lays out every day of the week on each of the four channels: the channel's
daily target (four, three beside the series piece on Monday, Wednesday and
Friday), never under its floor of three, split across the lanes by their
weights with largest remainders and interleaved by smooth weighted round
robin. A piece or idea runs at most once per channel in a week. Each slot
names its concept; the concepts Krish has to approve, idea and mock, go to
him as one plan proposal behind strategy whose exact payload is the mix and
every concept_sha256, so one press approves them all (engine/concepts.py).

Learning: `mix learn` reads the verdicts the week's posts earned and joins
each to its concept and lane; `mix plan` moves a lane's weight one step inside
its bounds (mix.json, learning). Since 12 November the verdicts are by
subscribers (Ruling, Krish, 2026-11-12): the learn workflow's `mix learn
--verdicts` writes lists/mix-learn/for-<Monday>.json, which `mix plan` reads
for that week by itself. The older path reads verdict/<slot>.json under a run
folder. Nothing is invented: a lane with too few judged posts keeps its
weight.

Hooks: given --ideas, `mix plan` asks divergence-engine (engine/divergent.py) to score the plan's caption hooks and
each idea's planned Substack Note (`note`) against the live posts held here, with zero model calls, and flags a hook
that sits on the obvious one or repeats one already live (`hook_guard`); none is dropped. It is the one network read
here, dormant until Control Center serves it; --offline skips it.

Insight: --insight <sheet> adds the ideas of an insight desk sheet (the ai-harness insight-desk skill, adapter
config/insight-desk.json, checks in engine/insight_sheet.py) to this week's filler ideas in the --ideas shape, in
one lane. The sheet's hash rides beside the plan as `insight`; concept_sha256 and the proposal's words are made
exactly as before. Like --ideas, --insight also runs the hook guard above unless --offline is given. Without --insight
nothing here changes.

Decision 20 (Krish, 2026-12-10; engine/buffer_channels.py) came after the ruling above and the plan follows it. TikTok
gets no slot, because Krish uploads there by hand and nothing here may. Sunday gets none either (mix.json rest_days). X gets one post a day, counting the series
piece, and each waits in Buffer as a draft for his own approval: his yes to the plan never posts it.

Nothing here posts, schedules, sends or writes outside where --out points.
"""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import sys

from . import concepts as concept_rules
from . import buffer_channels, divergent, intensity, stale_asks
from .control_center import proposal
from .core import TIMEZONE, calendar_date, http_url, ny_time, read_json, write_json
from .social import inventory as social_inventory, max_daily_posts

ROOT = Path(__file__).resolve().parents[1]
CONFIG = 'mix.json'
SLUG = 'makeyourmindup'
DAYS = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')
# The days an idea can be set for, as content-engine's board names them. Sunday is a rest day.
ON_DAYS = ('mon', 'tue', 'wed', 'thu', 'fri', 'sat')
VERDICTS = ('works', 'neutral', 'fails', 'insufficient')
CHANNEL_NAMES = {'instagram': 'Instagram', 'youtube': 'YouTube Shorts', 'tiktok': 'TikTok', 'x': 'X'}
# A figure someone produced: money, a share, a multiple, a large count. Its claim must name that source
# (floor never 2, Krish, 29 Oct: "every number credited to its producer").
FIGURE = re.compile(r'[$£€]\s?\d|\d[\d,.]*\s?(?:%|percent\b|per cent\b|x\b|times\b|million\b|billion\b|trillion\b|[kmb]n?\b)'
                    r'|\b\d{1,3}(?:,\d{3})+\b', re.I)
LANE_NAMES = {'repurposed_carousel': 'repurposed carousels', 'meme': 'memes', 'positive_news': 'positive news',
              'level_up': 'level-up advice'}


# Configuration

def load(root=ROOT):
    """mix.json, checked against the social records: every lane placement a format its channel takes."""
    path = Path(root) / CONFIG
    cfg = read_json(path if path.is_file() else ROOT / CONFIG)
    channels = cfg['channels']
    if sorted(channels) != sorted(concept_rules.CONCEPT_CHANNELS):
        raise ValueError('mix.json channels are the concept channels: ' + ', '.join(concept_rules.CONCEPT_CHANNELS))
    times = cfg['slot_times']
    for t in times:
        dt.time.fromisoformat(t)
    if len(set(times)) != len(times):
        raise ValueError('mix.json slot_times repeat')
    if cfg['reserved']['time'] not in times:
        raise ValueError('mix.json reserved time must be one of slot_times')
    if any(day not in DAYS or not isinstance(n, int) or n < 0 for day, n in cfg['reserved']['days'].items()):
        raise ValueError('mix.json reserved days are weekday names with whole numbers')
    try:
        records = social_inventory(Path(root))['channel']
    except (ValueError, OSError):
        records = social_inventory(ROOT)['channel']
    sources = 0
    for name, lane in cfg['lanes'].items():
        w, lo, hi = lane['weight'], lane['min'], lane['max']
        if not all(isinstance(x, int) and not isinstance(x, bool) for x in (w, lo, hi)) or not 0 <= lo <= w <= hi:
            raise ValueError('lane ' + name + ': weight must be a whole number inside its min and max')
        if lane['source'] not in ('backlog', 'ideas'):
            raise ValueError('lane ' + name + ': source is backlog or ideas')
        sources += lane['source'] == 'backlog'
        if sorted(lane['placements']) != sorted(channels):
            raise ValueError('lane ' + name + ' needs one placement on each mix channel')
        for channel, fmt in lane['placements'].items():
            if fmt not in records[channel]['formats']:
                raise ValueError('lane ' + name + ': ' + fmt + ' is not a format of ' + channel)
    if sources != 1:
        raise ValueError('exactly one lane repurposes the backlog')
    learn = cfg['learning']
    if not (isinstance(learn['min_judged'], int) and learn['min_judged'] >= 1 and 0 < learn['band'] <= 1
            and isinstance(learn['step'], int) and learn['step'] >= 1):
        raise ValueError('mix.json learning needs min_judged, band and step')
    # A channel decision 20 freezes takes no post from this engine, so it gets no slot and no placement.
    frozen = buffer_channels.frozen_channels()
    cfg['by_hand'] = [c for c in channels if c in frozen]
    cfg['channels'] = [c for c in channels if c not in frozen]
    for lane in cfg['lanes'].values():
        lane['placements'] = {c: fmt for c, fmt in lane['placements'].items() if c not in frozen}
    return cfg


def lanes(root=ROOT):
    return load(root)['lanes']


def targets(root=ROOT, urgency=None):
    """{channel: (daily target, floor)} from the social records, at this urgency's caps."""
    records = social_inventory(Path(root))['channel']
    out = {}
    for channel in load(root)['channels']:
        record = records[channel]
        cap = intensity.daily_cap(record, urgency, root)
        floor = record.get('daily_posts_floor') or cap
        if cap is None or floor is None or floor > cap:
            raise ValueError(channel + ' needs a daily target and a floor no higher than it')
        most = buffer_channels.approval_only_a_day(channel)
        # No floor there: on a series day the piece's own post is that day's one.
        out[channel] = (cap, floor) if most is None else (min(cap, most), 0)
    return out


# Layout

def rest_days(cfg):
    """The days nothing publishes (mix.json rest_days; Ruling, Krish, 2026-11-02: "Let's eliminate Sunday from
    Publishing anythign permanently. Sunday is rest and planning and ideation day.")."""
    return set((cfg.get('rest_days') or {}).get('days') or ())


def is_rest_day(when, root=ROOT):
    """True when this instant falls, New York time, on a day nothing publishes. Fails closed on a bad time."""
    try:
        return DAYS[ny_time(when).weekday()] in rest_days(load(root))
    except (ValueError, TypeError, AttributeError):
        return True


def lane_formats(lane, channel):
    """The formats a lane may take on a channel: its placement in mix.json, then a short video in place of a carousel for
    an idea content-engine finished as one video (a voiceover), which no carousel can carry."""
    fmt = lane['placements'][channel]
    return (fmt, 'short-video') if fmt == 'carousel' and lane['source'] == 'ideas' else (fmt,)


def week_days(week_of):
    day = calendar_date(week_of)
    if day.weekday() != 0:
        raise ValueError('a mix week starts on a Monday')
    return [day + dt.timedelta(days=i) for i in range(7)]


def due_at(day, hhmm):
    """New York wall time on that day, with its own offset (DST changes at 02:00, before any slot)."""
    offset = ny_time(dt.datetime(day.year, day.month, day.day, 12, tzinfo=dt.timezone.utc)).utcoffset()
    clock = dt.time.fromisoformat(hhmm)
    return dt.datetime.combine(day, clock, tzinfo=dt.timezone(offset)).isoformat()


def day_times(day, cfg, target, floor):
    """The slot times the mix fills on one channel and day: its target less the series slot, never under the floor."""
    reserved = cfg['reserved']['days'].get(DAYS[day.weekday()], 0)
    count = min(len(cfg['slot_times']), max(floor, target - reserved))
    times = [t for t in cfg['slot_times'] if not (reserved and t == cfg['reserved']['time'])]
    if count > len(times):
        times = list(cfg['slot_times'])
    return times[:count]


def weights(cfg, learned=None):
    """Each lane's weight, moved one step by last week's verdicts where enough were judged."""
    out, moved = {}, {}
    rule = cfg['learning']
    tallies = (learned or {}).get('lanes') or {}
    for name, lane in cfg['lanes'].items():
        w = lane['weight']
        row = tallies.get(name) or {}
        judged = sum(int(row.get(v) or 0) for v in ('works', 'neutral', 'fails'))
        if judged >= rule['min_judged']:
            score = (int(row.get('works') or 0) - int(row.get('fails') or 0)) / judged
            step = rule['step'] if score >= rule['band'] else -rule['step'] if score <= -rule['band'] else 0
            new = min(lane['max'], max(lane['min'], w + step))
            if new != w:
                moved[name] = {'from': w, 'to': new, 'judged': judged, 'score': round(score, 2)}
            w = new
        out[name] = w
    return out, moved


def quotas(total, lane_weights):
    """Largest remainder: whole slots per lane for this many, in lane order on a tie."""
    names = list(lane_weights)
    whole = sum(lane_weights.values())
    if total <= 0 or whole <= 0:
        return {n: 0 for n in names}
    exact = {n: total * lane_weights[n] / whole for n in names}
    out = {n: int(exact[n]) for n in names}
    rest = sorted(names, key=lambda n: (-(exact[n] - out[n]), names.index(n)))
    for n in rest[:total - sum(out.values())]:
        out[n] += 1
    return out


def interleave(counts):
    """Smooth weighted round robin: each lane spread evenly through the week, deterministic."""
    names = [n for n in counts if counts[n] > 0]
    total = sum(counts[n] for n in names)
    current = {n: 0 for n in names}
    order = []
    for _ in range(total):
        for n in names:
            current[n] += counts[n]
        best = max(names, key=lambda n: (current[n], -names.index(n)))
        current[best] -= total
        order.append(best)
    return order


# Concepts

def _slug(text):
    out = ''.join(c if c.isalnum() else '-' for c in str(text).lower()).strip('-')
    while '--' in out:
        out = out.replace('--', '-')
    return out[:48].strip('-')


def backlog_pool(inventory, lane_name, lane):
    """Past pieces as carousel concepts, in the inventory's order: oldest unamplified first, then partial."""
    pool = []
    for piece in inventory.get('pieces') or []:
        if piece.get('status') == 'covered':
            continue
        open_pairs = {(f['channel'], f['format']) for f in piece.get('formats_open') or []}
        channels = [c for c, fmt in lane['placements'].items() if (c, fmt) in open_pairs]
        if not channels:
            continue
        pool.append({'concept_id': 'carousel-' + piece['piece_id'][len('piece_'):], 'lane': lane_name,
                     'idea': 'A carousel of "' + piece['title'] + '" (published ' + piece['published_at'][:10] + ')',
                     'claim': None, 'source_url': piece['url'], 'piece_id': piece['piece_id'],
                     'open': set(channels)})
    return pool


def idea_pool(ideas, lane_name, lane, week):
    """This week's ideas for one filler lane, and the ones refused with why."""
    pool, refused = [], []
    for item in ideas:
        if item.get('lane') != lane_name:
            continue
        iid = _slug(item.get('idea_id') or '')
        why = None
        if not iid:
            why = 'needs an idea_id'
        elif not isinstance(item.get('idea'), str) or not item['idea'].strip():
            why = 'needs the idea in words'
        elif item.get('source_url') is not None and not (http_url(item['source_url'])
                                                          and item['source_url'].startswith('https://')):
            why = 'source_url must be https'
        elif FIGURE.search(str(item.get('claim') or '')) and not item.get('source_url'):
            # Floor never 2 (Krish, 29 Oct): nothing made up, and every number credited to its producer.
            why = 'a claim with a number names the source that produced it'
        elif lane.get('needs_source'):
            if not item.get('source_url') or not item.get('source_date'):
                why = 'positive news names its primary source and its date'
            else:
                try:
                    dated = calendar_date(item['source_date'])
                    if not week[0] - dt.timedelta(days=lane['fresh_days']) <= dated <= week[-1]:
                        why = 'the source is not dated within ' + str(lane['fresh_days']) + ' days of the week'
                except ValueError:
                    why = 'source_date must be YYYY-MM-DD'
        if not why and item.get('day') is not None and item['day'] not in ON_DAYS:
            why = 'day is one of ' + ', '.join(ON_DAYS)
        if why:
            refused.append({'idea_id': item.get('idea_id'), 'lane': lane_name, 'why': why})
            continue
        pool.append({'concept_id': _slug(lane_name.replace('_', '-') + '-' + iid), 'lane': lane_name,
                     'idea': item['idea'].strip(), 'claim': item.get('claim'), 'source_url': item.get('source_url'),
                     'piece_id': None, 'open': set(lane['placements']), 'on': item.get('day')})
    return pool, refused


def dated_slots(times, order, pools, channel):
    """{slot index: concept} for the ideas whose day is already set, on one channel: his yes on an off-day option is for
    its board day, so it is planned on that day or not at all. In the order given, each takes the first free slot of its
    day that its lane already has, else the first free slot of that day, which then goes to its lane. Pure."""
    taken = {}
    for lane_name, concept in ((n, c) for n, pool in pools.items() for c in pool if c.get('on')):
        if channel not in concept['open']:
            continue
        free = [i for i, (day, _) in enumerate(times)
                if i not in taken and ON_DAYS[day.weekday()] == concept['on']]
        if free:
            taken[next((i for i in free if order[i] == lane_name), free[0])] = concept
    return taken


def ready(concept):
    """A concept Krish can approve: a claim, and mock files for every placement that carries media."""
    return bool(concept['claim']) and (bool(concept['mock_sha256']) or concept['text_only'])


# The plan

def plan(inventory, week_of, ideas=(), mocks=None, learned=None, root=ROOT, urgency=None, fits=None):
    """The week's mix, its concepts and the one plan proposal for Krish.

    fits: {concept_id: {channel: format}} for each concept whose finished files are known (run/weekplan.py
    placements_that_fit): it is placed on those channels only, in that format, so no slot goes to a post that would be
    held. A concept not named there is placed as mix.json says."""
    cfg = load(root)
    week = week_days(week_of)
    caps = targets(root, urgency)
    lane_weights, moved = weights(cfg, learned)
    formats = social_inventory(Path(root))['format']
    pools, refused = {}, []
    for name, lane in cfg['lanes'].items():
        if lane['source'] == 'backlog':
            pools[name] = backlog_pool(inventory, name, lane)
        else:
            pools[name], bad = idea_pool(list(ideas or ()), name, lane, week)
            refused += bad
    for concept in (c for pool in pools.values() for c in pool if c['piece_id']):
        # A past piece is in no list of ideas, so the day of its carousel comes with its finished files.
        given_day = ((mocks or {}).get(concept['concept_id']) or {}).get('day')
        concept['on'] = given_day if given_day in ON_DAYS else None
    fits = fits or {}
    for concept in (c for pool in pools.values() for c in pool if c['concept_id'] in fits):
        concept['open'] = set(concept['open']) & set(fits[concept['concept_id']])
    slots, shortfalls, used = [], [], {}
    for channel in cfg['channels']:
        target, floor = caps[channel]
        times = [(day, t) for day in week if DAYS[day.weekday()] not in rest_days(cfg)
                 for t in day_times(day, cfg, target, floor)]
        order = interleave(quotas(len(times), lane_weights))
        seen, dated = set(), dated_slots(times, order, pools, channel)
        for index, ((day, t), lane_name) in enumerate(zip(times, order)):
            pick = dated.get(index)
            lane_name = pick['lane'] if pick else lane_name
            fmt = cfg['lanes'][lane_name]['placements'][channel]
            pick = pick or next((c for c in pools[lane_name] if channel in c['open'] and c['concept_id'] not in seen
                                 and not c.get('on')), None)
            if pick:
                fmt = fits.get(pick['concept_id'], {}).get(channel, fmt)
            slot = {'slot_id': (channel + '-' + day.isoformat() + '-' + t.replace(':', '')),
                    'channel': channel, 'format': fmt, 'lane': lane_name, 'day': DAYS[day.weekday()],
                    'due_at': due_at(day, t), 'concept_id': pick['concept_id'] if pick else None}
            slots.append(slot)
            if pick is None:
                shortfalls.append({'channel': channel, 'day': day.isoformat(), 'lane': lane_name,
                                   'needs': 'a past piece with this format open' if cfg['lanes'][lane_name]['source']
                                   == 'backlog' else 'an idea for this lane'})
                continue
            seen.add(pick['concept_id'])
            used.setdefault(pick['concept_id'], (pick, []))[1].append({'channel': channel, 'format': fmt})
    mocks = mocks or {}
    concepts = []
    for cid, (pick, placements) in sorted(used.items(), key=lambda kv: (list(cfg['lanes']).index(kv[1][0]['lane']),
                                                                         kv[0])):
        given = mocks.get(cid) or {}
        concept = {'concept_id': cid, 'lane': pick['lane'], 'idea': pick['idea'],
                   'claim': given.get('claim') or pick['claim'], 'source_url': pick['source_url'],
                   'piece_id': pick['piece_id'], 'mock_sha256': list(given.get('mock_sha256') or []),
                   'placements': placements}
        concept['text_only'] = all(formats[p['format']]['min_assets'] == 0 for p in placements)
        # The inspiration card whose style the mock was made in, when Krish ticked one as an instruction (protocol
        # 1.21.0; Ruling, Krish, 2026-11-12). Not part of what he approves: it never moves concept_sha256.
        if isinstance(given.get('style_card'), str) and given['style_card'].strip():
            concept['style_card'] = given['style_card'].strip().lower()
        concept['ready'] = ready(concept)
        concept['concept_sha256'] = concept_rules.concept_sha256(concept) if concept['ready'] else None
        concepts.append(concept)
    summary = {c: {} for c in cfg['channels']}
    for slot in slots:
        summary[slot['channel']][slot['lane']] = summary[slot['channel']].get(slot['lane'], 0) + 1
    mix = {'schema': 'growth-mix/1', 'week_of': week[0].isoformat(), 'tz': TIMEZONE,
           'targets': {c: {'target': caps[c][0], 'floor': caps[c][1]} for c in cfg['channels']},
           'weights': lane_weights, 'moved': moved, 'per_channel': summary, 'slots': slots,
           'concepts': concepts, 'shortfalls': shortfalls, 'refused_ideas': refused,
           'local_only': True, 'external_writes': 0}
    mix['proposal'], mix['proposal_hold'] = None, None
    try:
        mix['proposal'] = plan_proposal(mix, cfg)
    except ValueError as exc:
        mix['proposal_hold'] = str(exc)
    return mix


def proposal_id(week_of):
    year, week = calendar_date(week_of).isocalendar()[:2]
    return SLUG + ':mix:%d-W%02d' % (year, week)


def week_part(pid, week_of):
    """True when pid is any part of the week's plan, in any version: the plan id itself or it with :p<n>.

    His no on any of them stops the week for good, whatever later versions carry (R111)."""
    base = proposal_id(week_of)
    return isinstance(pid, str) and (pid == base or (pid.startswith(base + ':p') and pid[len(base) + 2:].isdigit()))


def _and(names):
    names = list(names)
    return names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]


def _channels(names):
    names = list(names)
    if sorted(names) == sorted(CHANNEL_NAMES):
        return 'all four channels'
    return ', '.join(CHANNEL_NAMES[c] for c in names)


def concept_line(c):
    """One concept's line in the plan Krish reads; his yes binds exactly this line, his edit of it stops it."""
    head = '- ' + c['concept_id'] + ' (' + LANE_NAMES.get(c['lane'], c['lane']) + '): ' + c['idea']
    if not c['ready']:
        return head + '. Not ready, so not approved: ' + ('needs its claim and mock' if not c['claim'] else 'needs its mock')
    files = len(c['mock_sha256'])
    return (head + '. Claim: "' + c['claim'] + '" On ' + _channels(p['channel'] for p in c['placements'])
            + ', ' + (str(files) + ' mock file' + ('' if files == 1 else 's') if files else 'text only, no files')
            + '. Hash ' + c['concept_sha256'])


def _days(days):
    return ', '.join(d[:3] for d in days)


def ceiling(mix, channel):
    """The most posts a day release can allow on a channel this week: its planned target, or its policy
    bound if urgency rises (engine/intensity.py daily_cap never goes above either)."""
    most = buffer_channels.approval_only_a_day(channel)
    return max(mix['targets'][channel]['target'], max_daily_posts(channel)) if most is None else most


def _caps_line(mix, channels):
    return ', '.join(CHANNEL_NAMES[c] + ' ' + str(ceiling(mix, c)) for c in channels)


def _sections(mix, cfg):
    """(head, concept lines, tail) of the plan text Krish reads: the plan lines, one line per concept, the walls."""
    channels = cfg['channels']
    ready = {c['concept_id'] for c in mix['concepts'] if c['ready']}
    waiting = {c['concept_id'] for c in mix['concepts'] if not c['ready']}
    per_day = {}
    for slot in mix['slots']:
        row = per_day.setdefault(slot['channel'], {})
        row[slot['day']] = row.get(slot['day'], 0) + 1
    shapes = {}
    for channel in channels:
        counts = {}
        for day in DAYS:
            counts.setdefault(per_day.get(channel, {}).get(day, 0), []).append(day)
        shape = '; '.join(str(n) + ' on ' + _days(ds) for n, ds in sorted(counts.items(), reverse=True))
        shapes.setdefault(shape, []).append(channel)
    reserved = sorted({d for d, n in cfg['reserved']['days'].items() if n}, key=DAYS.index)
    lines = ['Mix for the week of ' + mix['week_of'] + ' (New York) on '
             + ', '.join(CHANNEL_NAMES[c] for c in channels) + '.']
    for shape, names in shapes.items():
        lines.append('Planned slots a day on ' + _channels(names) + ': ' + shape
                     + (' (the piece\'s own post on ' + _days(reserved) + ' is signed separately)' if reserved else '')
                     + '.')
    lines.append('Ratio (weights): ' + ', '.join(LANE_NAMES.get(n, n) + ' ' + str(w) for n, w in mix['weights'].items()) + '.')
    formats = {}
    for n, lane in cfg['lanes'].items():
        formats.setdefault(', '.join(CHANNEL_NAMES[c] + ' ' + lane['placements'][c] for c in channels), []).append(
            LANE_NAMES.get(n, n))
    lines.append('Formats: ' + '; '.join(' and '.join(names) + ' as ' + where for where, names in formats.items()) + '.')
    # The words he reads name each post placed in a lane's other format; a plan with none reads as it always has.
    other = [s for s in mix['slots'] if s['format'] != cfg['lanes'][s['lane']]['placements'][s['channel']]]
    if other:
        lines.append('Made as a video, so posted as one: ' + '; '.join(sorted(
            {CHANNEL_NAMES[s['channel']] + ' ' + s['format'] + ' ' + str(s['concept_id']) for s in other})) + '.')
    if mix['moved']:
        lines.append('Learned from last week: ' + '; '.join(
            LANE_NAMES.get(n, n) + ' ' + str(m['from']) + ' to ' + str(m['to']) + ' on ' + str(m['judged']) + ' judged posts'
            for n, m in mix['moved'].items()) + '.')
    for channel in channels:
        rows = [s for s in mix['slots'] if s['channel'] == channel]
        lanes_row = {}
        for s in rows:
            lanes_row[s['lane']] = lanes_row.get(s['lane'], 0) + 1
        filled = sum(1 for s in rows if s['concept_id'] in ready)
        wait = sum(1 for s in rows if s['concept_id'] in waiting)
        lines.append(CHANNEL_NAMES[channel] + ': ' + str(len(rows)) + ' slots, ' + ', '.join(
            str(lanes_row.get(n, 0)) + ' ' + LANE_NAMES.get(n, n) for n in cfg['lanes']) + '; ' + str(filled)
            + ' with a ready concept, ' + str(wait) + ' waiting for a mock, ' + str(len(rows) - filled - wait) + ' empty.')
    order = {}
    for slot in mix['slots']:
        if slot['channel'] == channels[0]:
            order.setdefault(slot['day'], []).append(LANE_NAMES.get(slot['lane'], slot['lane']).split()[-1])
    lines.append('Day by day on ' + CHANNEL_NAMES[channels[0]] + ': '
                 + '; '.join(d[:3] + ' ' + ', '.join(v) for d, v in order.items()) + '.')
    lines.append('')
    lines.append(_terms(mix, channels))
    if cfg['by_hand']:
        lines.append('Not in this plan: ' + ', '.join(CHANNEL_NAMES[c] for c in cfg['by_hand'])
                     + ', which Krish uploads by hand.')
    tail = []
    if mix['shortfalls']:
        tail.append('Empty slots: ' + str(len(mix['shortfalls'])) + ' (missing ideas or open past pieces), never filled'
                    ' with unapproved creative.')
    tail.append(WALLS_LINE)
    return lines, [(c, concept_line(c)) for c in mix['concepts']], tail


WALLS_LINE = 'Walls: spend 0; no comments, follows or messages.'


def _terms(mix, channels):
    return ('Concepts. Your yes approves each ready concept below at its hash: its idea, its claim, the channels'
            ' named and its mock files. A post made from it may then go out on those channels, once on each a week,'
            ' with no further ask, only in its format above, with only its mock files and its claim word for word. Each post'
            ' still needs a passing review of its own exact words and room under its channel\'s daily cap when it'
            ' goes out (at most ' + _caps_line(mix, channels) + ' a day), and must pass copy lint, the share rule, the channel lock and, on a route not yet'
            ' verified, the one capability check; a post that fails any of these is held, never posted. Delete'
            ' or change a concept\'s line and that concept and every post from it stop. Change or add any other'
            ' line and no concept is approved until a plan carrying your change is approved. Your no stops them all.'
            ' LinkedIn stays your click.' + _drafts_line(channels))


def _drafts_line(channels):
    names = [CHANNEL_NAMES[c] for c in channels if buffer_channels.approval_only_a_day(c) is not None]
    if not names:
        return ''
    return (' On ' + ' and '.join(names) + ' this yes posts nothing: each post is saved in Buffer as a draft and waits for'
            ' your approval there.')


def payload_text(mix, cfg):
    """The exact words Krish approves. Every sentence in it is what release does, no more (R101, R103)."""
    head, items, tail = _sections(mix, cfg)
    return '\n'.join(head + [line for _, line in items] + tail)


# A week too long for one approval

PAYLOAD_CAP = 8000  # engine/control_center.py proposal: an exact_payload over it is held, never cut
EVIDENCE_CAP = 12  # the report schema's evidence items a proposal carries: one mock view link per concept


def part_id(week_of, number):
    """Part 1 is the week's plan proposal itself; later parts add :p<n>, so a stop on part 1 stops them all."""
    return proposal_id(week_of) + ('' if number == 1 else ':p' + str(number))


def _part_head(mix, number, parts):
    return ['Part ' + str(number) + ' of ' + str(parts) + ' of the mix for the week of ' + mix['week_of']
            + ' (New York): more concepts under the plan in part 1, on its terms as written there.']


def _part_note(parts):
    return ('This week comes in ' + str(parts) + ' parts, one ask at a time, in order. A concept is approved only'
            ' once part 1 and its own part are; your no on any part stops every concept of the week.')


def payload_parts(mix, cfg, fits=None):
    """[(exact words, concepts)] for each part of the week, in order, each at most PAYLOAD_CAP characters.

    One part when the whole plan fits (then its words are payload_text exactly);
    otherwise part 1 carries every plan line and the concepts that fit, and each
    later part repeats the terms and carries more concept lines, so one press never
    reads past 8,000 characters (docs/MIX.md). fits(concepts) is the caller's own
    bound on a part (the record that carries its concepts, its evidence). Raises
    ValueError when one concept cannot fit a part on its own."""
    fits = fits or (lambda group: True)
    head, items, tail = _sections(mix, cfg)
    whole = '\n'.join(head + [line for _, line in items] + tail)
    concepts = [c for c, _ in items]
    if len(whole) <= PAYLOAD_CAP and fits(concepts):
        return [(whole, concepts)]
    terms = _terms(mix, cfg['channels'])
    # Worst-case numbering, so a part that fits here still fits once numbered.
    first = head + [_part_note(99)]
    later = _part_head(mix, 99, 99) + ['', terms]
    groups, current = [], []
    for concept, line in items:
        frame = first if not groups else later
        ends = tail if not groups else [WALLS_LINE]
        if len('\n'.join(frame + [line] + ends)) > PAYLOAD_CAP or not fits([concept]):
            raise ValueError('concept ' + concept['concept_id'] + ' does not fit a part of its own')
        trial = current + [(concept, line)]
        if current and (len('\n'.join(frame + [x for _, x in trial] + ends)) > PAYLOAD_CAP
                        or not fits([c for c, _ in trial])):
            groups.append(current)
            current = [(concept, line)]
        else:
            current = trial
    groups.append(current)
    parts, total = [], len(groups)
    for number, group in enumerate(groups, 1):
        frame = head + [_part_note(total)] if number == 1 else _part_head(mix, number, total) + ['', terms]
        ends = tail if number == 1 else [WALLS_LINE]
        parts.append(('\n'.join(frame + [line for _, line in group] + ends), [c for c, _ in group]))
    return parts


def plan_proposal(mix, cfg):
    text = payload_text(mix, cfg)
    ready_count = sum(c['ready'] for c in mix['concepts'])
    return proposal(proposal_id(mix['week_of']),
                    'Approve the week of ' + mix['week_of'] + ': ' + str(ready_count) + ' ideas and their mocks',
                    'One press approves the ideas and mocks for the week; posts made exactly from them may then go'
                    ' out on ' + _and(CHANNEL_NAMES[c] for c in cfg['channels']) + ', each still reviewed, at most '
                    + _caps_line(mix, cfg['channels']) + ' a day.' + _drafts_line(cfg['channels']),
                    'advice', 'strategy', 'plan_approved', exact_payload=text, reference='docs/MIX.md',
                    expires_at=stale_asks.week_ends(mix['week_of']), stage='plan')


def part_proposals(mix, cfg, fits=None, links=None):
    """([proposal], [concepts]) for each part of the week in order (payload_parts), each behind strategy at stage plan,
    each expiring when its week ends (engine/stale_asks.py), so Control Center drops it even on a day nothing runs.

    One part is plan_proposal's own words. links maps concept_id to its mock view
    links (https); a part's evidence carries the first link of each of its concepts,
    at most EVIDENCE_CAP, so he can open every mock he approves from the ask."""
    links = links or {}
    linked = lambda group: sum(1 for c in group if links.get(c['concept_id'])) <= EVIDENCE_CAP
    parts = payload_parts(mix, cfg, lambda group: linked(group) and (fits is None or fits(group)))
    out = []
    for number, (text, group) in enumerate(parts, 1):
        ready_count = sum(1 for c in group if c['ready'])
        suffix = '' if len(parts) == 1 else ' (part ' + str(number) + ' of ' + str(len(parts)) + ')'
        evidence = [{'label': 'Mock for ' + c['concept_id'], 'url': links[c['concept_id']][0]}
                    for c in group if links.get(c['concept_id'])]
        out.append(proposal(part_id(mix['week_of'], number),
                            'Approve the week of ' + mix['week_of'] + ': ' + str(ready_count) + ' ideas and their mocks'
                            + suffix,
                            'One press approves the ideas and mocks for the week; posts made exactly from them may then go'
                            ' out on Instagram, YouTube, TikTok and X, each still reviewed, at most '
                            + _caps_line(mix, cfg['channels']) + ' a day.'
                            + (' This week comes in ' + str(len(parts)) + ' parts, one at a time.' if len(parts) > 1
                               else ''),
                            'advice', 'strategy', 'plan_approved', exact_payload=text, reference='docs/MIX.md',
                            expires_at=stale_asks.week_ends(mix['week_of']), stage='plan', evidence=evidence))
    return out, [group for _, group in parts]


def spec_concepts(mix):
    """The ready concepts as the run spec carries them (run new --mix); the rest wait for their mock."""
    keep = ('concept_id', 'lane', 'idea', 'claim', 'source_url', 'piece_id', 'mock_sha256', 'placements')
    out = []
    for c in mix['concepts']:
        if c.get('ready'):
            item = {k: c[k] for k in keep}
            item['concept_sha256'] = concept_rules.concept_sha256(item)
            out.append(item)
    return out


def _line(text):
    return ' '.join(str(text).split())


def approved_map(mix, approved_text=None):
    """{concept_id: concept_sha256} as decision.json carries it once Krish approves the plan.

    approved_text is the payload he approved, his amended version when he
    changed it: a concept is approved only while its line stands in it exactly
    as the engine wrote it (spaces aside). A line he deleted or changed is not
    approved; amended_out says which.
    """
    out = {c['concept_id']: c['concept_sha256'] for c in spec_concepts(mix)}
    if approved_text is None:
        return out
    kept = {_line(line) for line in str(approved_text).split('\n')}
    lines = {c['concept_id']: _line(concept_line(c)) for c in mix['concepts'] if c.get('ready')}
    return {cid: sha for cid, sha in out.items() if lines.get(cid) in kept}


def amended_out(mix, approved_text):
    """(deleted, changed): ready concepts whose line is gone from his version, and those whose line he edited.

    Both stop: the engine never posts his edited words in place of the mock it
    hashed. changed is told apart by its hash still standing in his text, so the
    next plan can carry his words."""
    kept = {_line(line) for line in str(approved_text).split('\n')}
    text = str(approved_text)
    deleted, changed = [], []
    for c in mix['concepts']:
        if not c.get('ready') or _line(concept_line(c)) in kept:
            continue
        (changed if c['concept_sha256'] in text else deleted).append(c['concept_id'])
    return sorted(deleted), sorted(changed)


def plan_lines_changed(mix, cfg, approved_text):
    """How many of the plan's own lines (not concept lines) his version changed or dropped."""
    return lines_changed(payload_text(mix, cfg), approved_text)


def lines_changed(engine_text, approved_text):
    """How many plan lines his version changed, dropped or added (any part's words).

    The engine's own non-concept lines he changed or dropped count, and so does every
    line he added that is not his edit of a concept's own line (amended_out stops that
    concept): a term he writes in ("nothing on X this week") is his, and the engine
    cannot enforce it, so it holds the week like any other changed term (R112)."""
    kept = {_line(line) for line in str(approved_text).split('\n')}
    engine_lines = [line for line in str(engine_text).split('\n') if line.strip()]
    ours = {_line(line) for line in engine_lines}
    dropped = sum(1 for line in engine_lines if not line.startswith('- ') and _line(line) not in kept)
    # A concept line he edited replaces its own line: only a concept whose engine line is gone from his text
    # excuses one added line naming it. A second line about a concept whose line still stands is his term.
    gone = {}
    for line in engine_lines:
        if line.startswith('- ') and _line(line) not in kept:
            cid = line[2:].split(' (', 1)[0]
            gone[cid] = gone.get(cid, 0) + 1
    added = 0
    for line in str(approved_text).split('\n'):
        if not line.strip() or _line(line) in ours:
            continue
        cid = line[2:].split(' (', 1)[0] if line.startswith('- ') else None
        if cid is not None and gone.get(cid):
            gone[cid] -= 1
            continue
        added += 1
    return max(dropped, added)


# Learning

# Since 12 November the verdicts are by subscribers (Ruling, Krish, 2026-11-12: the engine reads subscribers
# every week and judges posts by subscribers, not engagement): the scheduled learn workflow
# (.github/workflows/learn.yml) reads last judged week's posts, judges each by the sign-ups its own link
# brought (engine/run/measure_auto.py subscriber_verdicts), and `mix learn --verdicts` turns them into
# lists/mix-learn/for-<Monday>.json, which `mix plan` reads for that week unless told otherwise.
LEARN_DIR = Path('lists') / 'mix-learn'
LEARN_SCHEMA = 'growth-mix-learn/1'
VERDICTS_SCHEMA = 'growth-learn-verdicts/1'


def lane_of(concept_id, cfg):
    """The lane a concept belongs to, from the id this file gives it (backlog_pool, idea_pool), or None."""
    if not isinstance(concept_id, str):
        return None
    for name, lane in cfg['lanes'].items():
        prefix = 'carousel-' if lane['source'] == 'backlog' else name.replace('_', '-') + '-'
        if concept_id.startswith(prefix):
            return name
    return None


def learn_rows(rows):
    """Tally verdict rows ({channel, lane, verdict}) by lane and by channel."""
    lanes_out, channels_out = {}, {}
    for row in rows:
        for table, key in ((lanes_out, row['lane']), (channels_out, row['channel'])):
            tally = table.setdefault(key, {v: 0 for v in VERDICTS})
            tally[row['verdict']] += 1
    return lanes_out, channels_out


def learn(specs, runs_dir=None, root=ROOT):
    """Last week's verdicts by lane and by channel, joined through each slot's concept. Local only."""
    from .run.spec import run_dir
    rows = []
    for spec in specs:
        known = concept_rules.by_id(spec)
        folder = run_dir(spec, runs_dir, root)
        for slot in spec.get('slots') or []:
            concept = known.get(slot.get('concept_id'))
            if concept is None:
                continue
            path = folder / 'verdict' / (slot['slot_id'] + '.json')
            if not path.is_file():
                continue
            try:
                value = read_json(path).get('verdict')
            except (ValueError, OSError, AttributeError):
                continue
            if value not in VERDICTS:
                continue
            rows.append({'slot_id': slot['slot_id'], 'channel': slot['channel'], 'concept_id': concept['concept_id'],
                         'lane': concept['lane'], 'verdict': value})
    lanes_out, channels_out = learn_rows(rows)
    return {'schema': LEARN_SCHEMA, 'lanes': lanes_out, 'channels': channels_out, 'posts': rows, 'local_only': True}


def learn_from_verdicts(verdicts, root=ROOT):
    """The committed learn file from the learn workflow's verdict rows: tallies by lane and channel only.

    A row whose concept names no lane of mix.json is left out and counted. No post id, concept id, word,
    URL or figure goes in: this file is committed to the public repository."""
    if not isinstance(verdicts, dict) or verdicts.get('schema') != VERDICTS_SCHEMA:
        raise ValueError('verdicts must be a ' + VERDICTS_SCHEMA + ' object')
    if verdicts.get('basis') != 'subscribers':
        raise ValueError('the mix learns from subscriber verdicts only (Ruling, Krish, 2026-11-12)')
    for key in ('for_week_of', 'judged_week_of'):
        if calendar_date(verdicts.get(key)).weekday() != 0:
            raise ValueError(key + ' is a Monday')
    cfg = load(root)
    rows, unknown, because = [], 0, {}
    for row in verdicts.get('rows') or []:
        if not isinstance(row, dict) or row.get('verdict') not in VERDICTS or row.get('channel') not in cfg['channels']:
            raise ValueError('each row needs a verdict and one of the mix channels')
        lane = lane_of(row.get('concept_id'), cfg)
        if lane is None:
            unknown += 1
            continue
        rows.append({'channel': row['channel'], 'lane': lane, 'verdict': row['verdict']})
        if row['verdict'] == 'insufficient' and isinstance(row.get('code'), str):
            because[row['code']] = because.get(row['code'], 0) + 1
    lanes_out, channels_out = learn_rows(rows)
    counts = dict(verdicts.get('counts') or {})
    counts.update(joined_to_a_lane=len(rows), no_lane=unknown, insufficient_because=because)
    return {'schema': LEARN_SCHEMA, 'basis': 'subscribers', 'for_week_of': verdicts['for_week_of'],
            'judged_week_of': verdicts['judged_week_of'], 'lanes': lanes_out, 'channels': channels_out,
            'counts': counts}


def learned_for(week_of, root=ROOT):
    """(learn file, its path) committed for this week's plan, or (None, None) when there is none."""
    path = Path(root) / LEARN_DIR / ('for-' + calendar_date(week_of).isoformat() + '.json')
    if not path.is_file():
        return None, None
    value = read_json(path)
    if not isinstance(value, dict) or value.get('schema') != LEARN_SCHEMA or value.get('for_week_of') != week_of:
        raise ValueError(str(LEARN_DIR / path.name) + ' is not a learn file for the week of ' + week_of)
    return value, path


# Command line

LIVE_FILE = divergent.LIVE_FILE  # written by growth.py run measure auto


def hook_guard(mix, ideas, client_factory, live_path):
    """divergence-engine's score on the plan's hooks against the live posts held here (zero model calls), added to
    the plan as hook_guard: a repeated or obvious hook is flagged, never dropped. Dormant until served."""
    try:
        client = client_factory() if client_factory else None
    except ValueError:
        client = None
    path = Path(live_path)
    live = read_json(path) if path.is_file() else []
    guard = divergent.guard_hooks(client, mix, ideas, live if isinstance(live, list) else [])
    mix['hook_guard'] = guard
    print('hooks: ' + guard['note'], file=sys.stderr)
    for flag in guard['flags']:
        print('  flagged ' + flag['status'] + ': ' + flag['where'] + ' (' + flag['why'] + ')', file=sys.stderr)
    return guard


def insight_ideas(path, lane, ideas, root=ROOT):
    """(ideas, record): --ideas with the insight sheet's ideas added in the same shape, and the sheet's provenance
    for the plan (engine/insight_sheet.py). The sheet is checked first; an invalid one is a ValueError and no plan.
    The record sits beside the plan, never in its proposal, so concept_sha256 and the plan's words are unchanged."""
    from . import insight_sheet
    sheet = insight_sheet.load(path, insight_sheet.known_methods())
    lane = lane or insight_sheet.adapter(root)['hook']['default_lane']
    lanes = {name for name, cfg in load(root)['lanes'].items() if cfg['source'] == 'ideas'}
    ideas = list(ideas or ())
    added, _, record = insight_sheet.to_ideas(sheet, lane, lanes, {(i.get('lane'), i.get('idea_id')) for i in ideas
                                                                      if isinstance(i, dict)})
    return ideas + added, record


def command(argv, root=ROOT, client_factory=None):
    if argv and argv[0] in ('offdays', 'topup', 'clock'):
        from .offday import command as offday
        return offday(argv, root)
    parser = argparse.ArgumentParser(prog='growth.py mix', description='The weekly mix and its learning. Offline.',
                                     epilog='Also: offdays, topup and clock, the off-day lane '
                                            '(engine/offday.py; growth.py mix offdays --help).')
    sub = parser.add_subparsers(dest='action', required=True)
    p = sub.add_parser('plan', help="lay out the week and the one plan proposal of Krish's ideas and mocks")
    p.add_argument('--week-of', required=True, help='the Monday, YYYY-MM-DD')
    p.add_argument('--inventory', default=str(Path('.scratch') / 'backlog' / 'inventory.json'))
    p.add_argument('--ideas', help='JSON list of filler ideas: idea_id, lane, idea, claim, source_url, source_date')
    p.add_argument('--insight', help='an insight desk sheet (insight-sheet/1, engine/insight_sheet.py): its ideas join '
                   'the week as filler ideas, checked first; config/insight-desk.json')
    p.add_argument('--insight-lane', help='the filler lane the sheet\'s ideas go to (default: the adapter\'s '
                   'hook.default_lane)')
    p.add_argument('--mocks', help='JSON map concept_id to {claim, mock_sha256}')
    p.add_argument('--learn', help='a mix learn file from last week (default: ' + str(LEARN_DIR / 'for-<week-of>.json')
                   + ' when the learn workflow committed one)')
    p.add_argument('--no-learn', action='store_true', help='plan on mix.json weights alone')
    p.add_argument('--urgency', type=int, choices=range(1, 6))
    p.add_argument('--live', help='JSON list of live post words for the hook score (default: ' + str(LIVE_FILE) + ')')
    p.add_argument('--offline', action='store_true', help='no divergence-engine hook score, even when served')
    p.add_argument('--out')
    lp = sub.add_parser('learn', help="last week's verdicts by concept, lane and channel")
    lp.add_argument('specs', nargs='*'); lp.add_argument('--runs-dir'); lp.add_argument('--out')
    lp.add_argument('--verdicts', help='the learn workflow\'s subscriber verdicts (' + VERDICTS_SCHEMA + ')')
    args = parser.parse_args(argv)
    if args.action == 'plan':
        learned = read_json(args.learn) if args.learn else None
        if learned is None and not args.no_learn:
            learned, path = learned_for(args.week_of, root)
            if path is not None:
                print('learned from ' + (LEARN_DIR / path.name).as_posix(), file=sys.stderr)
        ideas = read_json(args.ideas) if args.ideas else ()
        insight = None
        if args.insight:
            try:
                ideas, insight = insight_ideas(args.insight, args.insight_lane, ideas, root)
            except (OSError, ValueError) as error:
                print(str(error), file=sys.stderr)
                return 1
        mix = plan(read_json(args.inventory), args.week_of, ideas,
                   read_json(args.mocks) if args.mocks else None, learned,
                   root, args.urgency if args.urgency else intensity.state(root)['urgency'])
        if insight is not None:
            mix['refused_ideas'] += insight['refused']
            mix['insight'] = insight
        if (args.ideas or args.insight) and not args.offline:
            hook_guard(mix, ideas, client_factory, args.live or Path(root) / LIVE_FILE)
    elif args.verdicts:
        if args.specs:
            parser.error('learn takes specs or --verdicts, not both')
        mix = learn_from_verdicts(read_json(args.verdicts), root)
    else:
        if not args.specs:
            parser.error('learn needs specs or --verdicts')
        mix = learn([read_json(s) for s in args.specs], args.runs_dir, root)
    if args.out:
        write_json(args.out, mix)
        print('written locally to ' + args.out + '; no external write')
    else:
        print(json.dumps(mix, indent=2, ensure_ascii=False))
    return 0
