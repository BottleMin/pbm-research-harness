# CV, AI and robotics result analysis

## Choose the comparison that answers the question

Start from the observed behavior. Pick the simplest evidence that distinguishes explanations and stop when it answers the question. State what to notice beside it.

- **Where did vision fail?** Align the same scene and view. Compare input, reference, prediction and ground truth at the same crop and scale. Locate the error before attributing it to glare, reconstruction or detection.
- **What changed the model's behavior?** Compare outputs on identical inputs. Check a single-factor ablation when available. If several stages changed, attribute the difference only to the full system.
- **When did a robot diverge?** Match task and starting state. Align trajectories by task phase in a common coordinate frame. Find the first discrepancy between target, command and actual motion. Connect it to task success or failure.
- **Which conditions matter?** Compare counts and rates or plot one ordered factor against performance. Keep the agreed unit and denominator (normal parts for false alarms, defective parts for misses). Group repeated frames by part or episode. Check for changes in case mix.

Cover every requested sample. Match stable IDs and conditions, never row order. Show baseline → variant, signed change and practical consequence. Explain decision changes using each model's threshold. Flag uncalibrated scores. Exclude missing or ambiguous pairs and explain why. Totals cannot identify individual failures. Explain example selection and include a counterexample when available.

## Optional follow-up

- For monotonic relationships, inspect raw points by condition before adding Spearman ρ. Check for pooled trends that disappear within groups. Constant inputs give undefined ρ.
- For feature shifts, use comparable embeddings from the same encoder and layer. Fit PCA once on a named reference set, reuse preprocessing and axes, label explained variance and connect matched samples.

Neither correlation nor a 2D projection establishes cause. Reserve survival analysis for time to an event and transition matrices for changes between states.

Preserve agreed criteria and label proposals. Separate observation from hypothesis. When explanations compete, give one discriminating check. For glare, move only the light and check whether the error follows the reflection or stays on the same surface mark.

## Final answer

In the final answer, state the analysis objective and roadmap briefly. Lead with the most intuitive evidence at the requested granularity.

For multi-step results, use this compact format unless the user requests otherwise.

- **목적** — one line naming the decision and baseline.
- **로드맵** — one line of ordered comparisons.
- Use at most one table when useful. For sample requests, give each ID a row. Mark unmatched records without change arrows.
- In up to four sentences, give the verdict, key aggregate, decisive exception and material limitations. Stop without extra sections or unrequested follow-up plans.
