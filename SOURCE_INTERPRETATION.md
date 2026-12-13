# Audit extension candidates, before experiments

The paper establishes that preprocessing, subgroup granularity and metric choice can change ASR audit conclusions. Those findings and clinical comparisons belong to the authors; no local ASR performance or clinical claim has been measured.

Released weighting code computes per-segment rates only for string reference/hypothesis pairs, but its unweighted denominator is len(group_data). This condition could dilute the unweighted mean when invalid values occur. Actual upstream preprocessing may ensure every row is valid; inspecting this function alone does not establish an error in the published results. Paper explicitly treats service failures as empty strings, hence100%WER for nonempty references. Empty strings and missing records must not be conflated.

Released metric script casts transcript columns to string before missing checks, so a missingvalue may become literalnan. Again actual prepared data may contain no such values. No author-confirmedbug or resultcorrection claim.

Potential extension: a denominator-and-coverage receipt for ASR metric suites. Explicitly distinguish failedempty output, missinghypothesis, missingreference and zero-wordreference after normalization. Compare paired common-support ranking, per-service observed-only ranking and policy-explicit fail-as-empty ranking; show coverage and ranking sensitivity rather than inventing a single winner. Preserve original strings and each normalization trace. A conservative indeterminate result when support differs may be more useful than a leaderboard.

Need full remaining helper reading, precise cohort/estimand/controls/independentchecker and prospectivefreeze before outcomes. No new study yet. Original clinicalcohortreproduction is separate, requires sourcepermission/license review and has not been performed.

Complete helper reading confirms an existing policy: wer_calc replaces NumPy NaN with empty strings before WER, and emits NA for empty references. Any extension must retain that strong control. Full notebook orchestration and prepared data were not inspected; no published-result error is established.
