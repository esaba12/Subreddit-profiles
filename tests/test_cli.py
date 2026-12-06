"""The CLI exposes one subcommand per SPEC §3 stage; unbuilt ones exit with code 2."""

import pytest
from typer.testing import CliRunner

from sip.cli import NOT_BUILT_EXIT, app

runner = CliRunner()

STAGES = [
    "ingest",
    "universe",
    "relevance",
    "sample",
    "annotate",
    "label",
    "train",
    "infer",
    "aggregate",
    "embed",
    "validate",
    "export",
]


def test_help_lists_every_stage() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    for stage in STAGES:
        assert stage in result.output


@pytest.mark.parametrize("stage", ["universe", "infer", "validate"])
def test_unbuilt_stage_exits_with_not_built_code(stage: str) -> None:
    result = runner.invoke(app, [stage])
    assert result.exit_code == NOT_BUILT_EXIT


def test_device_command_prints_a_device() -> None:
    result = runner.invoke(app, ["device"])
    assert result.exit_code == 0
    assert result.output.strip() in {"cuda", "mps", "cpu"}
