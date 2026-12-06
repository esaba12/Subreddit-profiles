"""The `sip` command line. One subcommand per pipeline stage (docs/SPEC.md §3).

Stages that aren't built yet print which ROADMAP phase they belong to and exit with
code 2, so scripts (and `make reproduce-small`) can tell "not built" from "failed".

Keep this file thin: parse options here, do the work in the stage's own module.
"""

from __future__ import annotations

from typing import Annotated, NoReturn

import typer

app = typer.Typer(
    name="sip",
    help="Subreddit Issue Profiles pipeline. Stages run in the order listed in docs/SPEC.md §3.",
    no_args_is_help=True,
    add_completion=False,
)

NOT_BUILT_EXIT = 2


def _not_built(stage: str, phase: str) -> NoReturn:
    typer.echo(f"sip {stage}: not implemented yet (docs/ROADMAP.md {phase}).", err=True)
    raise typer.Exit(code=NOT_BUILT_EXIT)


@app.command()
def ingest(
    months: Annotated[str, typer.Option(help="Month or range, e.g. 2026-07 or 2023-01..2026-12.")] = "",
) -> None:
    """Step 1: stream zst NDJSON dumps → Parquet partitioned by month, with hashed authors."""
    _not_built("ingest", "Phase 1")


@app.command()
def universe() -> None:
    """Step 2: choose the subreddits to profile and compute activity stats."""
    _not_built("universe", "Phase 1")


@app.command()
def relevance(
    issues: Annotated[str, typer.Option(help="Issue set: 'core', 'all', or comma-separated ids.")] = "core",
) -> None:
    """Step 3: cheap stage-1 issue detection (lexical + embedding) to find candidate comments."""
    _not_built("relevance", "Phase 2")


@app.command()
def sample(
    purpose: Annotated[str, typer.Option(help="llm_train, llm_dev, gold_dev, gold_infer, gold_audit…")] = "",
    n: Annotated[int, typer.Option(help="Sample size.")] = 0,
) -> None:
    """Step 4: draw stratified samples with known inclusion probabilities."""
    _not_built("sample", "Phase 2")


@app.command()
def annotate(
    batch: Annotated[str, typer.Option(help="Annotation batch id, e.g. pilot-1.")] = "",
) -> None:
    """Local hand-labeling UI (subreddit hidden from the annotator)."""
    _not_built("annotate", "Phase 2")


@app.command()
def label(
    estimate: Annotated[bool, typer.Option("--estimate", help="Print a cost estimate and stop.")] = False,
    run: Annotated[bool, typer.Option("--run", help="Run a paid labeling job (needs --approve).")] = False,
    approve: Annotated[str | None, typer.Option(help="Estimate id Ethan approved.")] = None,
) -> None:
    """Step 5: LLM annotation. Every paid run goes through the budget guard."""
    _not_built("label", "Phase 3")


@app.command()
def train(
    issue: Annotated[str, typer.Option(help="Issue id or 'all'.")] = "all",
) -> None:
    """Step 6: train student classifiers on soft LLM labels."""
    _not_built("train", "Phase 4")


@app.command()
def infer() -> None:
    """Step 7: run the student over every candidate comment; keep full probability vectors."""
    _not_built("infer", "Phase 4")


@app.command()
def aggregate(
    method: Annotated[str, typer.Option(help="Estimator, e.g. pcc, ppi, cascaded_ppi, hb.")] = "cascaded_ppi",
) -> None:
    """Step 8: subreddit × issue × month estimates with confidence intervals."""
    _not_built("aggregate", "Phase 5")


@app.command()
def embed(
    window: Annotated[str, typer.Option(help="Time window, e.g. 2025.")] = "",
) -> None:
    """Step 9: community embeddings from co-commenting (Waller & Anderson style)."""
    _not_built("embed", "Phase 6")


@app.command()
def validate() -> None:
    """Step 10: run every validation check; blocking checks gate export."""
    _not_built("validate", "Phase 6")


@app.command()
def export(
    web: Annotated[bool, typer.Option("--web", help="Write the website data bundle.")] = False,
) -> None:
    """Step 11: write the website bundle, applying the publish floor."""
    _not_built("export", "Phase 6")


@app.command()
def device() -> None:
    """Print the compute device this machine would use (cuda / mps / cpu)."""
    from sip.device import detect_device

    typer.echo(detect_device())


if __name__ == "__main__":
    app()
