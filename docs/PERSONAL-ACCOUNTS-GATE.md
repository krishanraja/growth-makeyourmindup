# Krish's own accounts: who drafts, and where the gate lives

Status: Current
Owner: Krish Raja
Last verified: 2026-12-10

Source: the personal social media plan Krish locked on 10 December 2026
(https://claude.ai/artifact/HkL8VC7PM3nnBD9iCwB4JN). It covers his own accounts, which post in his name, never the
brand's: X @TheRealKrisho, TikTok @therealkrisho and LinkedIn /in/krish-raja.

## Who does what

| Account | Drafts the words | Runs the channel |
|---|---|---|
| X @TheRealKrisho | content-engine | this engine: each post saved in Buffer as a draft that waits for Krish's approval, 7 slots a week (decision 20, `engine/buffer_channels.py`) |
| TikTok @therealkrisho | content-engine | Krish uploads natively in TikTok; never Buffer (decision 20); this engine measures |
| LinkedIn /in/krish-raja | growth-mindmake | growth-mindmake; Krish publishes by hand |

Why content-engine drafts X and TikTok: the one-engine ruling of 26 November 2026 gives content-engine every asset and
every caption, and this repository writes none (`docs/ENGINE-BOUNDARY.md`, R132).

## The gate

This repository keeps no voice rules and no channel playbook for these accounts. Krish is deciding where they live
(10 December 2026); until he rules, they are not copied here. What this engine checks before anything reaches his
accounts:

- every post in his name has passed Control Center `check_voice` for its channel, with its score shown beside it;
- Krish has approved the exact words (on X, in Buffer's approval step; decision 20 refuses anything scheduled);
- nothing posts that has not passed: silence beats a bad post.

The voice rules themselves live in ai-harness `krish-voice`, read live with `get_skill`.
