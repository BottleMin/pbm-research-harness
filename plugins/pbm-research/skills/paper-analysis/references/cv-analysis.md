# CV/DL result analysis

## Purpose and roadmap

In the final answer, state the analysis objective and roadmap briefly. Lead with the most intuitive evidence at the requested granularity.

Open multi-step analyses with two short labeled lines (목적 and 로드맵 in Korean). Name the decision and baseline, then list the checks in order. Preserve agreed criteria and label proposals.

For sample requests, show the sample comparison first. Default to one compact table and a few sentences on decisive results and limitations. Skip repeated conclusions and unrequested follow-up plans.

## Make the difference easy to see

Choose the simplest view that answers the question. State what to notice beside the evidence. Prefer a compact inline table for paired numbers. For requested figures, align inputs, predictions and ground truth at the same crop and scale, or connect paired values across conditions.

- **One sample or a requested set.** Cover every requested ID. Trace the input or condition, target, prediction and visible error where available. For comparisons, match by stable ID and view, never row order. Show one row per sample with baseline → variant, signed change and practical consequence. Distinguish a score change from a changed decision. Flag missing or ambiguous matches and exclude them from paired estimates.
- **A population.** Show counts and rates at the agreed operating point. For part-level rates count each part once. Measure false alarms among normal parts and misses among defective parts. Check for changes in class or material mix. If showing examples, explain selection and include a counterexample when available. With totals alone, state which sample-level comparisons are impossible.

## Go deeper only when it changes the interpretation

- **Does a score track a factor?** Inspect paired observations, e.g. glare area vs defect score on normal parts. If plotting, show raw points by material. Use Spearman ρ with sample counts for monotonic association. Check within groups before interpreting a pooled trend. Constant inputs give undefined ρ. Flag sparse groups and limited overlap.
- **Do features shift?** For comparable embeddings from the same encoder and layer, fit PCA once on a stated reference set. Reuse preprocessing and axes across conditions. Label explained variance, connect matched samples and check whether class or material explains the apparent separation.

Neither correlation nor a 2D projection establishes cause. Reserve survival analysis for time to an event and transition matrices for changes between states.

Answer the original question. Separate observation from hypothesis. When explanations compete, give one discriminating check. For example, keep the part, camera, exposure and detector fixed and move only the light. A false alarm that follows the reflection supports glare. One anchored to the same surface mark favors local texture.
