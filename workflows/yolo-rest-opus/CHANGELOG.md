# Changelog

All notable changes to the `yolo-rest-opus` workflow are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this workflow adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] — 2026-12-02

### Added
- Initial release. Derived from `yolo` 0.9.0, with two changes:
  - **No `specify` step.** It is for a feature whose spec already exists. The
    `worktree` step never calls `--from-description`: with no feature branch to
    continue, it reports `reason=no_feature` and writes no run context. `plan`
    fails loudly if `<feature_dir>/spec.md` is missing.
  - **Pinned model.** `workflow.model` is `{{ inputs.model }}`, default
    `claude-opus-5-5`, so every step runs `claude -p … --model claude-opus-5-5`
    instead of the account default.
