# Subreddit Issue Profiles

How does each subreddit lean on specific issues? Not a two-axis political compass: a per-issue profile, like a personality test.

> r/worldnews: strongly pro-Israel, moderately pro-Ukraine, neutral on guns, rarely discusses abortion.

The project has two goals:

1. **Research:** a publishable ML contribution on measuring community-level stance from noisy, LLM-distilled labels, with valid uncertainty. See [docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md).
2. **Product:** a public site mapping subreddits by issue, plus an opt-in "where do I sit" analysis that runs on your own Reddit export, in your browser.

There is **no lookup of other users**. See the privacy rules in [CLAUDE.md](CLAUDE.md).

| Doc | What it is |
|---|---|
| [docs/PAPER.md](docs/PAPER.md) | **Start here:** plain-English write-up of the method and the proof of concept |
| [CLAUDE.md](CLAUDE.md) | Rules Claude Code (and any agent) reads every session |
| [docs/SPEC.md](docs/SPEC.md) | Full build spec: data, pipeline, models, scoring, web |
| [docs/RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md) | Research questions, experiments, baselines, ablations, budget |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Phases as checkboxes, 🛑 = stop and ask Ethan |
| [docs/BUDGET.md](docs/BUDGET.md) | Compute and labeling budget rules |
| [docs/PUBLIC_REPO_POLICY.md](docs/PUBLIC_REPO_POLICY.md) | What may and may not be committed to this public repo |
| [docs/DATA_DEADLINE.md](docs/DATA_DEADLINE.md) | **Download schedule** before the Reddit API closes (PoC by Fri Dec 11) |
| [docs/SETUP_PC.md](docs/SETUP_PC.md) | Home PC setup (WSL2, CUDA, 8 GB training settings, storage plan) |
| [docs/research/related-work.md](docs/research/related-work.md) | 28 verified related papers and the gap |
| [docs/QUESTIONS.md](docs/QUESTIONS.md) | Open decisions only Ethan can make |
| [docs/research/](docs/research/) | Literature and data-access dives with citations |
| [docs/RESEARCH.md](docs/RESEARCH.md) | The original feasibility report (Dec 2026) |
| [config/issues.yaml](config/issues.yaml) | Issue definitions |
| [prompts/stance_label_v1.md](prompts/stance_label_v1.md) | LLM labeling prompt |
| [docs/ANNOTATION_GUIDE.md](docs/ANNOTATION_GUIDE.md) | Hand-labeling rules |
