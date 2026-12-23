# Evaluation protocol

Fixed before opening the test CSV. The two tasks predict outcomes for **completed
flows** in a static benchmark. Neither target nor the partition ID can enter
the predictors. The 42 inputs include flow-ending counters and contextual
aggregates. The prepared files cannot establish whether every aggregate was
available causally, so the study makes no online or real-time detection claim.

1. Pin both files by SHA-256. Use only the 175,341 training rows for selection.
   Keep every occurrence, including contradictory labels. Assign exact input
   vectors to three stratified group folds (seed 42, stratify on attack category).
   Use identical splits across tasks. Check for class coverage and zero overlap.
2. Fit each transform on the training fold. Use median numeric imputation and
   standardization, modal categorical imputation, and one-hot encoding for the
   tree and Bernoulli naive Bayes. The latter thresholds numeric z-scores at 0.
   For histogram boosting, encode categories as IDs with native categorical
   splits. Unseen categories map to all-zero indicators or missing codes.
3. Compare a class-prior reference, Bernoulli naive Bayes, a decision tree
   (depth 14, minimum leaf 10), and histogram gradient boosting (60 iterations,
   no early stopping) with and without inverse-frequency class weights.
   Use argmax throughout, so a binary tie favors normal. No threshold search.
4. Select the highest unweighted mean of the three fold scores, binary attack
   F1 or multiclass macro-F1. Break exact ties in listed order. Report fold
   variation and class support. Also measure average precision (AP), area under
   the precision-recall curve by trapezoids, false positive rate and recall for
   binary detection. Report confusion counts and per-class scores on the holdout.
5. For each winner, permute each original column three times on a seeded,
   stratified sample of 5,000 first-fold validation rows. Report the mean and
   standard deviation of the drop in the selection score. This is exploratory.
   No feature is removed based on the results.
6. Freeze winners. Refit on all training data. Read the 82,332-row test file
   only at final evaluation. Exclude **every test row** whose 42-field vector
   occurs in training before scoring. Report exclusions, retained support and
   class counts. This estimand differs from full-partition benchmarks. Never
   tune on holdout results. Keep repeats within the retained test population.
7. Time pipeline fit and batch inference locally. For the final benchmark use
   one warm-up and the median of five probability predictions on the first
   4,096 eligible rows. Include preprocessing and exclude disk I/O. Limit
   native thread pools to four. Record batch size, latency and throughput.
