# Learning Allocation: editorial revision 3

[Revision details and previous paper](EDITORIAL_REVISION_20261206.md)

**Yuhao Li · 6 December 2026 · Technical report / author-review draft**

[Paper PDF](output/pdf/learning-allocation-paper.pdf) · [One-page brief](output/pdf/learning-allocation-brief.pdf) · [Project page](https://HowardLiYH.github.io/learning-allocation/)

Restores the overarching question and three explicit research questions. The abstract states 408 reporting trajectories across 17 CLEAR configurations. The overview separates synthetic minibatch eligibility from actual CLEAR updates. The complete CLEAR tables, statistical conclusions, limitations and scientific evidence are unchanged. No new experiments were conducted.

The [original Stage 9B manuscript](../../research/adaptive_modular_gause_stage9b/MANUSCRIPT.md), PDF and build system remain unchanged. [Traceability](TRACEABILITY.md) retains the original tagged paragraphs; [the claim matrix](../../research/adaptive_modular_gause_stage9b/CLAIM_EVIDENCE.md) contains exact pinned scientific sources. This manuscript is a public technical report, not an accepted or externally peer-reviewed paper.

## Portable build

Requires Python 3.11+, Pandoc with citeproc, latexmk and XeLaTeX (TeX Live, including TeX Gyre fonts).

```sh
python3 tools/publication/build_manuscript.py
```

Run from the repository root. This command only builds documents. For a small, dependency-free inspection of the key saved summaries, use the [lightweight package](../../lightweight/README.md). Full experimental reproduction remains governed by the historical pinned environments.
