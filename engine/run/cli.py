"""growth.py run: route each command to its module, imported only when used.

Every module's main(argv) receives the whole argv, command word first.

`link dm <piece id>` is the one verb answered here (also reached as `growth.py link dm <piece id>`): it prints both
links of a keyword DM (engine/route.py dm_links; the plan Krish approved on 8 Dec 2026, M1), read only.
"""
import argparse
import datetime as dt
import importlib
import json
import sys

ROUTES = {'new': 'spec', 'drafts': 'spec', 'lint': 'spec', 'status': 'spec', 'send-test': 'spec', 'pack': 'pack',
          'card': 'cards',
          'release': 'release', 'decide': 'decision', 'measure': 'measure', 'northstar': 'measure',
          'verdict': 'measure', 'subscribers': 'subscribers', 'learn': 'learn',
          'cost': 'cost', 'ga4': 'ga4', 'autorelease': 'autorelease', 'keys': 'keys',
          'dispatch-check': 'backup', 'calendar': 'calendar',
          'handoff': 'handoff', 'maker': 'maker', 'weekplan': 'weekplan',
          'board': 'board_tick', 'paid': 'paid_audit',
          'discoverability': 'discoverability', 'edition': 'edition',
          'capabilities': 'capability_refresh', 'forecast': 'forecast', 'link': None}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in ROUTES:
        print('usage: growth.py run {' + ','.join(ROUTES) + '} ...')
        return 2
    if argv[0] == 'link':
        return link(argv[1:])
    name = 'engine.run.' + ROUTES[argv[0]]
    try:
        module = importlib.import_module(name)
    except ModuleNotFoundError as exc:
        if exc.name != name:
            raise
        print(argv[0] + ': not built yet')
        return 2
    return module.main(argv)


def link(argv, out=print):
    """`link dm <piece id> --article <https piece address> [--day YYYY-MM-DD] [--channel instagram|facebook] [--json]`.

    Prints the keyword DM's two links, each counted at from and src=dmb-<MMDD> (dmf- on Facebook), the Brain Food
    link with utm_content too. --day is the Reel's New York publish day, today by default. Read only: it writes,
    posts, sends and arms nothing. Until the counted route is live it says so, and exits 0 all the same."""
    from .. import route
    from ..core import today
    parser = argparse.ArgumentParser(prog='growth.py link dm', description=link.__doc__.split('\n')[0])
    parser.add_argument('kind', choices=('dm',))
    parser.add_argument('piece_id')
    parser.add_argument('--article', required=True, help="the piece's own https address on makeyourmindup.ai")
    parser.add_argument('--day', help="the Reel's New York publish day, YYYY-MM-DD (default today)")
    parser.add_argument('--channel', choices=tuple(route.DM_DOOR), default='instagram')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        day = dt.date.fromisoformat(args.day) if args.day else today()
        links = route.dm_links(args.piece_id, args.article, day, args.channel)
    except ValueError as exc:
        out('link dm: ' + str(exc))
        return 1
    if args.json:
        out(json.dumps(links, indent=2))
        return 0
    out('ARTICLE_LINK   ' + links['article_link'])
    out('SUBSCRIBE_LINK ' + links['subscribe_link'])
    out('from=' + links['from'] + ' src=' + links['src'] + ' utm_content=' + links['utm_content'])
    out('live' if links['live'] else links['why'])
    return 0
