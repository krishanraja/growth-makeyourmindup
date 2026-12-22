"""Executable specification for an invented cohort only. No provider adapter, credentials or scheduler.

See docs/REFERRAL-EVIDENCE.md. Small integers stand for invented joins inside the publication.
No such joins are in the Growth evidence. The only return values are totals, unknowns and codes.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from urllib.parse import parse_qsl, urlsplit

from engine import buffer_channels, route, subscribe_gate
from engine.core import acquisition, instant
from engine.run import buffer_reads, ga4, measure


def variant(piece, placement, approval, readback, status=None, at=None):
    """Exercise the real route builder, gate, Buffer reader and acquisition handoff with inert text."""
    if not approval or approval.get('scope') != 'test-only' or approval.get('decision') != 'approved':
        return 'no_exact_approval'
    digest = sha256(dumps([piece, placement], separators=(',', ':'), sort_keys=True).encode()).hexdigest()
    if approval.get('sha256') != digest:
        return 'payload_changed'
    if readback != ('fixture_sent', digest):
        return 'delivery_unverified'
    if placement.get('promise') != 'no_timing':
        # Even a recent issue cannot authorise language about the next issue.
        return 'reject_and_return' if timing(status, at, True) == 'no_timing' else 'timing_review_only'
    channel = placement['channel']
    if channel not in ('threads', 'substack-notes') or placement['organic'] is not True:
        return 'scope'
    target = route.link_field(channel, piece['id'])
    if (target['field'], target['url']) != (placement['field'], placement['subscribe']):
        return 'subscribe_route'
    key = route.item_content(piece['id'], channel)
    tags = {'utm_source': channel, 'utm_medium': 'social', 'utm_campaign': 'growth', 'utm_content': key}
    article = urlsplit(placement['article'])
    if (article.scheme, article.netloc, article.path, article.fragment, placement['placement']) != (
            'https', 'home.makeyourmindup.ai', '/p/' + piece['slug'], '', key):
        return 'piece_route'
    for url in (placement['article'], placement['subscribe']):
        if sorted(parse_qsl(urlsplit(url).query, keep_blank_values=True)) != sorted(tags.items()):
            return 'source_tags'
    subscription = placement['subscribe']
    text = 'TEST ONLY ' + placement['article']
    metadata = {}
    if target['in_words']:
        text += ' ' + subscription
    else:
        metadata = {'substack': {'linkAttachment': {'url': subscription}}}
    channel_id = buffer_channels.BUFFER_CHANNEL_ID[channel]
    line = {'buffer_channel_id': channel_id, 'words': text, 'meta': {'metadata': metadata}}
    if buffer_channels.write_errors(channel, channel_id, day='2026-12-22') or route.line_errors(line, 5):
        return 'existing_gate'
    local = {'text': text, 'metadata': metadata.get(subscribe_gate.SERVICE.get(channel, channel), {})}
    links = ga4.own_links(buffer_reads._words(local))
    if len(links) != 2 or any(l['utm_content'] != key or l['credited_source'] != channel for l in links):
        return 'readback_route'
    original = acquisition(placement['article'])['original']
    if acquisition(subscription, previous=original, internal=True) != {'original': tags, 'placement': tags}:
        return 'handoff_lost'
    return 'fixture_verified'


def timing(status, now, release_ready=False):
    """A fixture proposal, never publisher authority. Any missing proof removes the timing claim."""
    if not now or not isinstance(status, dict) or status.get('schema') != 'makeyourmindup-publication/1':
        return 'no_timing'
    if (status.get('publication') != 'makeyourmindup' or status.get('newsletter') != 'Brain Food'
            or status.get('state') != 'sending' or status.get('sending') is not True
            or status.get('max_age_days') != 7 or release_ready is not True):
        return 'no_timing'
    try:
        sent, checked = (instant(status[k]) for k in ('last_brain_food_sent', 'checked_at')
                         if isinstance(status.get(k), str) and status[k])
        now = instant(now)
    except (KeyError, TypeError, ValueError):
        return 'no_timing'
    # Fixture freshness matches the 15-minute status cache. Seven days is the publication limit.
    if sent <= checked <= now and (now - sent).total_seconds() <= 7 * 86400 and (now - checked).total_seconds() <= 900:
        return 'timing_review_only'
    return 'no_timing'


@dataclass(frozen=True)
class Event:
    """NY days from the matched pair's read-back day. Tick orders events on a day, after delivery."""
    seq: int
    person: int
    kind: str
    day: int = 0
    tick: int = 1
    channel: str = 'threads'
    consent: bool = False
    source: str = 'threads'
    publication_key: int = 0
    allow_return: bool = False


@dataclass(frozen=True)
class Input:
    events: tuple
    # Separate control total for the same confirmed records. Missing or contradictory is never zero.
    confirmations: tuple | None
    receipt_total: int | None
    as_of: int = 40
    cycle: int = 1
    sources_complete: bool = False
    join_permitted: bool = False
    return_coverage: bool = False
    clean_paid_check: bool = False
    delivery_verified: bool = False


def unique(events):
    records = {}
    for e in events:
        if not isinstance(e, Event) or any(type(n) is not int or n < 0 for n in
                                          (e.seq, e.person, e.day, e.tick, e.publication_key)):
            raise ValueError('only synthetic integer keys are accepted')
        if records.setdefault(e.seq, e) != e:
            raise ValueError('event_conflict')
    return sorted(records.values(), key=lambda e: (e.day, e.tick, e.seq))


ARMS = ('threads', 'substack-notes')
LABELS = {'threads': 'threads', 'substack-notes': 'notes'}


def unknown(reason):
    return {'status': reason, 'eligible': None, 'confirmed': None, 'rate': None, 'return_rate': None}


def evaluate(data):
    """Synthetic evidence only. Each new person belongs to at most one first eligible placement.

    Landing permission, explicit subscription request and subsequent return permission are independent.
    A visit is supplied only if the publisher has verified human, new, nonsuppressed organic eligibility.
    A refusal is an explicit form refusal, never a request to retry. There is no sending interface.
    """
    if not isinstance(data, Input):
        return unknown('unreadable')
    if not all(ok is True for ok in (data.delivery_verified, data.clean_paid_check, data.join_permitted)):
        return unknown('blocked')
    if (data.sources_complete is not True or type(data.as_of) is not int or data.as_of < 7
            or type(data.cycle) is not int or data.cycle < 1):
        return unknown('incomplete_window')
    mapping, approved, _ = measure.load_sources()
    if not approved:
        return unknown('classification_unavailable')
    visits, pending, refused, confirmed, identities, returns = {}, {}, set(), {}, {}, set()
    clicks, excluded, repeat, unsubscribed, withdrawn = 0, 0, 0, set(), set()
    invalid = None
    if (data.confirmations is None or type(data.receipt_total) is not int or data.receipt_total < 0):
        invalid = 'confirmation_unavailable'
    items = unique(data.events + (data.confirmations or ()))
    if any(e.kind == 'confirmed' for e in data.events) or any(e.kind != 'confirmed' for e in data.confirmations or ()):
        return unknown('wrong_evidence_source')
    for e in items:
        person, kind, day = e.person, e.kind, e.day
        if day > data.as_of or day < 0:
            continue
        if kind in ('withdrawn', 'unsubscribed', 'suppressed'):
            withdrawn.add(person)
            if kind == 'unsubscribed':
                unsubscribed.add(person)
            pending.pop(person, None)
            returns.discard(person)
            continue
        if person in withdrawn:
            continue
        if kind == 'click':
            clicks += 1
            continue
        if kind in ('excluded_existing', 'excluded_bot', 'excluded_paid', 'excluded_import', 'excluded_resubscribe'):
            excluded += 1
            withdrawn.add(person)
            continue
        if kind == 'landing':
            if e.consent is not True or day > 6:
                excluded += 1
                continue
            if e.channel not in ARMS or e.source != LABELS[e.channel] or mapping.get(e.source) != 'organic':
                return unknown('unresolved_source')
            if person in visits:
                first = visits[person]
                if first.channel != e.channel and (first.day, first.tick) == (day, e.tick):
                    return unknown('ambiguous_first_touch')
                repeat += 1
                continue
            visits[person] = e
            continue
        if person not in visits or day < visits[person].day:
            if kind == 'confirmed':
                invalid = 'confirmation_unmatched'
            continue
        if kind == 'returned':
            if (e.consent is True and person in confirmed and confirmed[person].allow_return is True
                    and 1 <= day - confirmed[person].day <= 30):
                returns.add(person)
            continue
        if day > 6:
            continue
        if kind == 'refused':
            refused.add(person)
            pending.pop(person, None)
        elif kind == 'pending' and e.consent is True and person not in refused and person not in confirmed:
            if (day, e.tick) <= (visits[person].day, visits[person].tick):
                return unknown('ambiguous_request_order')
            pending.setdefault(person, e)
        elif kind == 'confirmed':
            if (not e.publication_key or e.consent is not True or e.source != visits[person].source
                    or e.channel != visits[person].channel):
                invalid = 'confirmation_mismatch'
                continue
            if person in confirmed:
                if confirmed[person].publication_key != e.publication_key:
                    invalid = 'identity_conflict'
                continue
            if (person not in pending or (day, e.tick) <= (pending[person].day, pending[person].tick)
                    or identities.setdefault(e.publication_key, person) != person):
                invalid = 'unmatched_or_duplicate_identity'
                continue
            confirmed[person] = e
            pending.pop(person)
        elif kind in ('redirect', 'fallback', 'ga4', 'mail_open', 'accepted_http', 'timeout'):
            pass
        elif kind != 'pending':
            return unknown('unknown_event')
    if not invalid and len(confirmed) != data.receipt_total:
        invalid = 'confirmation_gap'
    out = {'status': invalid or 'verified_fixture', 'clicks': clicks, 'eligible': len(visits),
           'excluded': excluded, 'repeat_visits': repeat, 'refused': len(refused), 'pending': len(pending),
           'confirmed': None, 'rate': None, 'return_n': None, 'returned': None, 'return_rate': None,
           'unsubscribed': len(set(confirmed) & unsubscribed)}
    if invalid:
        out.update(pending=None, unsubscribed=None)
        return out
    out['confirmed'] = len(confirmed)
    out['rate'] = len(confirmed) / len(visits) if visits else None
    out['arms'] = {}
    for channel in ARMS:
        eligible = {p for p, v in visits.items() if v.channel == channel}
        n = len(eligible & set(confirmed))
        out['arms'][channel] = {'confirmed': n, 'eligible': len(eligible),
                                'rate': n / len(eligible) if eligible else None}
    # Close the last possible confirmation date plus 30 full New York return dates.
    if data.as_of >= 37 and data.return_coverage is True:
        mature = {p for p, receipt in confirmed.items() if receipt.allow_return is True} - withdrawn
        out.update(return_n=len(mature), returned=len(returns & mature),
                   return_rate=len(returns & mature) / len(mature) if mature else None)
        for channel, arm in out['arms'].items():
            base = {p for p in mature if visits[p].channel == channel}
            arm.update(return_n=len(base), returned=len(returns & base),
                       return_rate=len(returns & base) / len(base) if base else None)
    return out


class LocalCheck:
    """Single attempt per explicitly requested fixture cycle. Historical totals are never current evidence."""
    def __init__(self):
        self.last = None
        self.attempts = 0

    def run(self, read, *, enabled=False):
        if enabled is not True:
            return unknown('stopped')
        self.attempts += 1
        try:
            data = read()
            result = evaluate(data)
        except (OSError, ValueError, TypeError):
            return unknown('unreadable')
        if result['status'] != 'verified_fixture':
            return result
        version = (data.cycle, data.as_of)
        if self.last and (version < self.last[0] or version == self.last[0] and result != self.last[1]):
            return unknown('older_or_conflicting_snapshot')
        self.last = version, deepcopy(result)
        return result
