# Stage 1 report · UNSW-NB15 training partition

## Question and scope

Can the labeled partition support a fair comparison of intrusion detectors?
This audit identifies class imbalance, unusual values and potential overlap
between future development folds. It makes no claim about predictive accuracy.

We used the [pinned public copy and references](data.md) of the training
partition. UNSW describes a laboratory setting combining normal activity and
synthetic attack behavior. Frequencies here describe this benchmark only.
The final test partition was neither downloaded nor examined.

## Method

The loader reads UTF-8 CSV with optional BOM. It checks all 45 column names,
unique positive integer IDs, allowed targets, and the rule that `Normal`
corresponds exactly to `label = 0`. It rejects invalid, negative or infinite
numeric measurements. Empty feature fields remain available for counting.
No rows were removed, resampled, scaled or imputed.

The audit excludes `id`, `label` and `attack_cat` when comparing inputs.
For each of 39 numeric features it computes the non-missing count, mean,
sample standard deviation, minimum, quartiles and maximum. For `proto`,
`service` and `state` it counts distinct values and category frequencies.
Percentages use all 175,341 rows as the denominator.

## Findings

**Binary task.** The file contains 56,000 normal records (31.94%) and
119,341 attacks (68.06%). Attacks are the majority in this sample.

**Multiclass task.** Normal is the largest individual class. It occurs about
431 times as often as Worms. An overall accuracy score could conceal poor
performance on rare classes.

| Category | Records | Share (%) |
| --- | ---: | ---: |
| Normal | 56,000 | 31.9378 |
| Generic | 40,000 | 22.8127 |
| Exploits | 33,393 | 19.0446 |
| Fuzzers | 18,184 | 10.3706 |
| DoS | 12,264 | 6.9944 |
| Reconnaissance | 10,491 | 5.9832 |
| Analysis | 2,000 | 1.1406 |
| Backdoor | 1,746 | 0.9958 |
| Shellcode | 1,133 | 0.6462 |
| Worms | 130 | 0.0741 |

**Completeness and categorical values.** No feature cells were empty.
The service token `-` appears 94,168 times (53.71%). It was retained as a
category because an empty-field count alone cannot describe this pattern.
There are 133 protocol values, 13 services and 9 states.

**Numeric distributions.** The large gaps between means and medians suggest
right-skewed distributions. Median and quartiles help describe typical records
even when a small number of observations are very large.

| Feature | 25th percentile | Median | 75th percentile | Mean | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| `dur` | 0.000008 | 0.001582 | 0.668069 | 1.359389 | 59.999989 |
| `sbytes` | 114 | 430 | 1,418 | 8,844.84 | 12,965,233 |
| `dbytes` | 0 | 164 | 1,102 | 14,928.92 | 14,655,550 |

The maximum of `is_ftp_login` is 4. Check its encoding against source
documentation before considering any binary conversion.

## The main validation risk

Grouping by exact equality across all 42 candidate features gives **101,040
distinct vectors**. Subtracting this count from 175,341 leaves 74,301 rows
(42.38%) beyond the first occurrence of each vector. This is a count of
repeated inputs, regardless of the labels or record IDs.

| Target | Distinct vectors mapping to multiple target values |
| --- | ---: |
| Binary `label` | 229 |
| Multiclass `attack_cat` | 1,772 |

Two rows can each satisfy the label rules yet have identical measurements
and different outcomes. A deterministic classifier using only these features
must give those rows the same prediction. Removing all but the first row
would arbitrarily select one outcome and change the class frequencies.

A random row split could place identical inputs on both sides. For future
validation, keep equal vectors in one fold, inspect rare-class support in
each fold and assert zero shared vectors. This leaves potential correlations
between similar flows unresolved. Audit the availability of aggregate
features at prediction time before making any deployment claims.

## Reproduction and checks

The [commands in the README](../README.md#reproduce-the-analysis) were run
locally on Windows with Python 3.12.16, pandas 3.1.2 and pytest 9.2.0.
All 19 synthetic test cases passed. A separate pass with Python's CSV reader
confirmed the class totals, distinct input count and conflict counts using
the original field strings. Two EDA runs produced identical JSON bytes.

Training report SHA-256
`9fdb388c2cf144d05ed7827c13cdddcba7740e0a91ead714cc51ccb062f7705f`

The digest identifies this local output. Use the [input digest](data.md)
and locked environment to investigate any differences. See the
[contribution record](contributions.md) for the scope of AI assistance.
