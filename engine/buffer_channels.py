"""This engine's pinned Buffer channels, and the other ventures' and engines' channels it never touches.

The Buffer organisation is shared with other ventures, so a service or a name
alone never identifies this engine's account. Release (engine/run/release.py)
and social preflight (engine/social.py) both read this one table, so a draft
prepared by the daily job and a post scheduled by release are held to the same
ids. The read-only readers (the measure job, the learn job, the ledger) read
through read_channel instead, which also knows each handed-off channel for its
history before the handover. Offline only: no network, no credentials.

Two checks, one for reading and one for writing. channel_id_errors pins an id to its channel (handed-off and
other ventures' ids refused) and is what a read path checks: the measure job, the learn job, the ledger and the
pre-send check still read and judge a frozen channel's history. write_errors adds decision 20 and is what every
write path checks (release's scheduling, social preflight, the Buffer drafts and autorelease).

Decision 20 (the ManyChat and Buffer plan Krish approved on 8 Dec 2026, B1 and B5, as changed by the personal
social media plan he locked on 10 Dec 2026) keeps four channels (KEPT_CHANNELS: Threads stays open and fed by
Buffer), trials Facebook to a last day (TRIAL_CHANNELS), lets Krish's X take only drafts that wait for his approval
in seven weekly slots (APPROVAL_ONLY_CHANNELS) and freezes TikTok in Buffer, because he uploads it natively
(PROPOSED_FROZEN). Krish signed on 10 December 2026. A frozen channel's history remains readable.
The Control Center report includes draft-only channels. Check write_errors for the actual operation.
"""
from . import owners
from .core import today as ny_today

# Channel id -> the one Buffer channelId this engine may act on, read with a
# read-only list_channels of "My organization" on 2026-10-28. A channel is
# pinned by service, name and this id together; a new id under the same name
# holds until a reviewed change updates this table. The Substack entry is
# Krish's profile, which carries Notes (R81).
# Threads branded pin verified with list_channels and get_channel on 13 Nov 2026:
# makeyourmind.up, https://www.threads.net/@makeyourmind.up, connected and unlocked.
# The old personal channel ID cannot pass this pin or the release name check.
# Krish's LinkedIn is no longer pinned here: it is growth-mindmake's (HANDED_OFF_CHANNELS below).
BUFFER_CHANNEL_ID = {'substack-notes': '6ae09edc2f1f5ed648e9e48c', 'threads': '6af6cf0f62b70b94b017c3b0',
                     'x': '6adccbf5778b240e2fafc457', 'instagram': '6adccb3a778b240e2fafbb63',
                     'facebook': '6adccc1e778b240e2fafc615', 'tiktok': '6adccbdd778b240e2fafc32e',
                     'youtube': '6adccf83778b240e2fafe7af'}
# The Buffer channels this engine pinned once and handed to another engine (engine/owners.py), by
# channelId. Never this engine's again: Ruling (Krish, 2026-11-13), growth-mindmake owns Krish's
# personal LinkedIn, so its Buffer channel (read with list_channels on 2026-10-28) is refused here.
HANDED_OFF_CHANNELS = {'6adccba0778b240e2fafc06d': 'linkedin'}
# The read map: every Buffer channel this engine reads, by channelId. Its seven pinned channels, and each
# channel it handed to another engine, for history only: a post there made before the handover was this
# engine's, so the read-only readers (the measure job, the learn job and the ledger) still read and judge it;
# one made from the day of the handover on is the new owner's and is left out, with no hold
# (read_channel). Reading stays and writing goes: no write route reads this map, and write_errors, which every
# write route checks (through channel_id_errors), refuses a handed-off id.
READ_CHANNEL_ID = dict(BUFFER_CHANNEL_ID, **{channel: cid for cid, channel in HANDED_OFF_CHANNELS.items()})
# The other ventures' channels in the same Buffer organisation. Never this
# engine's, whatever a readback, a slot, a package or a hand-built call says
# (plan of 28 Oct 2026, W5: never the Full Time or Heartside channels).
DENIED_CHANNELS = {'6ae09bba2f1f5ed648e9cbfc': 'fulltime.fm TikTok',
                   '6ae096d32f1f5ed648e99e98': 'Heartside Facebook',
                   '6ae0973f2f1f5ed648e9a327': 'yourdoghasnotes TikTok',
                   '6ae096872f1f5ed648e99b6d': 'yourdoghasnotes Instagram'}

# Decision 20, signed 10 December 2026. The channel keys are this table's: Substack is 'substack-notes', Krish's
# profile that carries Notes. Kept channels post; a trial channel posts through its last New York day
# (inclusive) and is refused after it unless Krish extends the date here; an approval-only channel takes
# only an unscheduled draft, which waits in Buffer for Krish's yes, and never a scheduled post; a frozen
# channel takes no write at all.
# Personal social media plan, locked 10 Dec 2026 (https://claude.ai/artifact/HkL8VC7PM3nnBD9iCwB4JN,
# questions 1, 3 and 4): Threads is kept and fed by Buffer; X @TheRealKrisho posts as Krish, one a day,
# each post saved as a draft that needs his approval, with Buffer's 28 weekly X slots cut to 7; TikTok
# @therealkrisho is uploaded by hand in TikTok, with no Buffer slots.
KEPT_CHANNELS = frozenset({'instagram', 'youtube', 'substack-notes', 'threads'})
TRIAL_CHANNELS = {'facebook': '2026-12-27'}
APPROVAL_ONLY_CHANNELS = {'x': 7}  # channel -> Buffer posting slots a week; drafts only, each approved by Krish
PROPOSED_FROZEN = frozenset({'tiktok'})
DECISION_20_SIGNED = '2026-12-10'  # Ruling (Krish, 2026-12-10): signed; None while it was unsigned
FROZEN_REASON = 'frozen by decision 20'
NATIVE_ONLY = {'tiktok': 'Krish uploads it natively in TikTok, never through Buffer'}
APPROVAL_ONLY_REASON = ('approval-only by decision 20: it takes only an unscheduled draft that waits for '
                        'Krish\'s approval, never a scheduled post')


def frozen_channels():
    """The channels frozen now: PROPOSED_FROZEN once decision 20 is signed, none before."""
    return PROPOSED_FROZEN if DECISION_20_SIGNED else frozenset()


def approval_only_a_day(channel):
    """The most posts a day an approval-only channel takes (its weekly slots over seven days), or None when decision
    20 sets no such limit: the channel is not approval-only, or the decision is unsigned."""
    if not DECISION_20_SIGNED or channel not in APPROVAL_ONLY_CHANNELS:
        return None
    return APPROVAL_ONLY_CHANNELS[channel] // 7


def trial_open(channel, day=None):
    """Whether channel is a trial channel still inside its trial on New York day (YYYY-MM-DD, default today)."""
    end = TRIAL_CHANNELS.get(channel)
    return end is not None and (day or ny_today()) <= end


def decision_20_errors(channel, day=None, draft=False):
    """Why decision 20 refuses a post on channel on New York day (default today), if it does. Nothing while
    decision 20 is unsigned. Signed: a kept channel and an open trial post; an approval-only channel takes a
    draft (draft True: saveToDraft, no dueAt) and refuses anything scheduled; a trial past its last day and
    every frozen channel are refused."""
    if not DECISION_20_SIGNED or channel in KEPT_CHANNELS or trial_open(channel, day):
        return []
    if channel in APPROVAL_ONLY_CHANNELS:
        return [] if draft is True else [str(channel) + ' is ' + APPROVAL_ONLY_REASON]
    if channel in TRIAL_CHANNELS:
        return [str(channel) + '\'s trial ended on ' + TRIAL_CHANNELS[channel]
                + ' (decision 20); refused unless Krish extends it']
    why = NATIVE_ONLY.get(channel)
    return [str(channel) + ' is ' + FROZEN_REASON + (': ' + why if why else '')]


def _not_ours(channel_id, channel):
    """Why channel_id is never this engine's to act on (not text, handed off, another venture's), if it is not."""
    if not isinstance(channel_id, str):
        return ['Buffer channelId must be text, not ' + type(channel_id).__name__]
    if channel_id in HANDED_OFF_CHANNELS or owners.owner(channel):
        return ['Buffer channel ' + channel_id + ': '
                + owners.refusal(HANDED_OFF_CHANNELS.get(channel_id) or channel)]
    if channel_id in DENIED_CHANNELS:
        return ['Buffer channel ' + channel_id + ' is ' + DENIED_CHANNELS[channel_id]
                + ', another venture\'s; this engine never acts on it']
    return []


def _not_pinned(channel, channel_id):
    if channel_id != BUFFER_CHANNEL_ID.get(channel):
        return ['Buffer channel ' + str(channel_id) + ' is not this engine\'s pinned ' + str(channel) + ' channel']
    return []


def channel_id_errors(channel, channel_id):
    """Why channel_id is not this engine's pinned Buffer channel for channel, if it is not. Pinning only: a read
    path checks this, so a frozen channel's history is still read and judged. A write path checks write_errors."""
    return _not_ours(channel_id, channel) or _not_pinned(channel, channel_id)


def write_errors(channel, channel_id, day=None, draft=False):
    """Why this engine may not write (create, edit or schedule) a post on channel_id as channel on New York day
    (default today), if it may not: everything channel_id_errors refuses, and decision 20. Decision 20 reads both
    the channel named and the channel the id is pinned to, so a frozen id is refused whatever name it is sent
    under. draft is True only for an unscheduled draft save (saveToDraft, no dueAt): the one write an
    approval-only channel takes. Every write path checks this."""
    refused = _not_ours(channel_id, channel)
    if refused:
        return refused
    pinned_as = next((name for name, cid in BUFFER_CHANNEL_ID.items() if cid == channel_id), None)
    for name in dict.fromkeys(c for c in (channel, pinned_as) if c in BUFFER_CHANNEL_ID):
        refused = decision_20_errors(name, day, draft)
        if refused:
            return ['Buffer channel ' + channel_id + ': ' + refused[0]]
    return _not_pinned(channel, channel_id)


def read_channel(channel_id, at=None):
    """The channel a post on Buffer channel channel_id is read as, or None: one of the seven pinned channels
    whatever its time; a handed-off channel only when at (the post's sentAt, or its dueAt) is before the
    handover (owners.before_handover). For reading only, never a write."""
    if not isinstance(channel_id, str):
        return None
    if channel_id in HANDED_OFF_CHANNELS:
        channel = HANDED_OFF_CHANNELS[channel_id]
        return channel if owners.before_handover(channel, at) else None
    return next((channel for channel, cid in BUFFER_CHANNEL_ID.items() if cid == channel_id), None)


def report_field(day=None):
    """This engine's channels for Control Center (protocol 1.17.0 buffer_channels): a go-live of posts is
    approved only when each post names exactly the id listed here for its channel. Once decision 20 is
    signed, allowed is the kept channels, the approval-only channels (a post there is a draft Krish approves in
    Buffer) and each trial still open on New York day (default today), and the frozen and ended ones join denied; the 1.17.0 field has no other key, so that is how they are reported.
    Unsigned, every pinned channel is allowed, as before."""
    allowed = {channel: cid for channel, cid in BUFFER_CHANNEL_ID.items() if not decision_20_errors(channel, day, draft=True)}
    refused = {cid for channel, cid in BUFFER_CHANNEL_ID.items() if channel not in allowed}
    return {'allowed': dict(sorted(allowed.items())),
            'denied': sorted(set(DENIED_CHANNELS) | set(HANDED_OFF_CHANNELS) | refused)}
