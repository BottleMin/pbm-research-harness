---
name: paper-writing
description: Write, revise, translate or critically audit ML/CV research papers in English or Korean using a novelty-first professor writing guide. Use for 논문 작성, 교수님 스타일, 영문 교정, novelty, problem framing, abstract, introduction, contribution, related work, method, experiment discussion, captions, LaTeX and citation verification, especially anomaly detection and active inspection. Use pbm-research:paper-visualization for rendering plots.
---

# Paper Writing

Respond in the user's language. Write manuscript prose in the requested language or follow the source manuscript. Default to English for a new international paper and Korean for feedback. Preserve scientific meaning, notation, citation keys, and requested length. For copyediting, make local changes and flag substantive issues separately. For a rewrite, return polished prose first. Keep planning notes out of final manuscript text.

## Establish the contribution

1. Read the manuscript or supplied facts. For repo drafting, literature checks or submission formatting, follow [workflow](references/workflow.md). Treat the uploaded guide's examples as rhetorical patterns. Never borrow their project facts or results.
2. Remove the method name, backbone and module names mentally. Complete the statement “Given ___, prior work can ___ but holds ___ fixed or aggregates ___. This matters when ___ and ___ yield similar observations despite requiring different decisions. We change ___ so that ___.” Adapt the structure if no paired example is justified. If the distinction disappears, flag it and propose the narrowest defensible framing.
3. Select a primary novelty axis from signal, granularity, physical factor, decision condition or evaluation. Consider a narrower method or empirical contribution if supported. Follow [argument](references/argument.md) for missed signals, conflated outputs or missing conditions. A gain measures effectiveness. Establish originality through a comparison of definitions and evidence from the closest work. Do not infer priority.
4. Build a compact internal ledger. Map each gap to its mechanism, changed representation or decision, component, test, exact evidence location and scope. State untested mechanisms as hypotheses. Remove unsupported contribution bullets. For planning or critique show the ledger with pending tests. For prose-only requests return only the requested text.
5. Choose the relevant section guide below. Write from evidence. Do not delay drafting to request facts that can be omitted or marked as pending.

## Select the guide

- Title, abstract and introduction — [opening](references/opening.md). Give the prior capability, assumption, reproducible failure, reason, new perspective, mechanism and evaluation in that order when applicable. Compress moves to fit. Lead contributions with the observation or task change.
- Related work, formulation, method, experiments, limitations and conclusion — [body](references/body.md). Group prior art by assumptions. For each component explain its local problem, input/output, operation, rationale and downstream role. Report the table or figure, observation, exception and bounded interpretation. Retain negative results.
- Claims and English phrasing — [language](references/language.md), especially sections 13–14. Use “treats … as given” for fixed protocol conditions and “does not explicitly model” for absent explicit modeling. Use “fails to capture” only with supporting analysis. Choose define, reformulate, introduce, propose and estimate by function. Distinguish direct observations from associations, causal mechanisms and priority. Use [templates](references/templates.md) only as scaffolding. Avoid copied phrases when the evidence differs.
- Figures, captions and contributions — [figures](references/figures.md). Show what fails and how the new unit changes the comparison. Use parallel, independent bullets. Avoid padding to reach a fixed count.
- Active inspection or anomaly detection — [AD application](references/ad.md). Check for changes to the original study. Record known inputs, unknown defects, available actions, budget, selected outputs and evaluator access. Distinguish fixed-image analysis, offline replay and physical acquisition. A fixed lighting condition cannot support joint control. Keep downstream labels and scores out of selection only if the protocol does so. Report oracle use and unavailable actions. Never infer that a selector detects defects. Do not impose this setup on unrelated projects.
- Critique and revision — [pitfalls](references/pitfalls.md) and [revision](references/revision.md). Run seven passes for a full draft: problem alone, reason for failure, component mapping, evidence, expression, figures and claim scope. Align title, abstract, bullets and conclusion. For a single paragraph apply the relevant checks silently.

## Validate

For draft files run python3 -B scripts/audit_writing.py PATH from the skill directory. Pass --ad for active inspection. Review each line in context. This offline scan flags terms for review and cannot establish novelty, semantic consistency, citation validity or statistical support. Keep defensible strong claims. Never edit files in response to a keyword alone. Check every number, metric direction, baseline, split and uncertainty against the source. Distinguish percentage points from relative changes. In a review give precise changes and missing evidence. Do not add unrequested commentary to a final-only deliverable.
