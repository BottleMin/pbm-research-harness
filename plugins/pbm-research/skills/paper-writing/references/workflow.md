# Research and submission workflow

Adapted from [Orchestra Research, ml-paper-writing 1.2.0](https://github.com/Orchestra-Research/AI-Research-SKILLs/tree/main/20-ml-paper-writing/ml-paper-writing), source Git blob 2090941c1d1e6b619e5ab32147741546c8dbdb09. Retain the MIT notice in LICENSE.txt. The writing rules use selected portions of the supplied AD guide (2026-08-16), a synthesis of five coauthored works. Apply these as group-level writing conventions. Reserve author-specific conclusions for documented edits. Promote future patterns after evidence from at least three papers.

## Reconstruct the study

Read the latest user-approved draft, problem specification, protocol, code and actual tables or logs. Identify conflicts between intended and executed experiments. Prefer executed settings for factual reporting. Keep a list of unknowns. Separate proposed work, implemented behavior, measured outcomes and hypotheses. Draft useful sections even when only a subset is supported. Ask about a decision only when it changes the scientific claim materially.

Build one central contribution around what changes, why that distinction matters and what evidence supports it. Compare the nearest prior work under the same information, action set, budget and evaluation. Narrow the novelty if that work already covers part of the idea. If only prose is provided, revise locally without claiming a literature search.

## Verify references

Preserve existing citation keys. For new or challenged claims, inspect primary papers and supplements and map each citation to the actual statement. Check authors, title, venue, year and identifier against the publisher, DOI registry or preprint record. Obtain BibTeX from a verified record. Prefer proceedings over duplicate preprints. A metadata match alone cannot establish what an experiment showed. Never turn unverified references into plausible citations. Leave [CITATION NEEDED] in working notes or a LaTeX comment and report unresolved items to the writer. Do not send unpublished text or private results to search engines.

## Prepare LaTeX

Use an existing project template or obtain the official template for the requested year and track. Verify current anonymization, page budget, supplementary rules and camera-ready changes from the official venue before claiming compliance. Keep class files, author macros, citations, labels, equations and cross-references intact. Use a working copy when changing templates. Compile the unedited baseline first. Follow the project's build instructions or use latexmk -pdf -interaction=nonstopmode -halt-on-error on its actual entry point. Check missing references, bibliography, overflow, legibility, author anonymity and page count. Report any checks that could not run. Do not submit or upload a manuscript.

## Review

Check technical correctness, reproducibility, clarity, significance and originality separately. Cite the manuscript location and explain the smallest repair. Separate questions answerable from existing evidence from those requiring a new experiment. Keep revisions within the requested scope.
