"""The `sip` command line. One subcommand per pipeline stage (docs/SPEC.md §3).

Stages that aren't built yet print which ROADMAP phase they belong to and exit with
code 2, so scripts (and `make reproduce-small`) can tell "not built" from "failed".

Keep this file thin: parse options here, do the work in the stage's own module.
"""

from __future__ import annotations

from pathlib import Path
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
    raw_dir: Annotated[Path, typer.Option(help="Where RC_YYYY-MM*.zst dumps live.")] = Path("data/raw"),
    out_dir: Annotated[Path, typer.Option(help="Parquet output root.")] = Path("data/parquet"),
    runs_dir: Annotated[Path, typer.Option(help="Run manifests.")] = Path("data/derived/_runs"),
    input_files: Annotated[
        list[Path] | None, typer.Option("--input", help="Explicit dump file(s); skips discovery.")
    ] = None,
    subreddits: Annotated[
        Path | None, typer.Option(help="File with one subreddit per line to keep (default: all).")
    ] = None,
    bots: Annotated[Path, typer.Option(help="Bot account list.")] = Path("config/bots.txt"),
    batch_rows: Annotated[int, typer.Option(help="Rows per Parquet part.")] = 500_000,
) -> None:
    """Step 1: stream zst NDJSON dumps → Parquet partitioned by month, with hashed authors.

    Needs SIP_AUTHOR_SALT (environment or .env). Raw usernames never reach the output.
    """
    from sip.ingest.bots import load_bot_list
    from sip.ingest.pipeline import discover_files, ingest_files, parse_months
    from sip.settings import MissingSalt, author_salt_bytes

    try:
        hmac_key = author_salt_bytes()
    except MissingSalt as e:
        typer.echo(f"sip ingest: {e}", err=True)
        raise typer.Exit(code=1) from e

    if input_files:
        paths = list(input_files)
    elif months:
        paths = discover_files(raw_dir, parse_months(months))
    else:
        typer.echo("sip ingest: give --months or --input", err=True)
        raise typer.Exit(code=1)
    if not paths:
        typer.echo(f"sip ingest: no RC_*.zst files for {months!r} under {raw_dir}", err=True)
        raise typer.Exit(code=1)

    keep = None
    if subreddits is not None:
        lines = subreddits.read_text(encoding="utf-8").splitlines()
        keep = frozenset(s.strip().lower().removeprefix("r/") for s in lines if s.strip())

    stats = ingest_files(
        paths,
        out_dir,
        hmac_key,
        bot_list=load_bot_list(bots),
        subreddits=keep,
        batch_rows=batch_rows,
        runs_dir=runs_dir,
    )
    typer.echo(
        f"ingested {stats.written:,} rows from {stats.files} file(s) into {out_dir}/comments "
        f"(duplicates {stats.duplicates}, bad lines {stats.bad_lines}, filtered {stats.filtered_out}, "
        f"bots {stats.bots}, deleted authors {stats.deleted_authors}, removed {stats.removed}, "
        f"repetitive authors {stats.repetitive_authors})"
    )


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
    labeler: Annotated[str, typer.Option(help="Role in issues.yaml: primary, cheap, reference.")] = "primary",
    n: Annotated[int, typer.Option(help="Number of comments to label (for --estimate).")] = 1000,
    purpose: Annotated[str, typer.Option(help="Sample purpose, recorded in the estimate.")] = "llm_train",
    budget_config: Annotated[Path, typer.Option(help="Budget caps file.")] = Path("config/budget.yaml"),
    issues_config: Annotated[Path, typer.Option(help="Issues + labeler prices.")] = Path(
        "config/issues.yaml"
    ),
) -> None:
    """Step 5: LLM annotation. Every paid run goes through the budget guard.

    --estimate prints the cost and an estimate id, then stops. --run needs --approve <id>.
    """
    from sip.budget import BudgetError, BudgetGuard, estimate_label_cost, load_budget_config
    from sip.label.pricing import load_labeler

    if estimate == run:
        typer.echo("choose exactly one of --estimate or --run", err=True)
        raise typer.Exit(code=1)

    cfg = load_budget_config(budget_config)
    guard = BudgetGuard(cfg)

    if estimate:
        model, prices = load_labeler(issues_config, labeler)
        est = estimate_label_cost(
            job=f"label:{purpose}:{labeler}",
            model=model,
            prices=prices,
            n_items=n,
            tokens=cfg.token_assumptions,
            margin=cfg.estimate.margin,
        )
        guard.save_estimate(est)
        room = guard.headroom()
        fits = est.upper_usd <= room.binding
        typer.echo(
            f"Estimate {est.estimate_id}\n"
            f"  job {est.job}, model {est.model}, {est.n_items:,} comments\n"
            f"  expected (cache works):  ${est.expected_usd:,.2f}\n"
            f"  worst case (no cache):   ${est.worst_case_usd:,.2f}\n"
            f"  upper (+{cfg.estimate.margin:.0%}), checked:   ${est.upper_usd:,.2f}\n"
            f"  room: per run ${room.per_run:,.2f} | month ${room.month_left:,.2f} "
            f"| total ${room.total_left:,.2f}\n"
            f"  {'within caps' if fits else 'OVER A CAP: --run will refuse this estimate'}\n"
            f"🛑 Stop here. Only after Ethan says yes: sip label --run --approve {est.estimate_id}"
        )
        return

    try:
        est = guard.check(approve)
    except BudgetError as e:
        typer.echo(f"refused: {e}", err=True)
        raise typer.Exit(code=1) from e
    # The approval is valid, but the paid runner doesn't exist yet. Don't mark it used.
    typer.echo(
        f"{est.estimate_id} is approved and within caps, but the labeling runner isn't built yet "
        "(docs/ROADMAP.md Phase 3). Nothing was spent.",
        err=True,
    )
    raise typer.Exit(code=NOT_BUILT_EXIT)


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
