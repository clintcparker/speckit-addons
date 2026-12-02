# build-it-checked — existing spec to PR, with review and QA, on a pinned model

Use this when the spec is **already written**, for example from an interactive
design session on one model, and you want a different model to build the rest
unattended. It is `send-it-checked` without the `specify` step: `worktree` →
`plan` → `tasks` → `screenshots-before` → `implement` → `review` → `qa` →
`screenshots-after` → `ship`. It ends in an open pull request. Every step runs
on one pinned model, `claude-opus-5-5` by default.

```bash
# from inside the feature's worktree (or with the primary on its feature branch)
specify workflow run build-it-checked \
  -i spec="Build specs/019-ui-redesign-identity; the spec is specs/019-ui-redesign-identity/spec.md"
```

## Why it exists

- **Design on one model, build on another.** Spec Kit's claude integration adds
  `--model` to `claude -p` only when the workflow names a model, and
  `send-it-checked` names none. So every step runs on your account default, which
  may be the model you designed with. This workflow sets `workflow.model`, which
  every command step inherits.
- **The spec already exists.** `send-it-checked` adopts an existing spec, but
  only because its prompt asks it to. This workflow has no `specify` step at all.
  Its `worktree` step never creates a feature from the description, and `plan`
  fails loudly if `spec.md` is missing.

Everything else matches `send-it-checked`: the extension preflight, run context,
worktree discipline, artifact visibility, the one fix-and-re-run pass each for
review and QA, the before/after screenshots and the ship step. Its
[README](../send-it-checked/README.md) covers all of it in detail.

## Requires

The same five extensions as `send-it-checked`: `worktrees` **≥ 2.4.0**, `ship`,
`staff-review`, `qa` and `screenshots`. The `worktree` step checks for all five
before it takes the run lock, and stops the run if any is missing.

```bash
specify extension catalog add \
  https://raw.githubusercontent.com/clintcparker/speckit-addons/main/extensions/catalog.json \
  --name speckit-addons --install-allowed --priority 5
specify extension add worktrees
specify extension add ship
specify extension add staff-review
specify extension add qa
specify extension add screenshots
```

Then install the workflow:

```bash
specify workflow catalog add \
  https://raw.githubusercontent.com/clintcparker/speckit-addons/main/workflows/catalog.json
specify workflow add build-it-checked
```

## Inputs

| Input | Required | Default | Description |
|---|---|---|---|
| `spec` | yes | — | Context passed to every step. Name the feature directory and its `spec.md`. |
| `integration` | no | `auto` | Which agent integration to dispatch to. `auto` uses whatever the project was initialized with. |
| `target_branch` | no | `main` | The branch the pull request targets. |
| `model` | no | `claude-opus-5-5` | Passed to the agent CLI as `--model` on every step. Override with `-i model=<id>`. |

The default is a Claude model id. If you use another integration, pass that
agent's own model name.

## Steps

| Step | Command | Provided by |
|---|---|---|
| `worktree` | `speckit.worktrees.create` | `worktrees` extension |
| `plan` | `speckit.plan` | core |
| `tasks` | `speckit.tasks` | core |
| `screenshots-before` | `speckit.screenshots.capture` | `screenshots` extension |
| `implement` | `speckit.implement` | core |
| `review` | `speckit.staff-review.run` | `staff-review` extension |
| `qa` | `speckit.qa.run` | `qa` extension |
| `screenshots-after` | `speckit.screenshots.capture` | `screenshots` extension |
| `ship` | `speckit.ship.run` | `ship` extension |

If there is no feature branch to build, the `worktree` step reports
`worktree_isolation=failed reason=no_feature` and writes no run context, so
every later step fails loudly instead of inventing a feature.

## Caveats

- **The spec must exist.** For a new feature, use `send-it-checked`.
- **The steps are a copy of `send-it-checked`'s.** When `send-it-checked`
  changes, copy those changes here too. `tests/test_existing_spec_workflows.py`
  fails if any copied step drifts from its source.
- **Every caveat in [`send-it-checked`'s README](../send-it-checked/README.md#caveats) applies.**

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
