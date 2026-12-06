"""Subreddit Issue Profiles (`sip`): per-issue stance profiles of subreddits.

Pipeline stages live in subpackages (ingest, universe, relevance, sample, annotate, label,
train, infer, aggregate, embed, validate, export) and are driven by the `sip` CLI in `sip.cli`.
See docs/SPEC.md §3 for what each stage does.
"""

__version__ = "0.0.1"
