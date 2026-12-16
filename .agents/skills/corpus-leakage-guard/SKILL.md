---
name: corpus-leakage-guard
description: Check grouped validation folds for text-corpus leakage by detecting split groups, duplicate samples, and mismatches against a feature manifest. Use when implementing, reviewing, or documenting grouped corpus cross-validation.
---

# Corpus leakage guard

Use the feature manifest as the reference for sample and group identities. In this project the feature manifest is `results/collated_stylometry/features_matrix.csv`. Group human samples by original work and AI samples by shared prompt. Run from the repository root.

## Workflow

1. Identify the task, evaluation output, model, and group key. For authorship use `doc_id`. For AI attribution and human/AI use `group_id`.
2. Run the checker with the matching task and reference manifest.

```sh
python .agents/skills/corpus-leakage-guard/scripts/check_folds.py \
  results/collated_human_ai/model_predictions.csv \
  --manifest results/collated_stylometry/features_matrix.csv \
  --task human-ai
```

3. Save the command, input identifiers, JSON result, and exit code. Exit 0 means the supplied held-out assignments passed. Exit 1 means a validation check failed. Resolve failures at the splitting or export step and rerun.
4. Test the failure path with a temporary copy. Move one sample from a group containing multiple samples to another fold. Leave the other samples and the reference manifest intact. Run the same checker and verify that it names the split group. Keep the temporary data out of the official results.

## Scope

The script expects a complete out-of-fold prediction table for one selected model, where each sample appears once in a five-fold run. For a fold, the checker interprets its holdout rows as test and the complement as train. Match the saved assignments to the fitting code when validating actual training behavior. Review fitted preprocessing and near-duplicate texts separately. Any additional grouping rule, such as linking source works to related prompts, requires a manifest that encodes that rule.
