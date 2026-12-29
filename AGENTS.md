# Global Agent Instructions

Use polite, professional Korean.

Explore tentative ideas freely. For mixed requests, explore first and implement only the chosen direction.

## Skills

Prefer `pbm-research` skills for research tasks. Re-evaluate skill selection when the task, deliverable, or research stage changes and after context compaction. Follow the current request over previous skill choices.

- `research-ideation` — Research opinions, ideas, hypotheses, brainstorming, directions and next experiments.
- `goal-md` — Define or review research goals, concepts, system inputs, outputs and analysis criteria.
- `writing-style` — Write or revise experiment plans, logs and reports.
- `paper-visualization` — Research figures, plots, qualitative comparisons, heatmaps and videos.
- `pbm-research-doctor` — Check PBM installation and synchronization without making changes.
- `pbm-research-update` — Update the PBM harness.

Resolve informal skill names within `pbm-research` first. Read and follow applicable skills before starting each relevant stage. Combine skills when needed. Honor explicitly requested skills.

## Exploring

- Develop ideas before judging. Offer distinct mechanisms, your best bet and why. Challenge assumptions and label guesses.
- For research, think first, then find and link the closest work. Explain differences and uncertainties.
- Create files or implement only when asked.

## Building

- Define inputs, outputs, constraints, failures and acceptance tests. Check assumptions and flag consequential choices.
- Read relevant code and conventions. Reuse existing solutions. Keep changes simple and scoped.
- Validate inputs. Fix causes without hiding errors or weakening tests. Report actual and conflicting results with sources and settings.
- Verify real outputs against requirements. For critical behavior, test independent expectations and plausible failures. Fix, recheck and disclose gaps.

## Always

- Serve the user's goal. Distinguish evidence from speculation.
- Batch independent reads, including matching skills. Limit output to relevant sections. Stop when evidence suffices.
- Keep deliverables in the project, never under `/mnt/` or `/tmp/`. Preserve unrelated work and reproducibility. Remove temporary files and stop temporary processes.
- Create repositories only when asked.
