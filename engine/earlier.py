"""What Krish already decided about an ask, read before the ask is sent (Control Center ENGINE-PROTOCOL.md,
"What he already decided"; POST earlier, features.earlier_answers, 30 December 2026). The answers are codes, dates
and this engine's own proposal ids, never his words. They are evidence, never permission.

Two asks are left out: a strategy question whose newest answer under the same title was No, and one already waiting
for him under another id. Everything else goes, because a title is not the whole ask: a send or a post carries its own
exact words, a go-live or a check-in belongs to a plan he approved, and an ask that comes back by design has the same
title over new content. Those are counted in the report's line. A read that fails is "could not be checked", never
"he said nothing", and it never stops the run.
"""
import re

PER_CALL, TEXT_MIN = 20, 8  # Control Center's limits on one call
DAY = re.compile(r'\d{4}-\d{2}-\d{2}')


def _plural(n, one, many=None):
    return f'{n} {one if n == 1 else many or one + "s"}'


def _is_no(match):
    return match.get('outcome') in ('declined', 'no') and match.get('reason_code') != 'not_now'


# His answer, whichever way it went. An ask that ran out or still waits is not one.
ANSWERS = ('approved', 'declined', 'done', 'yes', 'no', 'not_now', 'answered')


def _still_no(match, same):
    """Whether his newest answer to this same question was No. A later or undated other answer means it goes."""
    return _is_no(match) and not any(
        other.get('outcome') in ANSWERS and not _is_no(other)
        and not (other.get('on') and match.get('on') and str(other['on']) < str(match['on'])) for other in same)


def _answers(asks, post):
    """Each ask that was answered, with its matches. An ask missing from it could not be checked."""
    out = {}
    askable = [p for p in asks if len(p['title'].strip()) >= TEXT_MIN]
    for start in range(0, len(askable), PER_CALL):
        page = askable[start:start + PER_CALL]
        try:
            got = post({'questions': [{'ref': p['proposal_id'], 'text': p['title'].strip()[:500]} for p in page]})
        except Exception:  # noqa: BLE001 - whatever went wrong, these could not be checked and the line says so
            continue
        rows = got.get('answers') if isinstance(got, dict) and got.get('ok') is True else None
        sent = {p['proposal_id'] for p in page}
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict) or not isinstance(row.get('ref'), str) or row['ref'] not in sent \
                    or row.get('status') not in ('found', 'none') or not isinstance(row.get('matches'), list):
                continue
            # An ask is sent again under its own id until he answers it. That is not an earlier one.
            out[row['ref']] = [m for m in row['matches'] if isinstance(m, dict) and m.get('proposal_id') != row['ref']]
    return out


def ask(proposals, features, post, withdrawn=(), repeats=lambda p: False):
    """(kept, held, line). features: Control Center's capabilities features. post(body): the route's parsed answer.
    withdrawn: ids this same report takes back. repeats(p): whether an ask comes back by design under one title."""
    proposals = list(proposals)
    asks = list({p['proposal_id']: p for p in proposals if p.get('wall') != 'none'}.values())
    if not isinstance(features, dict) or features.get('earlier_answers') is not True or not asks:
        return proposals, [], None
    answers, back = _answers(asks, post), set(withdrawn)
    held, refused, ran_out = [], 0, 0
    for p in asks:
        matches = answers.get(p['proposal_id'], [])
        by_title = p['wall'] == 'strategy' and (p.get('stage') or 'plan') == 'plan' and not repeats(p)
        same = [m for m in matches if m.get('same') is True] if by_title else []
        no = next((m for m in same if _still_no(m, same)), None)
        waits = next((m for m in same if m.get('outcome') == 'waiting' and m.get('proposal_id') not in back), None)
        if no or waits:
            day = (no or waits).get('on')
            held.append({'proposal_id': p['proposal_id'], 'because': 'turned_down' if no else 'already_waiting',
                         'on': day if isinstance(day, str) and DAY.fullmatch(day) else None})
        elif any(_is_no(m) for m in matches):
            refused += 1
        elif any(m.get('outcome') == 'ran_out' for m in matches):
            ran_out += 1
    gone = {h['proposal_id'] for h in held}
    said = [h['proposal_id'] + ', which ' + (('he already turned down' if h['because'] == 'turned_down' else 'is already waiting for him')
                                             + (f' {"on" if h["because"] == "turned_down" else "since"} {h["on"]}' if h['on'] else ''))
            for h in held]
    parts = [f'Asked Control Center what Krish already decided about {_plural(len(asks), "ask")} before sending.']
    if said:
        parts.append('Left out ' + '; and '.join(said[:2]) + (f'; and {len(said) - 2} more' if len(said) > 2 else '') + '.')
    if refused:
        parts.append(f'Also, {_plural(refused, "ask is", "asks are")} close to something he turned down.')
    if ran_out:
        parts.append(f'Also, {_plural(ran_out, "ask is", "asks are")} close to one that ran out unanswered.')
    if len(asks) > len(answers):
        parts.append(f'Also, {len(asks) - len(answers)} could not be checked.')
    return [p for p in proposals if p['proposal_id'] not in gone], held, ' '.join(parts)[:500]
