"""Tests for what sets yolo-rest-opus apart from yolo.

It is yolo for a feature that is already specified: no specify step, a worktree
step that never mints a feature, and one pinned model for every step. The shared
blocks (isolation, preflight, artifact visibility, feature resolution) are covered
by the suites that parametrize over every workflow.
"""

from __future__ import annotations

from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

REPO_ROOT = Path(__file__).resolve().parent.parent


def load(workflow_id: str) -> dict:
    path = REPO_ROOT / "workflows" / workflow_id / "workflow.yml"
    return yaml.safe_load(path.read_text())


WF = load("yolo-rest-opus")
STEPS = {s["id"]: s for s in WF["steps"]}


def test_steps_are_yolo_minus_specify():
    yolo_ids = [s["id"] for s in load("yolo")["steps"]]
    assert [s["id"] for s in WF["steps"]] == [i for i in yolo_ids if i != "specify"]


def test_every_step_runs_on_the_pinned_model():
    # Without a workflow-level model the claude integration passes no --model and
    # `claude -p` runs on the account default.
    assert WF["workflow"]["model"] == "{{ inputs.model }}"
    assert WF["inputs"]["model"]["default"] == "claude-opus-5-5"
    for step in WF["steps"]:
        assert "model" not in step, f"{step['id']} overrides the pinned model"


def test_the_worktree_step_never_mints_a_feature():
    args = STEPS["worktree"]["input"]["args"]
    assert "NEVER call --from-description" in args
    assert '--from-description "{{ inputs.spec }}"' not in args
    assert "reason=no_feature" in args


def test_plan_requires_an_existing_spec():
    assert "SPEC REQUIRED" in STEPS["plan"]["input"]["args"]


@pytest.mark.parametrize("step_id", ["plan", "tasks", "implement"])
def test_later_steps_match_yolo_apart_from_the_spec_check(step_id):
    """The copied steps must not drift from yolo's."""
    ours = STEPS[step_id]["input"]["args"]
    theirs = {s["id"]: s for s in load("yolo")["steps"]}[step_id]["input"]["args"]
    if step_id == "plan":
        head, _, tail = ours.partition("SPEC REQUIRED")
        ours = head + "PRIOR WORK" + tail.partition("PRIOR WORK")[2]
    assert ours == theirs
