---
name: prove
description: Get direct proof that a change works in this repo, cheaply. Use for every full-send or full-stop proof step, for "test it", "verify it", or "show me it works".
---

# Prove

Proof is evidence you observed in this session. The best proof is the one a user would accept: the
real app doing the right thing. The cheapest proof that is still direct wins.

## Pick the proof

1. **Bug fix:** reproduce the failure first. Then fix it and run the same reproduction. A logic,
   data, or protocol bug also gets the fewest failing tests that fail on `main`, in an existing test
   file where one fits.
2. **Behavior change:** run the app or the command the way a user would, and capture the result.
3. **UI change:** run the app, take before and after screenshots of the same state, and a short video
   for motion or timing. In T3 Code, use the built-in browser preview tools, then close tabs you
   opened.
4. **Everything:** `scripts/check` passes.

Green mocked tests do not prove that the user experience works.

## Keep it cheap

- Use real-shaped data. Copy or seed realistic data into your sandbox instead of testing on an empty
  database. Never point at the founder's real data.
- Fake paid and external services (model APIs, payments, email) with recorded responses or a local
  fake. Use a real paid service only when the change depends on its behavior, and then its cheapest
  tier or model.
- Start one dev server and reuse it. Stop what you started, by the PID you captured.
- If proving something is slow or impossible, that is friction. Fix the repo so the next agent can
  prove it fast (a fixture, a fake, a seed script), and note it in the PR's Friction line.

## Show it

Upload screenshots and videos to the PR, not to the repo. In the PR's Evidence section, write what you
ran and what you saw, in one or two lines each.

## This repo

{{stack-setup fills this in: how to start the app, where seed data comes from, which fakes exist,
and how to capture screenshots. Keep it to commands and one line of context each.}}
