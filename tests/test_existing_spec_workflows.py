"""Tests for the workflows that start from an existing spec.

Each is a sibling workflow minus its specify step, with every step on one pinned
model: yolo-rest-opus from yolo, build-it-checked from send-it-checked. The shared
blocks (isolation, preflight, artifact visibility, feature resolution) are covered
by the suites that parametrize over every workflow; this file covers what differs,
and that the copied steps have not drifted from their source.
"""

from __future__ import annotations

from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

REPO_ROOT = Path(__file__).resolve().parent.parent

# derived workflow -> the workflow it was copied from
PAIRS = {"yolo-rest-opus": "yolo", "build-it-checked": "send-it-checked"}


def load(workflow_id: str) -> dict:
    path = REPO_ROOT / "workflows" / workflow_id / "workflow.yml"
    return yaml.safe_load(path.read_text())


def steps(workflow_id: str) -> dict[str, dict]:
    return {s["id"]: s for s in load(workflow_id)["steps"]}


def args(step: dict) -> str:
    return step["input"]["args"]


@pytest.mark.parametrize("derived,source", PAIRS.items())
def test_steps_are_the_source_minus_specify(derived, source):
    source_ids = [s["id"] for s in load(source)["steps"]]
    assert [s["id"] for s in load(derived)["steps"]] == [
        i for i in source_ids if i != "specify"
    ]


@pytest.mark.parametrize("derived", PAIRS)
def test_every_step_runs_on_the_pinned_model(derived):
    # Without a workflow-level model the claude integration passes no --model and
    # `claude -p` runs on the account default.
    wf = load(derived)
    assert wf["workflow"]["model"] == "{{ inputs.model }}"
    assert wf["inputs"]["model"]["default"] == "claude-opus-5-5"
    for step in wf["steps"]:
        assert "model" not in step, f"{step['id']} overrides the pinned model"


@pytest.mark.parametrize("derived", PAIRS)
def test_the_worktree_step_never_mints_a_feature(derived):
    worktree = args(steps(derived)["worktree"])
    assert "NEVER call --from-description" in worktree
    assert '--from-description "{{ inputs.spec }}"' not in worktree
    assert "reason=no_feature" in worktree


@pytest.mark.parametrize("derived", PAIRS)
def test_plan_requires_an_existing_spec(derived):
    assert "SPEC REQUIRED" in args(steps(derived)["plan"])


DRIFT_CASES = [
    (derived, source, step_id)
    for derived, source in PAIRS.items()
    for step_id in steps(derived)
    if step_id != "worktree"
]


@pytest.mark.parametrize(
    "derived,source,step_id",
    DRIFT_CASES,
    ids=[f"{d}:{s}" for d, _, s in DRIFT_CASES],
)
def test_copied_steps_match_their_source(derived, source, step_id):
    """Apart from plan's SPEC REQUIRED block, every copied step is verbatim."""
    ours = args(steps(derived)[step_id])
    theirs = args(steps(source)[step_id])
    if step_id == "plan":
        head, _, tail = ours.partition("SPEC REQUIRED")
        ours = head + "PRIOR WORK" + tail.partition("PRIOR WORK")[2]
    assert ours == theirs
