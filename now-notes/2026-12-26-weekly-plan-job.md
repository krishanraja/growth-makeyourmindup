Status: A GitHub job can now build the week's plan with no model (`.github/workflows/mix-plan.yml`, `docs/MIX.md`, "Built by a job"). It waits for content-engine's first weekly package. Every Sunday at 14:23 UTC it checks that next week has a plan, and with none it posts one hold naming content-engine and fails.
Changed: `growth.py run weekplan` lays out the week from a `growth-week-package/1` and hands it to the existing handoff, which puts it on Krish's list. Only a synthetic package has been through it.
Next: Growth Publishing checks the 28 December package, news sources, clip rights and current board decisions by Sunday 27 December using jobs/mix.md. If no plan exists, the maker's next run says so and fails.
North Star check (2026-12-26): holds.
