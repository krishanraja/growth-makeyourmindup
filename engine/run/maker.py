"""Lane L0, the maker: the next New York days' Buffer drafts of the assets and captions content-engine finished.

Ruling (Krish, 2026-11-26): "I believe that growth should move all asset production to Content Engine." Content-engine
makes every asset and writes every caption and title (its channel_captions.py, at make time); this maker makes
nothing. It builds Buffer drafts from the finished files and the captions exactly as content-engine wrote them, checks
them, and hands them off for release to schedule.

`growth.py run maker [--deliver]` runs in GitHub Actions (.github/workflows/maker.yml) at
04:30 UTC, just before or after New York midnight. Without --deliver it is a dry run: it
reads Control Center and Buffer, checks and reviews the captions, and creates no draft and
writes nothing to Control Center.

The days it makes (make_days): the slots of today in New York not yet due within release's
lead (MIN_LEAD), plus all of tomorrow's, so a late or missed scheduled run never skips a day;
what an earlier run made is already_made, so the overlap makes nothing twice. By hand, --day
names today or tomorrow in New York and nothing else. Each day is made under its own week's
plan. For each week, in order:

1. His authority: engine/run/autorelease.py week_state, the same rules release applies
   (the plan read back from Control Center by digest, his stops through decision.cc_readback,
   and his approved board options or a matching weekly decision). A decline or hold
   blocks the week. A slot outside the approved mix is never made.
2. The week's slots, from the slots record the handoff wrote beside the plan
   (cc_records.SLOTS, keyed by the plan's part digests). They are checked twice before
   use: rebuilt with the handoff's own validate_mix_plan against the concepts each part
   carries (so every concept's channels are exactly its slots), and the plan lines of
   part 1, the words he approved, must be the lines these slots make (mix._sections).
   Anything else holds loudly as slots_differ_from_plan.
3. For each slot due on those days on Instagram, YouTube, TikTok or X (never LinkedIn)
   whose concept is approved and not stopped: one draft per concept, channel and week,
   marked taken before any draft is saved, so one run never makes two. A concept already
   in the week's derived index is already_made. A draft in Buffer that carries its claim
   but was never indexed (a run that stopped between the save and the handoff) is
   adopted: rebuilt from Buffer, its words checked, its share declared and reviewed blind,
   and handed off, never made again. A post that is not a draft carrying the claim, or
   more than one, holds loudly as made_not_handed_off.
4. The files, by the week's mock manifest (cc_records.MOCKS, sha256 to Drive file
   id, its highest version): the finished assets content-engine made, each downloaded from
   its Drive download link and hashed; a file not in the manifest holds as
   mock_file_missing, one whose bytes differ as mock_hash_mismatch. A placement takes the
   files its format takes (release.format_shape): every picture for a carousel, the video
   for YouTube, the first picture (the cover) for one image, none for text. Buffer gets the
   same Drive link, so release rebuilds the post from exactly those bytes.
5. The words: the caption content-engine wrote for the concept and channel (or
   "channel:format"), carried in the same manifest's `captions` with the YouTube title
   (the mix dispatch's `mock_captions`, from content-engine's piece manifest). This maker
   never writes or rewrites a word. A slot with no caption holds as caption_missing. The
   caption must carry the claim word for word (concepts.carries), fit the channel, pass
   content-engine's copy lint (release.copy_errors), the share rule
   (release.share_ask_errors) and the voice check, or it holds with that code and goes back
   to content-engine. Then the maker adds the subscribe route itself, never the model, only
   when the caption carries none (with_route; Ruling, Krish, 2026-11-11: at U4 and U5 every
   post carries one): "Subscribe: " and the tagged subscribe page (route.subscribe_url,
   utm_content the slot id) on X and YouTube, "Brain Food, free every Saturday: link in bio." on Instagram and
   TikTok. Never twice, never on LinkedIn, and never past the channel's own limit
   (CHANNEL_LIMIT): a route that does not fit holds the slot as subscribe_route_too_long.
   These are the final words: the review, Buffer and release all see exactly them.
6. The review: an Anthropic call declares the share block of the fixed words (who would
   send it to whom), and a separate call that sees only the post's format, its words and
   its files' blind names, under the blind send-test lens (social/share.json). Its answer
   is compared with the declared share block (share.compare_send_test) and judged again,
   at the draft's own payload_sha256, by spec.review_reason, the one judge release uses.
   It is maker-attested, not an independent judge (docs/CONCEPT-MANIFEST.md). Content-engine's
   10/10 judges ran when it made the asset; for a carousel or a Short the maker binds that
   pass to the saved post (judges.bind) so it counts once live.
7. With --deliver: the draft is saved in Buffer with saveToDraft true and no due time
   (buffer_drafts.DraftBuffer.create_draft) and read back. A readback that is not a draft
   with no due time stops the whole run at once, loud (draft_not_a_draft): Buffer queued
   it, and no further draft is made. Otherwise it is rebuilt with autorelease.draft_line
   and handed off at once, that draft alone, in-process through engine/run/handoff.py
   (growth-go-live-manifest, its concept_id and review), which records the review and the
   day's index that release reads; a crash, a refused key or a timeout later in the run
   never strands it. A handoff that does not record it stops the run (handoff_incomplete).
   Nothing here schedules, publishes or deletes; release.yml schedules each post, later,
   only while every gate still passes.

With no approved mix the maker drafts nothing. In every week, a missing plan gets one
notice (tell_no_plan) and a reported plan awaiting a board decision gets one ask
(raise_ask). Until 26 December 2026 that stopped with the standing plan's last week, so
a later week could wait on his yes and report green. Only a week of a standing plan he
declined keeps the ordinary holds, with no notice or ask (declined_weeks, make_week).
A week whose only days in this run are rest days (the Sunday that ends a past week) has nothing
to make: it is skipped and its hold, if any, noted in skipped_weeks, never failing the run.

Anthropic calls retry a busy API (anthropic_api.MAX_ATTEMPTS, retry-after honoured, under
MAX_WAIT seconds of waiting); once a call gives up the run stops loudly. The run has a
deadline, RUN_BUDGET after it starts: no Anthropic call reaches past it and no slot is
started after it (maker_out_of_time, loud), which leaves JOB_LIMIT - RUN_BUDGET for the last
slot's Buffer and Control Center work under the job's 30-minute limit, whatever the slot count.

Without ANTHROPIC_API_KEY (the share declaration and the blind review) it holds loudly
(anthropic_key_missing) and reads nothing.
Output is one JSON line of counts and reason codes: never words, URLs, ids or keys.
"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time

from engine import (concepts as concept_rules, engine_state, intensity, mix as mix_rules, route, stale_asks,
                    subscribe_gate, voice as voice_check)
from engine.buffer_channels import BUFFER_CHANNEL_ID
from engine.cc_loop import decisions_paged, revision
from engine.control_center import SLUG, ProtocolError, build_report, proposal
from engine.core import instant, ny_time, read_json
from engine.packs import x_weight
from engine.run import autorelease, buffer_api, cc_records, cover_gate, handoff, release
from engine.run.anthropic_api import CALL_WORST, GAVE_UP, KEY_ENV, Anthropic, AnthropicAuthError, AnthropicError
from engine.run.anthropic_api import meter_body as anthropic_meter_body
from engine.run.buffer_api import BufferAuthError, BufferError, CarryHold
from engine.run.buffer_drafts import DraftBuffer
from engine.run.spec import ny_midnight, review_reason
from engine.run import judges
from engine.share import JOBS, StaleSendTest, compare_send_test, share_errors, slot_send_test_request
from engine.social import inventory

ROOT = Path(__file__).resolve().parents[2]
DRIVE_URL = 'https://drive.usercontent.google.com/download?id={}&export=download'
MIN_LEAD = dt.timedelta(minutes=60)  # a slot due sooner is not made: release needs time to read it
CALLS_PER_SLOT = 2  # the share declaration of the caption, then the blind review
JOB_LIMIT = 30 * 60  # seconds: maker.yml timeout-minutes
RUN_BUDGET = 20 * 60  # seconds after the start: no Anthropic call reaches past it and no slot starts after it
DRAFT_LOOKBACK = dt.timedelta(days=7)  # drafts listed from the week's Monday less this, by when they were created
WORDS_MAX = {'x': 270, 'instagram': 600, 'tiktok': 600, 'youtube': 600}
# Each maker channel's own post limit, which the subscribe route the maker adds never takes a post past: X counts 280
# weighted characters, a link as 23 (engine/packs.py x_weight); an Instagram or TikTok caption takes 2,200 and a
# YouTube description 5,000 characters.
CHANNEL_LIMIT = {'x': 280, 'instagram': 2200, 'tiktok': 2200, 'youtube': 5000}
# Instagram and TikTok: the profile link is the subscribe page. The words name Brain Food (Ruling, Krish, 2026-12-01:
# "Yes to all"); the old line stays recognised so drafts saved before the change still read back cleanly.
PROFILE_ROUTE = 'Brain Food, free every Saturday: link in bio.'
OLD_PROFILE_ROUTES = ('Subscribe: link in bio.',)
TITLE_MAX = 90
YOUTUBE_CATEGORY = '28'  # Science and Technology
NAMES = {'x': 'X', 'instagram': 'Instagram', 'tiktok': 'TikTok', 'youtube': 'YouTube Shorts'}
LIVE = ['scheduled', 'sending', 'sent']
STATE_DIR = Path('.scratch') / 'cc'

# With no approved weekly mix (Ruling, Krish, 2026-11-12)
STANDING_PLAN = Path('specs') / 'standing-plan.json'
# What week_state says when the week has no approved mix yet, waiting on the plan or on his press: the maker makes
# nothing and asks him once. Every other hold (a record that does not match, a hash, a stop) stays as it was.
NO_APPROVED_MIX = ('mix_plan_not_reported', 'mix_not_approved', 'mix_not_proposed')
# The first of those is not his to answer: no plan was ever built and sent, so there is nothing on the board to press.
# It is told as a hold naming the session's step, never as an ask, and a second week running fails that week's first run.
NO_PLAN = 'mix_plan_not_reported'
NO_PLAN_TWICE = 'no_mix_plan_two_weeks_running'
ASK_TITLE = "This week's mix isn't approved"
CONTENT_BOARD = 'https://controlcenter.krishraja.com/#/content?week='

SHARE_RULE = ('Declare the share: the one specific person who would send this post to one other specific person.'
              ' sender and receiver each name one person by role and relationship (for example: a head of operations'
              ' at a mid-size insurer; her CFO, who signs off the pilot budget), never a crowd. job is the one job'
              ' sending it does for the sender. dm_line is the short message the sender would type with it, in their'
              ' own words. moment is the everyday situation that brings the post to mind.')
VOICE = {'personal': 'a personal account. Write as a person quietly pleased to share something useful: sincere,'
                     ' warm and humble. First person is fine; never invent a feeling, an experience or a result.',
         'publication': "the publication's account. Speak as makeyourmindup, as we where needed: clear, useful and"
                        ' visually specific, dryly funny only where it is earned.'}
SHARE_SCHEMA = {'type': 'object', 'additionalProperties': False, 'required': ['share'],
                'properties': {'share': {'type': 'object', 'additionalProperties': False,
                                         'required': ['sender', 'receiver', 'job', 'dm_line', 'moment'],
                                         'properties': {'sender': {'type': 'string'}, 'receiver': {'type': 'string'},
                                                        'job': {'type': 'string', 'enum': list(JOBS)},
                                                        'dm_line': {'type': 'string'}, 'moment': {'type': 'string'}}}}}
# The words are content-engine's caption, fixed before the maker sees them, so only their share is declared.
DECLARE_SYSTEM = '\n'.join([
    'You read the words of one social post for makeyourmindup that is already written. Never change or judge the'
    ' words; only declare who would share them.',
    SHARE_RULE,
    'Answer only with the JSON the schema asks for.'])
NULLABLE = lambda schema: {'anyOf': [schema, {'type': 'null'}]}
REVIEW_SCHEMA = {
    'type': 'object', 'additionalProperties': False, 'required': ['would_send', 'receiver', 'job', 'dm_line', 'why'],
    'properties': {'would_send': {'type': 'boolean'}, 'receiver': NULLABLE({'type': 'string'}),
                   'job': NULLABLE({'type': 'string', 'enum': list(JOBS)}), 'dm_line': NULLABLE({'type': 'string'}),
                   'why': {'type': 'string'}}}


class Held(Exception):
    """One slot holds, with a code; loud ones fail the run so GitHub emails Krish."""

    def __init__(self, code, loud=False):
        self.code, self.loud = code, loud
        super().__init__(code)


class Stop(Exception):
    """The whole run stops at once, loudly: no further draft is made. What was made is already handed off."""

    def __init__(self, code):
        self.code = code
        super().__init__(code)


class Tally:
    def __init__(self):
        self.counts, self.holds, self.loud = {}, {}, []

    def count(self, outcome, n=1):
        self.counts[outcome] = self.counts.get(outcome, 0) + n

    def hold(self, code, loud=False, n=1):
        self.count('held', n)
        self.holds[code] = self.holds.get(code, 0) + n
        if loud:
            self.loud.append(code)


def drive_url(file_id):
    return DRIVE_URL.format(file_id)


def make_days(now):
    """The New York days a scheduled run makes: today while a slot of it can still be released (its end is more
    than MIN_LEAD away), and tomorrow, whole. A late run so never skips a day; the overlap is already_made."""
    today = ny_time(now).date()
    tomorrow = today + dt.timedelta(days=1)
    return [day for day in (today, tomorrow) if day == tomorrow or ny_midnight(tomorrow) - now > MIN_LEAD]


def is_draft(post):
    """True only for a post Buffer reads back as a draft with no due time: dueAt null or absent, never set."""
    return isinstance(post, dict) and post.get('status') == 'draft' and post.get('dueAt') is None


# The week's plan, slots and mock manifest, read back from Control Center

def read_plan(cc, monday):
    """(parts, [(proposal, part record)]) of the plan in force, read by digest, or Held."""
    label = autorelease._week_label(monday)
    versions = cc_records.probe(cc, lambda n: cc_records.version_run_id(label, n), cc_records.VERSION,
                                autorelease.MAX_NUMBERED)
    if not versions:
        raise Held('mix_plan_not_reported' if versions == [] else 'mix_versions_unbounded', loud=True)
    parts = versions[-1].get('parts')
    if not isinstance(parts, list) or not parts:
        raise Held('mix_version_malformed', loud=True)
    read = []
    for part in parts:
        item, record = autorelease.read_part(cc, part.get('proposal_id'), part.get('payload_sha256'))
        if item is None or not isinstance(record, dict) or not isinstance(item.get('exact_payload'), str):
            raise Held('mix_part_missing', loud=True)
        read.append((item, record))
    return parts, read


def week_slots(cc, monday, parts, read, cfg, root):
    """The week's slots as the plan he approved lays them out, or Held (loud).

    The record is rebuilt into the plan file's own shape and put through the handoff's
    validate_mix_plan with the concepts each part carries, then part 1's plan lines must be
    the lines these slots make: the slots record never adds a slot the words he read do not."""
    label, key = autorelease._week_label(monday), cc_records.plan_key(parts)
    try:
        chunks = cc_records.read_chunked(cc, lambda n: cc_records.slots_run_id(label, key, n), cc_records.SLOTS)
    except ValueError:
        raise Held('slots_record_unreadable', loud=True) from None
    if chunks is None:
        raise Held('slots_record_missing', loud=True)
    first = chunks[0]
    terms = ('week_of', 'plan', 'weights', 'moved', 'shortfalls')
    if any(c.get(t) != first.get(t) for c in chunks for t in terms) or first.get('plan') != parts \
            or first.get('week_of') != monday or type(first.get('shortfalls')) is not int \
            or not all(isinstance(c.get('slots'), list) for c in chunks):
        raise Held('slots_record_unreadable', loud=True)
    filler = {'channel': 'none', 'day': 'none', 'lane': 'none', 'needs': 'none'}
    payload = {'week_of': monday, 'targets': read[0][1].get('targets'), 'weights': first['weights'],
               'moved': first['moved'], 'slots': [s for c in chunks for s in c['slots']],
               'concepts': [c for _, record in read for c in record.get('concepts') or []],
               'shortfalls': [dict(filler) for _ in range(first['shortfalls'])]}
    try:
        mix, _, _ = handoff.validate_mix_plan(payload, root)
    except handoff.PayloadRejected:
        raise Held('slots_differ_from_plan', loud=True) from None
    head, _, tail = mix_rules._sections(mix, cfg)
    words = read[0][0]['exact_payload']
    if not words.startswith('\n'.join(head) + '\n') or not words.endswith('\n' + '\n'.join(tail)):
        raise Held('slots_differ_from_plan', loud=True)
    return mix['slots']


class MockFiles(dict):
    """{sha256: Drive file id}, with .covers {video sha256: the frame, in ms, of its designed cover} and .captions
    {concept_id: {channel or "channel:format": {"words", "title"?}}}, content-engine's captions,
    and .choices {concept_id: why this version won} (handoff.check_choice)."""
    covers = None
    captions = None
    choices = None


def mock_manifest(cc, monday, parts):
    """{sha256: Drive file id} for the week, its highest version (a corrected map is the next version), or None
    when none is reported. Held (loud) when unreadable.

    A chunk may also carry `covers`, {video sha256: thumbnailOffset in ms}: the frame of the designed cover
    content-engine baked into that cut (engine/run/cover_gate.py; Ruling, Krish,
    2026-11-15). The video's bytes are pinned by its sha256, so its cover frame is too.

    A chunk may also carry `captions`, {concept_id: {channel or "channel:format": {"words", "title"?}}}: the
    caption and YouTube title content-engine wrote for each concept and channel (Ruling, Krish, 2026-11-26), read
    exactly as written.

    A chunk may also carry `choices`, {concept_id: why this version won}, which rides into each post's review record."""
    label, key = autorelease._week_label(monday), cc_records.plan_key(parts)
    try:
        found = cc_records.probe(cc, lambda n: cc_records.mocks_run_id(label, key, n), cc_records.MOCKS,
                                 cc_records.MAX_MOCK_RECORDS)
        if found is None:
            raise ValueError('record_unreadable')
        chunks = cc_records.latest_version(found)
    except ValueError:
        raise Held('mock_manifest_unreadable', loud=True) from None
    if chunks is None:
        return None
    files, covers, captions, choices = MockFiles(), {}, {}, {}
    for chunk in chunks:
        got, cov, cap = chunk.get('files'), chunk.get('covers', {}), chunk.get('captions', {})
        if chunk.get('plan') != parts or not isinstance(got, dict) or not all(
                isinstance(k, str) and release.HEX64.match(k) and isinstance(v, str) and handoff.DRIVE_ID.match(v)
                for k, v in got.items()) or not isinstance(cov, dict) or not all(
                isinstance(k, str) and release.HEX64.match(k) and cover_gate.offset_ok(v) for k, v in cov.items()):
            raise Held('mock_manifest_unreadable', loud=True)
        try:
            cap = handoff.check_captions(cap)
            choices.update(handoff.choices_of(chunk.get('choices'))[0])
        except handoff.PayloadRejected:
            raise Held('mock_manifest_unreadable', loud=True) from None
        files.update(got)
        covers.update(cov)
        for cid, by_channel in cap.items():
            captions.setdefault(cid, {}).update(by_channel)
    files.covers, files.captions, files.choices = covers, captions, choices
    return files


def caption_of(manifest, concept_id, channel, fmt):
    """(words, title) content-engine wrote for this concept on this channel: its "channel:format" caption first,
    then its plain channel caption. Held (caption_missing) when there is none: the maker never writes one."""
    by_channel = ((getattr(manifest, 'captions', None) or {}) if manifest is not None else {}).get(concept_id) or {}
    entry = by_channel.get(str(channel) + ':' + str(fmt)) or by_channel.get(channel)
    if not isinstance(entry, dict):
        raise Held('caption_missing')
    return entry['words'], entry.get('title') or ''


# One placement's files

def placement_files(mocks, fmt, channel):
    """The (sha256, extension) files a placement carries, from its concept's mocks in order, or Held.

    The format's shape decides (release.format_shape): its kinds and how many. YouTube takes video,
    never a still; elsewhere, when a concept has both, a post takes its pictures. Past the format's
    most, the first files are taken (the cover first): one image is the cover of the carousel."""
    shape = release.format_shape(fmt)
    if shape is None:
        raise Held('format_shape_unknown')
    if shape['max'] == 0:
        return []
    kinds = [(sha, ext, release.MEDIA.get('.' + ext)) for sha, ext in mocks]
    picked = [(sha, ext, kind) for sha, ext, kind in kinds if kind in shape['kinds']]
    if channel == 'youtube':
        picked = [p for p in picked if p[2] == 'video']
    elif {'image', 'video'} <= {p[2] for p in picked}:
        picked = [p for p in picked if p[2] == 'image']
    if shape['max'] is not None:
        picked = picked[:shape['max']]
    if not picked or len(picked) < (shape['min'] or 0):
        raise Held('mock_files_do_not_fit_format')
    return [(sha, ext) for sha, ext, _ in picked]


# The caption's checks and its review

def brief_of(slot, concept, voice, files, note=None):
    """What the share declaration is told about the post: its channel, account, format, idea and claim.
    note: his words on the option as offday.note_parts read them (Ruling, Krish, 2026-11-02): his direction is
    context and never printed; his quotes are on the media."""
    channel, fmt = slot['channel'], slot['format']
    media = ('text only, no picture' if not files else
             str(len(files)) + (' pictures' if len(files) > 1 else ' picture' if release.MEDIA.get(
                 '.' + files[0][1]) == 'image' else ' video'))
    return ('Channel: ' + NAMES[channel] + ', ' + VOICE[voice] + '\nFormat: ' + fmt + ', ' + media
            + '.\nIdea: ' + concept['idea'] + '\nClaim: ' + concept['claim'] + note_brief(note))


def note_brief(note):
    if not isinstance(note, dict):
        return ''
    out = ''
    if note.get('direction'):
        out += '\nEditor\'s direction (context only, never quote it): ' + note['direction']
    for text in note.get('on_media') or []:
        out += '\nAlready on the picture or video, exactly: ' + json.dumps(text, ensure_ascii=False)
    return out


def voice_reasons(cc, voice, channel, words):
    """The hard voice rules these words break, for every account, personal or the publication's (engine/voice.py;
    Ruling, Krish, 2026-11-09: absolutely everything passes the one voice check). voice is kept for its callers."""
    return voice_check.voice_reasons(cc, channel, words)


def word_checks(slot, concept, words, title, voice_found=None, claim=True):
    """[(code, reasons)] content-engine's caption and title fail, in order: the claim, the length, the copy lint, the
    share ask, the voice check and the YouTube title. Empty when they pass; a failing caption holds with the first
    code and goes back to content-engine, never rewritten here. claim=False is kept for callers."""
    channel, fmt = slot['channel'], slot['format']
    return [(name, found) for name, found in (
        ('words_missing_claim', [] if not claim or concept_rules.carries(concept['claim'], words)
         else ['the claim is not in the words exactly as given']),
        ('words_too_long', [] if len(without_route(words)) <= WORDS_MAX[channel]
         and post_length(channel, words) <= CHANNEL_LIMIT[channel]
         else ['the words are longer than ' + str(WORDS_MAX[channel]) + ' characters']),
        ('copy_lint_refused', release.copy_errors(words)),
        ('share_ask_refused', release.share_ask_errors({'format': fmt}, words)),
        ('voice_refused', voice_found or []),
        ('title_refused', ([] if channel != 'youtube' else
                           ['a YouTube post needs a plain title'] if not title.strip() or len(title) > TITLE_MAX
                           else release.copy_errors(title, 'titles')))) if found]


def share_block(share):
    return dict({k: share.get(k) for k in ('sender', 'receiver', 'job', 'dm_line', 'moment')}, standalone=True)


def post_length(channel, text):
    """The text's length as its channel counts it against CHANNEL_LIMIT: X weighs each link as 23."""
    return x_weight(text) if channel == 'x' else len(text)


def without_route(words):
    """The words without the route line with_route adds, so a saved draft's own words are measured as content-engine
    wrote them (Maker.adopt reads back words that already end with the route)."""
    head, sep, last = (words or '').rpartition('\n')
    if sep and (last == PROFILE_ROUTE or last in OLD_PROFILE_ROUTES or (last.startswith('Subscribe: ') and '/subscribe?' in last)):
        return head
    return words


def with_route(slot, words, root=ROOT):
    """The draft's final words: words with the channel's subscribe route as a last line when they carry none
    (Ruling, Krish, 2026-11-11: at U4 and U5 every post carries a subscribe route). Written here, deterministically,
    never by asking the model: "Subscribe: " and the tagged subscribe page (route.subscribe_url, utm_content the slot
    id) on a channel whose posts carry a link, PROFILE_ROUTE on Instagram and TikTok (intensity.json
    conversion profile_link_channels). Words the Buffer hook already passes are returned as they are, so a route is
    never added twice; LinkedIn, his own click, is never touched. Held (subscribe_route_too_long) when the route would
    take the post past its channel's limit (CHANNEL_LIMIT): the words are never cut."""
    channel = slot['channel']
    if channel in release.KRISH_CLICK_ONLY:
        return words
    call = {'channelId': BUFFER_CHANNEL_ID[channel], 'text': words}
    if not subscribe_gate.errors('create_post', call, 5, root):
        return words  # it carries a route already
    if channel in intensity.bounds(root)['conversion']['profile_link_channels']:
        line = PROFILE_ROUTE
    else:
        try:
            # A post that is a board item carries content_of(<item>-<channel>), so Control Center binds it to its item
            # (Maker.item_route); any other post its slot id.
            content = slot.get('route_content') or route.content_of(slot['slot_id'])
            line = 'Subscribe: ' + route.subscribe_url(channel, content, root=root)
        except ValueError:
            raise Held(subscribe_gate.HOLD) from None
    final = words + '\n' + line
    if post_length(channel, final) > CHANNEL_LIMIT[channel]:
        if not intensity.subscribe_required(intensity.state(root)['urgency'], root):
            return words  # below the conversion urgency the route is not required, so a long post keeps its words
        raise Held('subscribe_route_too_long')
    return final


def declare_share(anthropic, slot, concept, voice, files, words, note=None):
    """The share block of content-engine's fixed words, or Held. The words are never rewritten."""
    user = (brief_of(slot, concept, voice, files, note) + '\nThe words, exactly as written: '
            + json.dumps(words, ensure_ascii=False))
    got = anthropic.json_message(DECLARE_SYSTEM, user, SHARE_SCHEMA)
    share = got.get('share') if isinstance(got, dict) else None
    if not isinstance(share, dict):
        raise Held('share_block_refused')
    share = share_block(share)
    if share_errors(share, True):
        raise Held('share_block_refused')
    return share


def review_words(anthropic, slot, words, share, assets):
    """The blind reader's answer to the post's exact words, compared with its share block, or Held. It never reads
    his taste: judges never read taste (inspirationhouse docs/TWO_WAY.md; cc_loop.voice_rules)."""
    request = slot_send_test_request({'format': slot['format'], 'words': words, 'assets': assets})
    user = ('The post, as JSON. Its pictures or video are not shown; judge it from its format, its file names and'
            ' its words.\n' + json.dumps(request['post'], ensure_ascii=False, sort_keys=True))
    answer = anthropic.json_message(request['prompt'], user, REVIEW_SCHEMA)
    answer = {k: answer.get(k) for k in ('would_send', 'receiver', 'job', 'dm_line', 'why')}
    answer['request_sha256'] = request['request_sha256']  # the request this call was given, and no other
    try:
        result = compare_send_test(share, answer, request)
    except (StaleSendTest, ValueError, KeyError, TypeError):
        raise Held('review_unreadable') from None
    if result['verdict'] != 'pass':
        raise Held('review_not_passed')
    return answer


# Buffer

def draft_metadata(channel, files, title):
    video = any(release.MEDIA.get('.' + ext) == 'video' for _, ext in files)
    if channel == 'instagram':
        # The assets are drawn by content-engine's v5 Library from approved templates, not generated by AI.
        return {'instagram': {'type': 'reel' if video else 'post', 'shouldShareToFeed': True, 'isAiGenerated': False}}
    if channel == 'youtube':
        return {'youtube': {'title': title, 'categoryId': YOUTUBE_CATEGORY, 'privacy': 'public',
                            'madeForKids': False}}
    return None


# With no approved weekly mix: one ask a week (Ruling, Krish, 2026-11-12)

def declined_weeks(root, decisions):
    """The Mondays of the standing plan (specs/standing-plan.json) when his latest decision on it is a no: those weeks
    hold with no notice and no ask. Empty otherwise, so a week the plan never covered is told and asked like any other
    (F141: the plan's last week was 21 December 2026, and the weeks after it said nothing)."""
    try:
        plan = read_json(Path(root) / STANDING_PLAN)
    except (ValueError, OSError):
        return frozenset()
    if not isinstance(plan, dict) or not isinstance(plan.get('weeks'), list) \
            or not isinstance(plan.get('proposal_id'), str):
        return frozenset()
    on_it = sorted((d for d in decisions or [] if isinstance(d, dict) and d.get('proposal_id') == plan['proposal_id']),
                   key=lambda d: str(d.get('decided_at') or ''))
    declined = bool(on_it) and on_it[-1].get('decision') == 'declined'
    return frozenset(w for w in plan['weeks'] if isinstance(w, str)) if declined else frozenset()


def no_approved_mix(state):
    """The reason code when week_state says the week has no approved mix yet (NO_APPROVED_MIX), else None."""
    if not isinstance(state, dict) or state.get('stopped'):
        return None
    why = state.get('why') if state.get('hold') == 'concept_hold' else state.get('hold')
    return why if why in NO_APPROVED_MIX else None


def week_has_ended(days):
    """True when every one of a week's days in this run is a rest day: nothing of it can be made (the Sunday
    that ends a past week)."""
    return all(mix_rules.is_rest_day(ny_midnight(d) + dt.timedelta(hours=12)) for d in days)


def ask_run_id(week_label):
    return stale_asks.mixask_id(week_label)


MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December')


def _long_day(day):
    """'Tuesday 10 November 2026', whatever the runner's locale."""
    return mix_rules.DAYS[day.weekday()] + ' ' + str(day.day) + ' ' + MONTHS[day.month - 1] + ' ' + str(day.year)


def report_state(work):
    """The engine's 1.20.0 state (engine/engine_state.py) for a live report this run posts, or None. Control Center
    shows the newest live report's priorities, obsessions and next steps on every place, so a maker report without
    them would blank the engine's state there until the next runner or measure report. Read once a run, from the
    directive pulled now; nothing when it is not served or cannot be read (the report then goes as before)."""
    if not work.state_read:
        work.state_read = True
        directive = read_directive(work)
        if directive is None:
            return None
        work.state_fields = engine_state.fields(work.root, intensity.state(work.root, work.now, directive),
                                                directive) or None
    return work.state_fields


def read_directive(work):
    """Today's directive, read once a run (the engine's state and his taste both come from it), or None."""
    if not work.directive_read:
        work.directive_read = True
        try:
            work.directive = work.cc.directive()
        except ProtocolError:
            work.directive = None
    return work.directive


def ask_report(monday, why, now, root, state=None):
    """The week's one ask on his list: a strategy proposal saying the mix is not approved, so nothing of the week is
    made or posted. It expires when the week ends. state: report_state's fields, so the engine's state rides on it."""
    label = autorelease._week_label(monday)
    first = dt.date.fromisoformat(monday)
    ends = ny_midnight(first + dt.timedelta(days=7))
    words = '\n'.join([
        ASK_TITLE + ': the week of ' + _long_day(first) + ' (' + label + ') has no approved mix yet (' + why + ').',
        '',
        'Until it has, nothing from this week is put in Buffer, scheduled or posted. Content-engine makes every post'
        ' and its caption; the maker only turns the ones from your approved mix into drafts.',
        '',
        "To switch to your plan, approve this week's mix on the publish board. The next maker run makes your plan's"
        ' drafts.',
        '',
        'This ask comes once a week and expires when the week ends.'])
    item = proposal(ask_run_id(label), ASK_TITLE,
                    "Nothing from this week's mix can be drafted until you approve it, so nothing goes out this week"
                    ' until then.',
                    'advice', 'strategy', 'mix_approved', exact_payload=words,
                    evidence=[{'label': "This week's publish board", 'url': CONTENT_BOARD + monday}],
                    reference='docs/MAKER.md, With no approved mix', expires_at=ends)
    return build_report(ask_run_id(label), 'live', now, revision(root), now, 'held', cc_records.objectives(),
                        [{'line': 'Nothing drafted: no approved mix for ' + label + ' (' + why + ')'},
                         {'line': 'Posted, sent, published and spent nothing'}], [item], [],
                        [{'reason': 'week_mix_not_approved', 'detail': label + ': ' + why}], state=state)


def no_plan_run_id(week_label):
    return SLUG + ':mixplan-missing:' + week_label


def no_plan_report(monday, now, root, state=None):
    """The week's one notice that no mix plan was built: a hold for the session that builds it, never an ask of his."""
    label = autorelease._week_label(monday)
    return build_report(no_plan_run_id(label), 'live', now, revision(root), now, 'held', cc_records.objectives(),
                        [{'line': 'Nothing drafted: no mix plan was built or sent for ' + label},
                         {'line': 'Posted, sent, published and spent nothing'}], [], [],
                        [{'reason': 'No mix plan was built for this week',
                          'detail': label + ' (from ' + monday + '): a publication session builds it with growth.py mix plan'
                          ' --week-of ' + monday + ' and sends it through the handoff (jobs/mix.md). It is built from the'
                          ' ideas Krish has approved for that week on the content board: if he has approved none, that is the'
                          ' step that is missing.'}], state=state)


class Maker:
    def __init__(self, cc, buffer, anthropic, now, deliver, fetch, root, out_path=None, deadline=None,
                 clock=time.monotonic):
        self.cc, self.buffer, self.anthropic = cc, buffer, anthropic
        self.now, self.deliver, self.fetch, self.root, self.out_path = now, deliver, fetch, root, out_path
        self.deadline, self.clock = deadline, clock
        self.tally = Tally()
        self.organizations, self.listed, self.downloads = [], {}, {}
        self.since = self.created_since = None
        self.handed = {'recorded': 0, 'holds': {}, 'error': None}
        # content-engine's judges passed each carousel and Short when it made them (Ruling, Krish, 2026-11-12 and
        # 2026-11-26): the maker binds each pass to its saved post so it counts once live.
        self.choices = {}  # why each concept's version won, from the week's manifest
        self.judges = {}
        self.board = None  # the board client whose mix press approves the week (autorelease.mix_binding)
        # With no approved weekly mix (Ruling, Krish, 2026-11-12): the weeks he declined, what each week was drafted from,
        # each such week's reason and ask, and the weeks skipped because nothing of them can be made in this run.
        self.declined = frozenset()
        self.drafted_from, self.standing, self.skipped = {}, {}, {}
        # The engine's 1.20.0 state for the live reports this run posts (report_state): read once, on first need.
        self.state_read, self.state_fields = False, None
        # Today's directive, read once a run (read_directive): the engine's state comes from it.
        self.directive_read, self.directive = False, None
        self.board_items = {}  # {board week: {option id: board item id}} for item_route, read once a week a run

    def item_route(self, slot, concept, monday):
        """utm_content for a slot whose concept is an off-day option he approved on the board: content_of(<the board's
        item id>-<channel>) (route.item_content; audit 2026-11-14, I-09), so Control Center's sweep binds the sent post
        to its item by id. None (the slot id is used) with no board key, a board that cannot be read, or no item."""
        if self.board is None or not isinstance(concept, dict):
            return None
        week = monday.isoformat() if hasattr(monday, 'isoformat') else str(monday)
        if week not in self.board_items:
            from engine.run.board_tick import BoardError  # noqa: PLC0415
            try:
                offdays = self.board.approvals(week)[1]
                self.board_items[week] = {name: row['item'] for row in offdays
                                          if isinstance(row, dict) and isinstance(row.get('item'), str) and row['item']
                                          for name in (row['option_id'], row.get('concept_id')) if name}
            except (BoardError, AttributeError, KeyError, TypeError, IndexError):
                self.board_items[week] = {}  # no item is ever guessed: the slot id stands
        item = self.board_items[week].get(concept.get('concept_id'))
        try:
            return route.item_content(item, slot['channel']) if item else None
        except ValueError:
            return None

    def out_of_time(self):
        return self.deadline is not None and self.clock() >= self.deadline

    def carrying(self, channel, claim):
        """The posts on this engine's channel that carry the claim: drafts created since created_since (the
        week's Monday less DRAFT_LOOKBACK) and posts scheduled or gone out since the week began (since), so the
        read never grows with the channel's history."""
        if channel not in self.listed:
            pinned, posts = BUFFER_CHANNEL_ID[channel], []
            for organization in self.organizations:
                posts += self.buffer.list_drafts(organization, [pinned], self.created_since)
                posts += self.buffer.list_posts(organization, LIVE, [pinned], self.since)
            self.listed[channel] = [p for p in posts if isinstance(p, dict) and p.get('channelId') == pinned]
        return [p for p in self.listed[channel] if concept_rules.carries(claim, p.get('text') or '')]

    def mocks_of(self, concept, manifest):
        """[(sha256, extension)] of every mock file of the concept, downloaded and hashed now, or Held."""
        if concept['mock_sha256'] and manifest is None:
            raise Held('mock_manifest_missing', loud=True)
        out = []
        for sha in concept['mock_sha256']:
            if sha not in manifest:
                raise Held('mock_file_missing')
            if sha not in self.downloads:
                try:
                    self.downloads[sha] = self.fetch(drive_url(manifest[sha]))
                except BufferError:
                    raise Held('mock_download_failed') from None
            digest, _, ext = self.downloads[sha]
            if digest != sha:
                raise Held('mock_hash_mismatch')
            if release.MEDIA.get('.' + str(ext)) not in ('image', 'video'):
                raise Held('mock_kind_unknown')
            out.append((sha, ext))
        return out

    def voice_found(self, voice, channel, words):
        """voice_reasons for this run's client, with an unread verdict counted (voice_check_unread), never a hold."""
        found = voice_reasons(self.cc, voice, channel, words)
        if found is None:
            self.tally.count('voice_check_unread')
            return []
        return found

    def prepare(self, slot, concept, manifest):
        """(files, blind asset names) of one placement, or Held."""
        due = autorelease.due_instant(slot['due_at'])
        if due is None or due - self.now < MIN_LEAD:
            raise Held('due_too_soon')
        files = placement_files(self.mocks_of(concept, manifest), slot['format'], slot['channel'])
        covers = getattr(manifest, 'covers', None) or {}
        if any(release.MEDIA.get('.' + str(ext)) == 'video' and sha not in covers for sha, ext in files):
            # F133 (Ruling, Krish, 2026-11-15): a video goes out only pointing at its designed cover. Buffer takes no
            # cover image and a draft with a null offset shows frame 0, so a cut whose mock record names no cover
            # frame is held, never made. Content-engine has no cover-in-cut route yet (cover_gate.CUT_ROUTE_GAP), so
            # the hold names that gap.
            raise Held(cover_gate.GAP_HOLD, loud=True)
        assets = [{'name': 'mock-' + str(n) + '.' + ext, 'sha256': sha} for n, (sha, ext) in enumerate(files, 1)]
        return files, assets

    def caption(self, slot, concept, voice, manifest, monday):
        """(words, title): content-engine's caption and YouTube title for this slot, checked, with the subscribe route
        added only when the caption carries none (with_route), or Held. Never written or rewritten here."""
        words, title = caption_of(manifest, concept['concept_id'], slot['channel'], slot['format'])
        words, title = words.strip(), title.strip()
        failed = word_checks(slot, concept, words, title, self.voice_found(voice, slot['channel'], words))
        if failed:
            raise Held(failed[0][0])
        routed = self.item_route(slot, concept, monday)
        return with_route(dict(slot, route_content=routed) if routed else slot, words, self.root), title

    def make(self, slot, concept, voice, manifest, monday, note=None):
        """The handoff slot for one draft of content-engine's asset and caption, saved and handed off (or None in a
        dry run), Held, or Stop."""
        files, assets = self.prepare(slot, concept, manifest)
        words, title = self.caption(slot, concept, voice, manifest, monday)
        share = declare_share(self.anthropic, slot, concept, voice, files, words, note)
        answer = review_words(self.anthropic, slot, words, share, assets)
        if not self.deliver:
            return None
        verdict = self.verdict_of(slot, words, assets)
        channel = slot['channel']
        pinned = BUFFER_CHANNEL_ID[channel]
        covers = getattr(manifest, 'covers', None) or {}
        body = [{'video': {'url': drive_url(manifest[sha]), 'metadata': {'thumbnailOffset': covers[sha]}}}
                if release.MEDIA['.' + ext] == 'video' else {release.MEDIA['.' + ext]: {'url': drive_url(manifest[sha])}}
                for sha, ext in files]
        try:
            created = self.buffer.create_draft(channel, pinned, words, body, draft_metadata(channel, files, title),
                                               root=self.root)
        except BufferAuthError:
            raise
        except BufferError as error:
            if error.code == subscribe_gate.HOLD:
                # The gate refused the exact call before any request: say so, never 'not saved'.
                raise Held(subscribe_gate.HOLD, loud=True) from None
            raise Held('draft_not_saved', loud=True) from None
        self.tally.count('drafts_saved')
        if not is_draft(created):
            raise Stop('draft_not_a_draft')  # Buffer queued it: no further draft is made this run
        try:
            post = self.buffer.get_post(created.get('id'))
        except BufferAuthError:
            raise
        except BufferError:
            raise Held('draft_not_read_back', loud=True) from None
        if not is_draft(post):
            raise Stop('draft_not_a_draft')
        if post.get('channelId') != pinned or post.get('text') != words or len(post.get('assets') or []) != len(files):
            raise Held('draft_readback_differs', loud=True)
        return self.hand(slot, concept, post, files, assets, share, answer, monday, verdict)

    def verdict_of(self, slot, words, assets):
        """For a carousel or a Short, what content-engine's 10/10 judges passed when it made the asset (Ruling, Krish,
        2026-11-12 and 2026-11-26: the make flow asks the judges itself), as the artifact the pass binds
        (judges.artifact_sha256); None for any other format. The maker asks no judge."""
        if not judges.judged(slot):
            return None
        return {'artifact_sha256': judges.artifact_sha256(slot, words, assets)}

    def adopt(self, slot, concept, voice, manifest, monday, found, note=None):
        """A draft saved by an earlier run but never handed off, made good: read back, its words checked against
        content-engine's caption, its share declared and reviewed blind, and handed off. Its words are never changed.
        Every hold is loud: a draft exists that release cannot read."""
        try:
            files, assets = self.prepare(slot, concept, manifest)
            try:
                post = self.buffer.get_post(found.get('id'))
            except BufferAuthError:
                raise
            except BufferError:
                raise Held('draft_not_read_back') from None
            words = post.get('text')
            if not is_draft(post) or post.get('channelId') != BUFFER_CHANNEL_ID[slot['channel']] \
                    or not isinstance(words, str) or len(post.get('assets') or []) != len(files):
                raise Held('made_not_handed_off')
            want, _ = self.caption(slot, concept, voice, manifest, monday)
            if without_route(words) != without_route(want):
                raise Held('draft_differs_from_caption')
            share = declare_share(self.anthropic, slot, concept, voice, files, words, note)
            answer = review_words(self.anthropic, slot, words, share, assets)
            if not self.deliver:
                return None
            verdict = self.verdict_of(slot, words, assets)
            return self.hand(slot, concept, post, files, assets, share, answer, monday, verdict)
        except Held as hold:
            raise Held(hold.code, loud=True) from None

    def hand(self, slot, concept, post, files, assets, share, answer, monday, verdict=None):
        """Rebuild one saved draft as release will, judge its review at its own digest, and hand it off now."""
        channel = slot['channel']
        fields = {'slot_id': slot['slot_id'], 'format': slot['format'], 'due_at': slot['due_at'],
                  'link_placement': None, 'publish_mode': 'engine', 'buffer_draft_id': post['id']}
        try:
            line = autorelease.draft_line(post, fields, lambda url: self.fetch(url)[:2])
        except CarryHold as hold:
            raise Held(hold.code, loud=True) from None
        except BufferError:
            raise Held('draft_asset_unreadable', loud=True) from None
        if line['assets'] != [sha for sha, _ in files]:
            raise Held('draft_assets_differ_from_mock', loud=True)
        payload = autorelease.spec_digest(line)
        review = {'slot_id': slot['slot_id'], 'verdict': 'pass', 'lens': 'send-test', 'payload_sha256': payload,
                  'send_test': {'reader_answer': answer}}
        judged = {'slot_id': slot['slot_id'], 'format': slot['format'], 'words': line['words'], 'assets': assets,
                  'payload_sha256': payload, 'share': share}
        if review_reason(judged, review, snack=True):
            raise Held('review_failed_after_draft', loud=True)
        one = {'slot': slot['slot_id'], 'channel': channel, 'buffer_draft_id': post['id'], 'payload_sha256': payload,
               'per_item_review': False, 'format': slot['format'], 'due_at': slot['due_at'], 'link_placement': None,
               'publish_mode': 'engine', 'concept_id': concept['concept_id'],
               'review': {'slot_id': slot['slot_id'], 'verdict': 'pass', 'lens': 'send-test',
                          'payload_sha256': payload, 'reader_answer': answer, 'share': share,
                          'asset_names': [a['name'] for a in assets]}}
        if concept['concept_id'] in self.choices:
            one['review']['choice'] = self.choices[concept['concept_id']]  # its maker's reason, carried and never judged
        self.hand_off(one, monday)
        if verdict is not None:
            # The judges' pass, tied to the saved post, so it counts on the North Star once it goes live.
            day = monday.isoformat() if hasattr(monday, 'isoformat') else str(monday)
            key = 'bound' if judges.bind(self.board, day, verdict, post['id'], payload, slot['slot_id']) else 'bind_failed'
            self.judges[key] = self.judges.get(key, 0) + 1
        return one

    def hand_off(self, one, monday):
        """Record this one draft's review and index entry now, so nothing later in the run can strand it."""
        run_id = SLUG + ':' + autorelease._week_label(monday) + ':week'
        result, code = handoff.handoff(handoff.GO_LIVE, {'run_id': run_id, 'slots': [one]}, self.cc, self.buffer,
                                       self.now, True, lambda url: self.fetch(url)[:2], self.root, self.out_path)
        recorded = result['slots'].get('derived_recorded', 0)
        self.handed['recorded'] += recorded
        for hold, n in (result.get('holds') or {}).items():
            self.handed['holds'][hold] = self.handed['holds'].get(hold, 0) + n
        self.handed['error'] = self.handed['error'] or result.get('error')
        if code or recorded != 1:
            raise Stop('handoff_incomplete')  # a draft exists that release cannot read yet: the next run adopts it


def raise_ask(work, monday, why):
    """The week's one ask, "This week's mix isn't approved", on his list once per ISO week: raised only when its
    address is still empty, so every other run that week says nothing, and never once the week is over (the
    runner takes back one still waiting then: engine/stale_asks.py). Returns what happened, as a code."""
    label = autorelease._week_label(monday)
    if stale_asks.week_over(monday, work.now):
        return 'week_over'  # Nothing is asked about a week that is over (Ruling, Krish, 2026-11-12).
    try:
        if cc_records.read_report(work.cc, ask_run_id(label)) is not None:
            return 'already_raised'
    except ValueError:
        return 'ask_unreadable'  # never raised twice: a record that cannot be read counts as raised
    if not work.deliver:
        return 'would_raise'
    posted = work.cc.post_report(ask_report(monday, why, work.now, work.root, report_state(work)))
    return 'raised' if posted['accepted'] else 'already_raised'


def tell_no_plan(work, monday):
    """The week's one notice that no plan was built (no_plan_report), told once like raise_ask. Told for the second
    week running it also fails that run, so GitHub emails Krish once a week instead of the engine going quiet."""
    label = autorelease._week_label(monday)
    try:
        if cc_records.read_report(work.cc, no_plan_run_id(label)) is not None:
            return 'already_told'
        before = autorelease._week_label((dt.date.fromisoformat(monday) - dt.timedelta(days=7)).isoformat())
        twice = cc_records.read_report(work.cc, cc_records.version_run_id(before, 1)) is None
    except ValueError:
        return 'notice_unreadable'
    if not work.deliver:
        return 'would_tell'
    posted = work.cc.post_report(no_plan_report(monday, work.now, work.root, report_state(work)))
    if posted['accepted'] and twice:
        work.tally.hold(NO_PLAN_TWICE, loud=True)
    return 'told' if posted['accepted'] else 'already_told'


def make_week(work, monday, days, decisions, proposals, folder, cfg, voices):
    """Make the slots of days (all in the week starting monday) under that week's plan, or, with no approved mix
    for the week, make nothing and raise the week's one ask (raise_ask), or the one notice that no plan was
    built (tell_no_plan)."""
    tally = work.tally
    label = autorelease._week_label(monday)
    state = autorelease.week_state(work.cc, monday, decisions, folder, work.now, work.root, proposals, work.board)
    if week_has_ended(days):
        # Nothing of this week can be made in this run: its hold, if any, is noted and never fails the run.
        work.skipped[label] = ('week_stopped' if state.get('stopped') else
                               (state.get('why') if state.get('hold') == 'concept_hold' else state.get('hold'))
                               or 'rest_days_only')
        return
    if state.get('stopped'):
        tally.count('week_stopped')
        return
    why = no_approved_mix(state)
    if why and monday not in work.declined:
        work.drafted_from[label] = 'no_approved_mix'
        if why == NO_PLAN:
            work.standing[label] = {'why': why, 'notice': 'week_over' if stale_asks.week_over(monday, work.now)
                                    else tell_no_plan(work, monday)}
        else:
            work.standing[label] = {'why': why, 'ask': raise_ask(work, monday, why)}
        return
    if state.get('hold'):
        tally.hold(state['why'] if state['hold'] == 'concept_hold' and state.get('why') else state['hold'],
                   loud=state.get('loud', False))
        return
    work.drafted_from[label] = 'his_mix'
    approved, stops = state['decision']['concepts'], set(state['decision']['stopped_concepts'] or [])
    known = {c['concept_id']: c for c in state['spec']['concepts']}
    parts, read = read_plan(work.cc, monday)
    slots = [s for s in week_slots(work.cc, monday, parts, read, cfg, work.root)
             if ny_time(s['due_at']).date() in days]
    manifest = mock_manifest(work.cc, monday, parts)
    work.choices = getattr(manifest, 'choices', None) or {}
    week = autorelease.week_entries(work.cc, monday, tally.holds)
    if week is None:
        raise Held('derived_index_unreadable', loud=True)
    done = {(e['concept_id'], e['channel']) for e in week}
    for slot in sorted(slots, key=lambda s: (instant(s['due_at']), s['slot_id'])):
        channel, cid = slot['channel'], slot['concept_id']
        if channel not in concept_rules.CONCEPT_CHANNELS or channel in release.KRISH_CLICK_ONLY:
            tally.count('not_a_concept_channel')
            continue
        if cid is None:
            tally.count('empty_slot')
            continue
        try:
            if cid in stops:
                raise Held(concept_rules.STOPPED)
            concept = known.get(cid)
            if concept is None or approved.get(cid) != concept.get('concept_sha256'):
                raise Held('concept_not_approved')
            if {'channel': channel, 'format': slot['format']} not in concept['placements']:
                raise Held(concept_rules.DEPARTS)
            if mix_rules.is_rest_day(slot['due_at']):
                raise Held('rest_day')  # Ruling (Krish, 2026-11-02): no publishing on Sunday, permanently
            if autorelease.outside_mix(state, cid, channel, slot['format'], slot['due_at']):
                raise Held('outside_approved_mix')
            if voices.get(channel) not in VOICE:
                raise Held('account_voice_unknown')
            # His words on the approved option (Ruling, Krish, 2026-11-02): a quote that reads as what not to say
            # holds for him to answer; his direction and his on-media quotes reach the brief.
            note = autorelease.note_for(state, cid, slot['due_at'])
            if note.get('hold'):
                raise Held('note_needs_krish', loud=True)
            if (cid, channel) in done:
                tally.count('already_made')
                continue
            if work.out_of_time():
                raise Stop('maker_out_of_time')
            if manifest is not None and cid in (state['mix'].get('words') or {}) and not autorelease.words_approved(
                    state, cid, channel, slot['format'], *caption_of(manifest, cid, channel, slot['format'])):
                raise Held('words_not_approved')  # the board has other words approved since this plan was read
            found = work.carrying(channel, concept['claim'])
            done.add((cid, channel))  # taken before any draft is saved: one run never makes two
            if found:
                if len(found) != 1 or not is_draft(found[0]):
                    tally.count('already_made')
                    tally.loud.append('made_not_handed_off')
                    continue
                one = work.adopt(slot, concept, voices[channel], manifest, monday, found[0], note)
                tally.count('would_adopt' if one is None else 'adopted')
                continue
            one = work.make(slot, concept, voices[channel], manifest, monday, note)
            tally.count('would_make' if one is None else 'made')
        except Held as hold:
            tally.hold(hold.code, hold.loud)
        except AnthropicAuthError:
            raise
        except AnthropicError as error:
            if error.code in GAVE_UP:
                raise Stop(error.code) from None  # the API is busy or down: loud, and the rest waits
            tally.hold(error.code)


def maker(cc, buffer, anthropic, now=None, deliver=False, fetch=None, root=None, out_path=None, day=None,
          clock=time.monotonic, board=None):
    """Returns (summary, exit_code). summary holds counts and codes only.

    day (YYYY-MM-DD) names the New York day to make by hand; only today or tomorrow there is accepted,
    so a yes given after the night's run can still be made that morning (day_out_of_range otherwise).
    Without it, the days are make_days(now).
    summary says, per week, what it was drafted from (drafted_from: his_mix, or no_approved_mix when nothing was),
    each week with no approved mix and its ask (standing), and the weeks skipped with their hold (skipped_weeks)."""
    started = clock()
    now = instant(now)
    root = Path(root or ROOT)
    if day is None:
        days = make_days(now)
    else:
        try:
            day = dt.date.fromisoformat(day)
        except (TypeError, ValueError):
            day = None
        local = ny_time(now).date()
        if day not in (local, local + dt.timedelta(days=1)):
            summary = {'lane': 'L0', 'command': 'maker', 'deliver': bool(deliver), 'error': 'day_out_of_range',
                       'exit': 1}
            return summary, 1
        days = [day]
    mondays = sorted({(d - dt.timedelta(days=d.weekday())).isoformat() for d in days})
    summary = {'lane': 'L0', 'command': 'maker', 'deliver': bool(deliver), 'days': [d.isoformat() for d in days],
               'weeks': [autorelease._week_label(m) for m in mondays], 'slots': {}, 'holds': {}, 'mutations': 0,
               'handoff': None, 'loud': [], 'error': None, 'drafted_from': {}, 'standing': {},
               'skipped_weeks': {}}
    work = Maker(cc, buffer, anthropic, now, deliver, fetch or buffer_api.download_facts, root, out_path,
                 started + RUN_BUDGET, clock)
    work.board = board
    tally = work.tally
    if anthropic is None:
        # No share declaration or blind review without the key: nothing is read, nothing is made, and the run fails
        # so GitHub emails him.
        tally.hold('anthropic_key_missing', loud=True)
        return _finish(summary, tally, buffer)
    if callable(getattr(anthropic, 'set_deadline', None)):
        anthropic.set_deadline(started + RUN_BUDGET)
    first = ny_midnight(dt.date.fromisoformat(mondays[0]))
    work.since, work.created_since = first.isoformat(), (first - DRAFT_LOOKBACK).isoformat()
    folder = tempfile.TemporaryDirectory()
    try:
        work.organizations = buffer.account_check().get('organization_ids') or []
        decisions = decisions_paged(cc, now - autorelease.LOOKBACK)
        if decisions is None:
            raise autorelease.Unpaged()
        proposals = autorelease.signed_golives(cc, decisions, {}, now)
        work.declined = declined_weeks(root, decisions)
        cfg = mix_rules.load(root)
        voices = {c: (inventory(root)['channel'].get(c) or {}).get('account_context')
                  for c in concept_rules.CONCEPT_CHANNELS}
        for monday in mondays:
            in_week = [d for d in days if (d - dt.timedelta(days=d.weekday())).isoformat() == monday]
            try:
                make_week(work, monday, in_week, decisions, proposals, folder.name, cfg, voices)
            except Held as hold:
                tally.hold(hold.code, hold.loud)
    except Stop as stop:
        tally.hold(stop.code, loud=True)
    except AnthropicAuthError as error:
        summary['error'] = error.code
    except BufferAuthError as error:
        summary['error'] = error.code
    except BufferError as error:
        summary['error'] = error.code
    except ProtocolError as error:
        summary['error'] = 'control_center_' + error.code
    except autorelease.Unpaged:
        summary['error'] = 'decisions_unpaged'
    except ValueError as error:
        summary['error'] = str(error) if re.match(r'^[a-z_]{1,40}$', str(error)) else 'record_unreadable'
    finally:
        folder.cleanup()
    if work.handed['recorded'] or work.handed['error'] or work.handed['holds']:
        summary['handoff'] = work.handed
        summary['judges'] = work.judges
    summary.update(drafted_from=dict(sorted(work.drafted_from.items())), skipped_weeks=dict(sorted(work.skipped.items())),
                   standing={label: dict(sorted(c.items())) for label, c in sorted(work.standing.items())})
    body = anthropic_meter_body(anthropic, 'meter', 'maker')
    if body:
        summary['model_usage'] = {k: v for k, v in body['calls'][0].items()}
    return _finish(summary, tally, buffer)


def step_summary(summary):
    """The run's lines for the GitHub job summary: what each week was drafted from, in counts and codes only."""
    lines = []
    usage = summary.get('model_usage')
    if usage:
        lines.append('- Model calls: ' + str(usage['calls']) + ' on ' + usage['model'] + ', ' + str(usage['input_tokens'])
                     + ' tokens in and ' + str(usage['output_tokens']) + ' out; meter ' + str(summary.get('meter')) + '.')
    for label, source in sorted((summary.get('drafted_from') or {}).items()):
        if source != 'no_approved_mix':
            lines.append('- ' + label + ": drafted from Krish's approved mix, with content-engine's captions.")
            continue
        counts = (summary.get('standing') or {}).get(label) or {}
        if counts.get('why') == NO_PLAN:
            lines.append('- ' + label + ': nothing drafted, no mix plan was built or sent (' + NO_PLAN
                         + '). The notice: ' + str(counts.get('notice')) + '.')
            continue
        lines.append('- ' + label + ': nothing drafted, no approved weekly mix (' + str(counts.get('why'))
                     + '). The ask: ' + str(counts.get('ask')) + '.')
    for label, code in sorted((summary.get('skipped_weeks') or {}).items()):
        lines.append('- ' + label + ': skipped, nothing of it can be made in this run (' + str(code) + ').')
    return ['### Maker', ''] + (lines or ['- Nothing drafted.']) + ['']


def _finish(summary, tally, buffer):
    summary['slots'] = dict(sorted(tally.counts.items()))
    summary['holds'] = dict(sorted(tally.holds.items()))
    summary['mutations'] = getattr(buffer, 'mutations', 0)
    summary['loud'] = sorted(set(tally.loud))
    code = 1 if summary['error'] or summary['loud'] else 0
    summary['exit'] = code
    return summary, code


def meter_run_id(environ):
    """This run's meter id: the GitHub run and attempt, or the clock by hand. Never a secret."""
    run, attempt = (environ.get('GITHUB_RUN_ID') or '').strip(), (environ.get('GITHUB_RUN_ATTEMPT') or '1').strip()
    if run.isdigit() and attempt.isdigit():
        return 'makeyourmindup-maker-gh' + run + '.' + attempt
    return 'makeyourmindup-maker-' + instant().strftime('%Y%m%dT%H%M%SZ')


def post_meter(cc, anthropic, environ):
    """Post the run's model usage to Control Center's meter, once, after the run (ai-cost-4). Returns a code for the
    summary: no_calls, recorded or meter_<reason>. Never fails the run and never retries: the usage stays in the
    summary line either way."""
    body = anthropic_meter_body(anthropic, meter_run_id(environ), 'maker')
    if body is None:
        return 'no_calls'
    post = getattr(cc, 'post_meter_usage', None)
    if not callable(post):
        return 'meter_unsupported'
    try:
        post(body)
    except ProtocolError as error:
        return 'meter_' + (error.code if re.match(r'^[a-z_]{1,40}$', str(error.code or '')) else 'refused')
    except Exception as error:  # an outside call: keep only its name
        return 'meter_' + type(error).__name__
    return 'recorded'


def _buffer_client():
    return DraftBuffer(os.environ.get(autorelease.BUFFER_KEY_ENV, '').strip())


def _anthropic_client():
    key = os.environ.get(KEY_ENV, '').strip()
    return Anthropic(key) if key else None


def main(argv=None, make_cc=None, make_buffer=None, make_anthropic=None, fetch=None, out=print, make_board=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ['maker']:
        argv = argv[1:]
    parser = argparse.ArgumentParser(prog='growth.py run maker', description=__doc__.split('\n')[0])
    parser.add_argument('--deliver', action='store_true',
                        help='save the drafts in Buffer and hand them off; without it, a dry run')
    parser.add_argument('--now', help='a fixed clock, for tests')
    parser.add_argument('--day', help='by hand: the New York day to make, today or tomorrow only (default: the next'
                        ' New York day)')
    args = parser.parse_args(argv)
    summary = {'lane': 'L0', 'command': 'maker', 'deliver': args.deliver}
    try:
        anthropic = (make_anthropic or _anthropic_client)()
    except AnthropicError as error:
        summary.update(error=error.code, exit=1)
        out(json.dumps(summary, sort_keys=True))
        return 1
    if anthropic is None:
        # anthropic_key_missing: held loudly before any client is built or anything is read.
        result, code = maker(None, None, None, args.now, args.deliver, fetch, day=args.day)
        out(json.dumps(result, sort_keys=True))
        return code
    try:
        buffer = (make_buffer or _buffer_client)()
        cc = (make_cc or autorelease._cc_client)()
    except BufferError as error:
        summary.update(error=error.code, exit=1)
        out(json.dumps(summary, sort_keys=True))
        return 1
    except ProtocolError as error:
        summary.update(error='control_center_' + error.code, exit=1)
        out(json.dumps(summary, sort_keys=True))
        return 1
    from engine.run.board_tick import board_from_env
    result, code = maker(cc, buffer, anthropic, args.now, args.deliver, fetch, day=args.day,
                         board=(make_board or board_from_env)())
    result['meter'] = post_meter(cc, anthropic, os.environ)
    out(json.dumps(result, sort_keys=True))
    where = os.environ.get('GITHUB_STEP_SUMMARY', '').strip()
    if where:
        try:
            with open(where, 'a', encoding='utf-8') as handle:
                handle.write('\n'.join(step_summary(result)) + '\n')
        except OSError:
            pass  # the job summary is a courtesy: the JSON line above is the record
    return code


if __name__ == '__main__':
    sys.exit(main())
