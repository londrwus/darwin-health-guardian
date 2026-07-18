Read ROADMAP.md in the repo root.

1. Find the FIRST task marked `[ ]` whose Needs are all `[x]`. If an argument was given ($ARGUMENTS, e.g. "G4.3"), target that task instead — but refuse and explain if its Needs aren't met.
2. Restate the task in one line, list the docs/NN files it references, and read them before writing code.
3. Implement it fully, honoring every rule in CLAUDE.md (hackathon mode, ≤2s path, DeepSeek/OpenAI split, no frontend, Ubuntu 24.04).
4. Run the task's **Verify** step literally. If it fails, fix and re-run — do not check the box on a failing verify.
5. On success: edit ROADMAP.md to mark the task `[x]`, add a one-line note under it if anything deviated from spec, and commit with message `G<id>: <task summary>`.
6. If blocked on external factors (missing token, pending approval), mark `[~]` with the reason, commit, and report what the human must do (G0 items are always human).
7. Finish by naming the next eligible task and its estimated size. Do NOT start it — one task per /goal invocation.
