# Rule modules

Copy a module into `AGENTS.md` only when the project has that surface. These are t3code's rules,
made stack-neutral.

## UI

Add to "Verifying":

- UI changes get one integrated pass in the real app, with before/after screenshots. Motion or
  timing gets a short video.
- Purely visual fixes (spacing, color, alignment, layout shift) get captures as proof and no test.
  Do not add UI tests for nitpicks, and do not ask for one in review when a capture shows it.
- Write a browser test only for behavior that needs a real browser: layout and scrolling, focus and
  pointer input, real workers. Logic a component calls gets a unit test beside it.

Add to "Taste":

- Product UI uses the shared primitives instead of rebuilding them. A raw button, input, or select
  styled to look like a control is a finding when the primitive exists.
- Styling lives with the component that renders it. New global CSS only for what the founder can't
  express.
- Users notice a dropped frame, a lying spinner, and a stale label. No continuously repainting
  animations.
- Performance is a feature. Watch for sending too much data, heavy lists, and animations that spike
  the GPU.

## Servers, jobs, and background work

Add to "Verifying":

- When side effects run after a commit (queues, workers, event handlers), tests drain the worker or
  await the persisted event that marks the milestone. Never sleep.
- Backend behavior changes ship with focused tests for that behavior. A server-only fix with no
  visible surface ships the test plus a short runtime transcript.

Add to "Taste":

- Server features are services or modules; transports stay thin. A route, RPC handler, or tool
  handler decodes input, calls one service method, and maps errors. Filesystem, git, process, or
  persistence work does not live in the handler.

Add to "Hit every surface":

- **Agents.** A capability a user can trigger is usually one an agent should reach too (API, CLI,
  or MCP). That only works when it is a service method, not handler code.

## i18n

Add to "Hit every surface":

- **Languages.** User-facing text ships in every locale. Add the keys to every catalog in the same
  PR, and add a check that fails on missing keys.

## Model-facing text (prompts, tool descriptions, agent instructions)

When the project ships text that a model reads, add an `evals/` directory with these rules (from
t3code's evals README):

- An eval runs a real model against the real text and scores what it does. Use one where a unit
  test cannot help.
- A case reproduces a real bad experience, or guards a real good one. Name its source.
- Add the case before the fix. It must fail on the old text and pass on the new text.
- Add control cases where the correct action is ordinary work, to catch a fix that overcorrects.
- Model output varies. Run each case several times. Compare against a baseline on the same model.
- The eval imports the text under test from source. Never copy prompts into the eval.
- Evals cost money, so CI does not run them. Run the cases your change touches before merging.
