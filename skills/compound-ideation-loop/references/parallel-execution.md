# Parallel Execution

Use this only when the user explicitly asks for parallel analysis, multiple viewpoints, or bounded second opinions.

## Default Policy

- Keep the deterministic core authoritative.
- Do not spawn every possible pass.
- Start with the selected outputs from `04-parallel-plan.md`.
- Use the compact instructions in `04-parallel-handoffs.md`.
- Ask each worker to write into `04-parallel-notes/`.
- Merge those notes with `scripts/merge_parallel_notes.py` before changing the main packet.

## First Two Workers To Prefer

Start here unless there is a strong reason not to:

- `tradeoff-analyst`
  - Best first worker when contradictions are already present.
  - Lowest merge risk because it only feeds the pressure layer.
- `synthesis-editor`
  - Best second worker when the user wants stronger critique or a second opinion on the shortlist.
  - Keep its notes out of early stages and merge only at the final synthesis boundary.

## Why These Two First

- They improve pressure and decision quality without contaminating early divergence.
- Their merge boundaries are narrow and easy to enforce.
- They are the safest place to get independent critique before introducing wider fan-out.

## Spawn Contract

When spawning a worker:

1. Use only the selected handoff block for that worker.
2. Do not fork the full conversation if the handoff is enough.
3. Tell the worker to write bounded notes into the `write-target` path from the handoff.
4. Tell the worker not to overwrite the deterministic artifacts.
5. Merge only through `scripts/merge_parallel_notes.py`.

## Suggested Order

1. `tradeoff-analyst`
2. `synthesis-editor`
3. `axis-mapper` when the brief still feels flat
4. `divergence-scout` when the idea field is broad enough to benefit from orthogonal exploration

## Example

- Run `scripts/run-session.sh /path/to/session --budget low --synth-mode deep --parallel auto`
- Open `04-parallel-plan.md`
- Open `04-parallel-handoffs.md`
- Spawn only `tradeoff-analyst` and `synthesis-editor` if they were selected
- Let them write into `04-parallel-notes/`
- Run `python3 scripts/merge_parallel_notes.py --notes-dir /path/to/session/04-parallel-notes`
- Fold the merged notes into tradeoff review or final synthesis
