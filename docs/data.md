# Obtaining the UNSW-NB15 partitions

## Preferred source

1. Visit the [UNSW research page](https://research.unsw.edu.au/projects/unsw-nb15-dataset)
   and follow its source files link. Review the current terms.
2. Select the prepared partition CSVs. The four full-corpus CSVs, packet captures,
   ground truth and feature dictionary have different purposes and layouts.
3. Create `data/raw/` in the repository and save the original file there without
   opening and resaving it in spreadsheet software. Keep the header and encoding.
4. Verify the filename, row count excluding the header and 45 columns. If a
   download has reversed split names, stop and check its provenance.

| File | Expected records per UNSW | Role |
| --- | ---: | --- |
| `UNSW_NB15_training-set.csv` | 175,341 | Development and training-only EDA |
| `UNSW_NB15_testing-set.csv` | 82,332 | Reserved for final evaluation |

Only the training file is needed for development. Keep the test file unopened until the
evaluation protocol is frozen. Never commit or redistribute raw records.

## Reproducing the training input

The UNSW landing page returned a maintenance notice during acquisition.
The local run used the [public mirror at revision 8ad6b19](https://huggingface.co/datasets/Mouwiya/UNSW-NB15/blob/8ad6b19373f143086a66f52b0d6035a6959d83a9/UNSW_NB15_training-set.csv).
[Download this training CSV](https://huggingface.co/datasets/Mouwiya/UNSW-NB15/resolve/8ad6b19373f143086a66f52b0d6035a6959d83a9/UNSW_NB15_training-set.csv)
to the path above to reproduce the same bytes. In PowerShell, check the file with

```powershell
Get-FileHash -Algorithm SHA256 data/raw/UNSW_NB15_training-set.csv
```

Expected mirror SHA-256

`bec7dd5ec88dc2a0ccc7a07879d338395ed7421750f675fd0339e07dfe0648fa`

This digest matches the mirror's published file pointer. It does not establish
byte identity with a separately obtained UNSW copy. Compare with the primary
source when available. A BOM or newline conversion can change the digest.
Record the origin and digest of any replacement and verify differences before use.

## Reproducing the final evaluation

The [paired mirror metadata](https://huggingface.co/Mouwiya/image-model/commit/fd6f3a3e408b24d6f2c1e50afa34af8ba9ecb06c)
lists the same training digest and a 15,380,800-byte holdout. Only the CSV
is used. No repository code, weights or other files are required.
[Download the test CSV](https://huggingface.co/Mouwiya/image-model/resolve/fd6f3a3e408b24d6f2c1e50afa34af8ba9ecb06c/UNSW_NB15_testing-set.csv)
to `data/raw/UNSW_NB15_testing-set.csv`. Expected SHA-256

`734fe6642edf758f7c94d7d9149426b49d202fe8e7bf0bef47392489c3c0a559`

The validation and evaluation commands check the file hashes before loading.
If you are developing a new model, keep this published benchmark separate
from the validation process. The published test scores are already known.

## Attribution and terms

[UNSW](https://research.unsw.edu.au/projects/unsw-nb15-dataset) permits free
academic research use. The authors retain copyright and require agreement for
commercial use. Cite both works for academic or public use.

1. Moustafa, N., and Slay, J. (2015). *UNSW-NB15: a comprehensive data set
   for network intrusion detection systems (UNSW-NB15 network data set).*
   Military Communications and Information Systems Conference (MilCIS), IEEE.
2. Moustafa, N., and Slay, J. (2016). *The evaluation of Network Anomaly
   Detection Systems: Statistical analysis of the UNSW-NB15 dataset and the
   comparison with the KDD99 dataset.* Information Security Journal:
   A Global Perspective.
