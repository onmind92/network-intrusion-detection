# Detecting intrusions in previously unseen UNSW-NB15 flow vectors

## Abstract

We compared five fixed classifiers for two supervised tasks on the UNSW-NB15
benchmark. A training audit found that 42.38% of rows repeated an earlier
feature vector. We therefore kept equal vectors in the same validation fold
and excluded 8,541 matching rows from the final test population. Among 73,791
remaining records, gradient boosting detected 37,707 of 38,263 attacks but
raised 9,513 false alarms. Class-weighted boosting achieved a ten-class macro-F1
of 0.5325. The errors were concentrated in particular classes, especially
normal flows predicted as Fuzzers. This benchmark provides limited evidence
for use outside the laboratory.

## Research questions

1. How do a frequency baseline, a statistical classifier and tree-based methods
   compare when exact feature vectors cannot cross the validation boundary?
2. Does inverse-frequency weighting improve attack F1 and macro-F1 equally?
3. Which measurements affect validation predictions most, and where do the
   selected models fail on new inputs?

## Data and method

UNSW-NB15 mixes laboratory-generated attack behavior with normal traffic
[1, 2]. The [input manifest](data.md) specifies download locations, file
hashes and use conditions. The [training audit](stage-1.md) found 101,040
distinct predictor vectors in 175,341 records. In 229 groups the binary label
varied, and in 1,772 groups the category varied. We preserved all training rows.
An arbitrary single label per vector would discard contradictory observations.

We treated each record as a completed flow. The 42 predictors exclude both
targets and the identifier. Binary positives have `label = 1`. The ten-class
task includes Normal. Grouping used exact equality before transformation.
Each of three stratified validation folds contained 58,447 rows and all ten
classes. Each pipeline learned its imputation, scaling and categorical encoding
from its own training fold. See the [fixed protocol](protocol.md) for all
settings. There was no search over thresholds or hyperparameters.

The prior baseline predicts the most frequent class. Bernoulli naive Bayes
models binary indicators under conditional independence. A single decision
tree can represent interactions. Histogram gradient boosting combines successive
trees, with an optional inverse-frequency weight for each class. Differences
also reflect model-specific encoding. The two boosting runs isolate the
weighting choice more directly than comparisons across model families.

## Validation results

Values are unweighted fold means with population standard deviations. Variation
over three folds does not constitute a confidence interval. Attack F1 is the
harmonic mean of attack precision and recall. Macro-F1 gives each class equal
weight, so a rare class affects the selection criterion as much as Normal.

| Candidate | Binary attack F1 | Binary false positive rate | Ten-class macro-F1 | Ten-class accuracy |
| --- | ---: | ---: | ---: | ---: |
| Class prior | 0.8100 ± 0.0000 | 1.0000 | 0.0484 ± 0.0000 | 0.3194 |
| Bernoulli naive Bayes | 0.7811 ± 0.0019 | 0.0829 | 0.3126 ± 0.0010 | 0.6401 |
| Decision tree | 0.9609 ± 0.0009 | 0.1015 | 0.5870 ± 0.0034 | **0.8139** |
| Histogram boosting | **0.9647 ± 0.0003** | 0.0987 | 0.4963 ± 0.0030 | 0.7843 |
| Weighted histogram boosting | 0.9577 ± 0.0001 | **0.0466** | **0.6110 ± 0.0080** | 0.7685 |

The binary prior labels everything an attack. Its high attack F1 despite a
100% false positive rate illustrates why a single score is inadequate.
Weighting reduced binary false positives but also reduced attack recall from
0.9750 to 0.9389. For ten classes, weighting raised macro-F1 by 0.1147 while
lowering accuracy by 0.0157. The decision tree would have won under an
accuracy objective. We kept the original selection criteria.

## Final evaluation

The [frozen selection](../results/validation.json) preceded final scoring.
We removed test rows with any exact training match, using predictors alone.
Of 82,332 test records, 8,541 (10.37%) matched, including 1,472 normal and
7,069 attack records. Exclusion varied by class, from zero of 44 Worms to
2,004 of 4,089 DoS records. The remaining set measures performance on unseen
vectors within this benchmark. Direct comparisons with full-test scores would
mix different populations. Repeats within the retained test set still count.

### Binary detection

| Actual class | Predicted normal | Predicted attack |
| --- | ---: | ---: |
| Normal | 26,015 | 9,513 |
| Attack | 556 | 37,707 |

Attack precision was **0.7985**, recall **0.9855**, F1 **0.8822** and accuracy
**0.8635**. Binary macro-F1 was 0.8600. Average precision and trapezoidal
PR-AUC both rounded to 0.9874.
These summarize ranking over thresholds. The fixed decision rule still
flagged 26.78% of normal flows. The validation false positive rate was 9.87%.
In a setting with fewer attacks, false alarms could dominate analyst workload.
The test result did not trigger any threshold adjustments.

### Ten-class classification

Weighted boosting reached **0.5325 macro-F1** and **0.7072 accuracy**.

| Category | Precision | Recall | F1 | Support |
| --- | ---: | ---: | ---: | ---: |
| Analysis | 0.0449 | 0.2391 | 0.0756 | 552 |
| Backdoor | 0.1265 | 0.6045 | 0.2093 | 579 |
| DoS | 0.3784 | 0.3372 | 0.3566 | 2,085 |
| Exploits | 0.8194 | 0.6991 | 0.7545 | 9,330 |
| Fuzzers | 0.2596 | 0.7078 | 0.3799 | 5,801 |
| Generic | 0.9969 | 0.9702 | 0.9834 | 17,149 |
| Normal | 0.9931 | 0.5981 | 0.7466 | 35,528 |
| Reconnaissance | 0.7970 | 0.8893 | 0.8406 | 2,358 |
| Shellcode | 0.2119 | 0.9644 | 0.3475 | 365 |
| Worms | 0.5143 | 0.8182 | 0.6316 | 44 |

Of 35,528 normal flows, 11,345 were labeled Fuzzers. This accounts for much
of the low precision for Fuzzers. Shellcode achieved high recall but only
0.2119 precision. Worms recall rests on just 36 correct classifications
out of 44. One additional error would move recall by about 2.27 percentage
points. The [aggregate output](../results/holdout.json) contains the full
confusion matrices, with actual classes in rows.

## Interpretation

We independently shuffled each original column three times in a stratified
5,000-row sample from the first validation fold. The following values show
mean score decreases and standard deviations across shuffles.

| Rank | Binary feature | Attack F1 drop | Ten-class feature | Macro-F1 drop |
| ---: | --- | ---: | --- | ---: |
| 1 | `sttl` | 0.2475 ± 0.0038 | `service` | 0.1856 ± 0.0213 |
| 2 | `dbytes` | 0.0098 ± 0.0009 | `sttl` | 0.1827 ± 0.0111 |
| 3 | `ct_srv_dst` | 0.0087 ± 0.0014 | `sbytes` | 0.1663 ± 0.0022 |

The binary winner relies heavily on source time-to-live. A plausible
explanation is that it captures aspects of the laboratory topology.
This hypothesis requires independent traffic data to test. Correlated
variables may substitute for each other, and shuffling can create unrealistic
combinations. These values describe model dependence, not causal effects.

## Computational cost

Measured on Windows, Intel Core i5-1334U, Python 3.12.16 and scikit-learn
1.10.0. Native thread pools were limited to four. Fit time covers a single
full training run. Inference reports median wall time over five 4,096-row
batches after warm-up, including preprocessing. Workload and hardware affect
these measurements. Batch throughput does not establish per-flow latency.

| Selected model | Fit (s) | Batch (ms) | Rows/s |
| --- | ---: | ---: | ---: |
| Binary boosting | 4.58 | 46.12 | 88,819 |
| Ten-class weighted boosting | 18.93 | 110.82 | 36,962 |

## Limitations and conclusion

Exact matching cannot rule out related sessions, near-duplicates or temporal
dependence. The prepared files lack enough provenance to verify the causal
availability of every contextual counter. The primary server was unavailable
during acquisition, so identity with an independent UNSW download remains
unverified. The study also does not estimate how much a random split would
inflate scores. That would require a separate controlled comparison.

The strongest binary detector retained high recall at a substantial false
alarm cost. Class weighting was useful for ten-class macro-F1 and harmful to
binary F1 under the specified decision rule. The next research priorities are
independent validation across capture environments and an alert-budget
criterion selected on fresh development folds. No production deployment is
supported by these measurements.

## References and disclosure

1. N. Moustafa and J. Slay (2015). *UNSW-NB15: a comprehensive data set for
   network intrusion detection systems (UNSW-NB15 network data set).* MilCIS, IEEE.
2. N. Moustafa and J. Slay (2016). *The evaluation of Network Anomaly Detection
   Systems: Statistical analysis of the UNSW-NB15 dataset and the comparison
   with the KDD99 dataset.* Information Security Journal: A Global Perspective.

[UNSW dataset page](https://research.unsw.edu.au/projects/unsw-nb15-dataset) ·
[AI assistance and author contributions](contributions.md) ·
[Reproduction instructions](../README.md#reproduce-the-experiments)
