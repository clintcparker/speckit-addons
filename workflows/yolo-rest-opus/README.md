# yolo-rest-opus — the rest of the SDD cycle, on a pinned model

Use this when a feature is **already specified** and you want the rest done
unattended: `worktree` → `plan` → `tasks` → `implement`, with no review gates.
Every step runs on one pinned model, `claude-opus-5-5` by default.

```bash
# from inside the feature's worktree (or with the primary on its feature branch)
specify workflow run yolo-rest-opus \
  -i spec="Continue specs/019-ui-redesign-identity; the spec is specs/019-ui-redesign-identity/spec.md"
```

## Why it exists

Two things go wrong when you run `yolo` to finish a feature whose spec you
wrote interactively:

- **The model is whatever your account default is.** Spec Kit's claude
  integration adds `--model` to `claude -p` only when the workflow names a
  model, and `yolo` names none. So every step runs on the account or
  `settings.json` default. This workflow sets `workflow.model`, which every
  command step inherits.
- **It always includes `specify`.** Current `yolo` adopts an existing spec
  rather than writing a new one, but that is a prompt-level promise that the
  run still pays for. This workflow has no `specify` step at all, and `plan`
  fails loudly if `spec.md` is missing.

Everything else matches `yolo`. The steps are copied from it: run context,
worktree discipline, artifact visibility, prior-work adoption, lock release.

## Install

If you have not already registered this repo's catalog:

```bash
specify workflow catalog add \
  https://raw.githubusercontent.com/clintcparker/speckit-addons/main/workflows/catalog.json
```

Then:

```bash
specify workflow add yolo-rest-opus
```

Like `yolo`, the first step needs the
[`worktrees`](https://github.com/clintcparker/speckit-addons/tree/main/extensions/worktrees)
extension at **2.4.0 or later**.

## Inputs

| Input | Required | Default | Description |
|---|---|---|---|
| `spec` | yes | — | Context passed to every step. Name the feature directory and its `spec.md`. |
| `integration` | no | `auto` | Which agent integration to dispatch to. `auto` uses whatever the project was initialized with. |
| `model` | no | `claude-opus-5-5` | Passed to the agent CLI as `--model` on every step. Override with `-i model=<id>`. |

The default is a Claude model id. If you use another integration, pass that
agent's own model name.

## Steps

| Step | Command | Provided by |
|---|---|---|
| `worktree` | `speckit.worktrees.create` | `worktrees` extension |
| `plan` | `speckit.plan` | core |
| `tasks` | `speckit.tasks` | core |
| `implement` | `speckit.implement` | core |

```mermaid
flowchart TB
    W["worktree<br/>(command)"] --> B["plan<br/>(command)"]
    B --> C["tasks<br/>(command)"]
    C --> D["implement<br/>(command)"]

    style W fill:#684,color:#fff
    style B fill:#49a,color:#fff
    style C fill:#49a,color:#fff
    style D fill:#49a,color:#fff
```

The `worktree` step stays because it writes `.specify/run-context.json`, and the
later steps take the feature from that file and from nothing else. See
[`yolo`'s README](../yolo/README.md#how-the-steps-agree-on-which-feature-they-are-building).
Here it differs from `yolo` in one way: it never calls `--from-description`. If
there is no feature branch to continue, it reports
`worktree_isolation=failed reason=no_feature` and writes no run context, so
every later step fails loudly instead of inventing a feature.

## Caveats

- **The spec must exist.** For a new feature, use `yolo`.
- **The steps are a copy of `yolo`'s.** When `yolo` changes its `plan`,
  `tasks`, `implement` or `worktree` args, copy those changes here too. The
  copied steps are checked against `yolo`'s by
  `tests/test_existing_spec_workflows.py`, so drift fails CI.
- **Every caveat in [`yolo`'s README](../yolo/README.md#caveats) applies.**

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
