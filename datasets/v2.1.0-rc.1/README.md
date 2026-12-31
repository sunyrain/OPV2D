# OPV-DB v2.1.0-rc.1

[Download the seven data tables and validation files](OPV-DB_v2.1.0-rc.1_data.zip) · [PCBM corrections by ID](pcbm_v2_0_0_review.csv) · [Checksums](SHA256SUMS.txt)

This GitHub candidate contains 34,506 standard binary, 2,168 ternary and 1,241 indoor observations. The recomputed strict performance and strict molecular subsets contain 29,522 and 20,656 binary rows respectively. See the README in the ZIP for coverage, scope changes, citation guidance and limitations. The archived [Zenodo v2.0.0 files](https://doi.org/10.5281/zenodo.23951239) and historical website remain version-specific.

## Correction to v2.0.0

The two PC70BM and PC71BM acceptor SMILES identified in [issue #3](https://github.com/sunyrain/OPV2D/issues/3) were incorrect. Their formulas were C44H36O2 and C60H26O2. Do not use those structures for molecular analyses. They also occurred in the old strict molecular subset.

| v2.0.0 rows | Corrected | SMILES withheld | Outside current scope |
|---|---:|---:|---:|
| 6,344 reported records | 6,220 | 63 | 61 |
| 4,279 of those in the old strict molecular subset | 4,197 | 36 | 46 |
| 24 additional rows under other spellings | 24 | 0 | 0 |

The corrected representation is for phenyl-C71-butyric acid methyl ester (C82H14O2, InChIKey AZSFNTBGCTUQFX-UHFFFAOYSA-N). It records the material identity without attributing a particular experimental isomer mixture to a device. The rows outside scope were already absent before this correction. No device measurements were changed by the structure correction itself. This candidate includes separate scope and measurement updates since v2.0.0.

To check the reported counts, place the [original archive](../../docs/downloads/OPV-DB_v2.0.0_data.zip) and this candidate ZIP together. With Python 3 and RDKit installed, run the offline check from this directory.

```sh
python verify_pcbm.py OPV-DB_v2.0.0_data.zip OPV-DB_v2.1.0-rc.1_data.zip
```

The check compares identities, affected IDs, disposition and strict molecular membership between versions. For the application of the subset rules, see the files under `validation/` in the candidate.
