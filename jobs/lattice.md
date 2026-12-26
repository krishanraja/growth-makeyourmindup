# Job: other people's audiences, every week

Part of an Acquisition session ("Run Acquisition"). Read `jobs/acquisition.md`
first: every rule there holds here. This page adds the weekly rhythm (Ruling,
Krish, 2026-12-26: "the full plan for everything, all of it"; `docs/GET-GOING.md`, Y4).

## Who drafts

This engine does, in a session Krish is driving. There is no second drafter.
Control Center's protocol ("On his list: one ask at a time, one copy of a
thing") says its People and Visibility pages own outreach for Make Your Mind Up.
Krish's later ruling of 5 November 2026 gives it to this engine (`AGENTS.md`,
"Outreach for Make Your Mind Up"), and this repository follows that ruling. Before
drafting to anyone, check that Control Center holds no open note or pitch to them.
If it does, leave that person to Control Center.

Krish approves each exact draft and sends it. Nothing here sends.

## The three routes, one a week each at most

1. **A recommendation swap** with a newsletter whose readers would want this one
   (`jobs/swaps.md`).
2. **A partner piece:** one existing piece of ours, offered to someone whose
   readers it helps (`jobs/partners.md`).
3. **Krish's own other audiences:** one line that points people who already follow
   Krish elsewhere to the publication. content-engine writes the line. This
   engine gives it the link and the place. Krish's personal LinkedIn is
   growth-mindmake's, so that one is a handoff, never a draft here.

## Each week

1. `python growth.py engine lattice` counts what was sent, answered, declined and
   is live. The Monday report carries the same counts.
2. If a draft is waiting for Krish, get that one answered before writing another
   (`docs/QUALITY_MANUAL.md`, "Outreach").
3. With nothing waiting, take the strongest open route and write one draft.
4. `python growth.py engine link OPPORTUNITY_ID` gives that partner's one subscribe
   link. It is the same every time and names nobody. Put it in the draft. Substack
   counts its sign-ups under `partner`, which counts toward the North Star.
5. When Krish sends it, or an answer comes, record it the same day:

       python growth.py engine outcome ASK_ID sent --on YYYY-MM-DD --evidence REF

   The steps are `sent`, `delivered`, `replied`, `declined`, `booked`, `live` and
   `subscriber_attributed`. `REF` says where the proof is kept, never a name or an
   address: this repository is public. A `sent` needs Krish's recorded approval
   first. `declined` closes the route for good.

## Stop when

Five asks have been sent and none answered. Then change the offer, not the wording.
