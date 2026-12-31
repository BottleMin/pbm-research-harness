# Diagnosing CV/DL prediction errors

Start with what changed, where and by how much. Choose the simplest comparison that could separate plausible explanations. Stop when it answers the question.

- **Which conditions fail?** Compare counts and rates at the agreed operating point. For part-level false alarms count affected normal parts over all normal parts. For misses use defective parts. Keep repeated views grouped by part. Check whether the mix of materials, classes or scenes changed.
- **Where does the prediction change?** Match the same object and view across conditions. Compare input, ground truth and prediction at the same crop and scale. Include scores around the threshold and a counterexample when available. Explain how examples were selected.
- **Does a score track a factor?** Inspect paired observations, e.g. glare area vs defect score on normal parts. If plotting, show raw points by material. Use Spearman ρ with sample counts for monotonic association. Check within groups before interpreting a pooled trend. Constant inputs give undefined ρ. Flag sparse groups and limited overlap.
- **Do features shift?** For comparable embeddings from the same encoder and layer, fit PCA once on a stated reference set. Reuse preprocessing and axes across conditions. Label explained variance, connect matched samples and check whether class or material explains the apparent separation.

Use only the evidence available. With totals alone, report the gap and name the missing comparison. Neither correlation nor a 2D projection establishes cause. Reserve survival analysis for time to an event and transition matrices for changes between states.

Separate observation from hypothesis. Say when explanations remain tied and give one check that could change the conclusion. For example, if a detector flags a shiny patch on a normal part, keep the part, camera, exposure and model fixed and move only the light. A false alarm that follows the reflection supports glare. One anchored to the same surface mark favors local texture.
