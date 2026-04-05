# Public Release Checklist

Use this checklist when copying `compound-ideation` into its own public repository.

## Copy Into The New Repo

Keep these paths:

- `.codex-plugin/`
- `LICENSE`
- `README.md`
- `.gitignore`
- `assets/`
- `scripts/`
- `skills/`
- `tests/`
- `examples/showcase/`
- `examples/prompt-recipes.md`

## Do Not Copy

Leave these out of the public repo:

- `examples/sessions/`
- `**/__pycache__/`
- `*.pyc`
- `.compound-ideation/`
- any vault-only notes, attachments, or private project material outside this plugin

## After Copying

1. Rename the new repo root to `compound-ideation`.
2. The safest copy path is:

```bash
bash scripts/export-public-repo.sh /tmp/compound-ideation
```

3. Update `.codex-plugin/plugin.json` with the final `repository` and `homepage` URLs.
4. Confirm the top-level README still uses relative links only.
5. Install the skill locally if needed:

```bash
bash scripts/install_to_codex.sh
```

6. Re-generate the showcase packet if you changed synthesis phrasing:

```bash
bash scripts/run-loop.sh \
  --brief examples/showcase/weekly-review/brief.md \
  --ideas examples/showcase/weekly-review/ideas.md \
  --tradeoff-seeds examples/showcase/weekly-review/raw-tradeoffs.md \
  --out-dir examples/showcase/weekly-review \
  --budget low \
  --synth-mode deep
```

## Release Gate

Run these before publishing:

```bash
bash scripts/export-public-repo.sh /tmp/compound-ideation
cd /tmp/compound-ideation
python3 scripts/redteam_skill_bundle.py
env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_productization.py tests/test_compound_synthesis.py
```

## Nice-To-Have Before The First Public Push

- start a fresh Codex session and confirm `$compound-ideation` is discoverable
- keep `examples/showcase/weekly-review/30-compound-packet.md` readable enough to serve as a landing-page demo
- avoid publishing any example that contains founder-specific narrative or private planning context
