"""Pin decision 20 unsigned for the tests of release mechanics.

Krish signed decision 20 on 10 Dec 2026 (engine/buffer_channels.py DECISION_20_SIGNED), so in production X takes
only drafts that wait for his approval and TikTok takes no Buffer write. Many older tests exercise release, the
maker, autorelease and the handoff on X and TikTok fixtures. They test those mechanics, never decision 20, so they
run with it unsigned. Decision 20's own behaviour, signed, is pinned in tests/test_buffer_channels.py.

A module opts in with: from tests.decision20 import setUpModule, tearDownModule  # noqa: F401
"""
from engine import buffer_channels

# Set and restored by hand, never with mock.patch: several of these modules call mock.patch.stopall() in their
# cleanups, which would stop a module-wide patcher after their first test.
_SIGNED = buffer_channels.DECISION_20_SIGNED


def setUpModule():
    buffer_channels.DECISION_20_SIGNED = None


def tearDownModule():
    buffer_channels.DECISION_20_SIGNED = _SIGNED
