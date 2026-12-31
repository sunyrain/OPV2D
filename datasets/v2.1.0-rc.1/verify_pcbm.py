"""Verify OPV-DB issue #3 against the archived v2.0.0 and GitHub candidate ZIPs."""

import csv
import hashlib
import io
import sys
from collections import Counter
from functools import lru_cache
from zipfile import ZipFile
from rdkit import Chem
from rdkit.Chem.rdMolDescriptors import CalcMolFormula

KEY = "AZSFNTBGCTUQFX-UHFFFAOYSA-N"
FIELDS = ("voc", "jsc", "ff", "pce")


def check(condition, error):
    if not condition:
        raise ValueError(error)


def table(archive, file):
    with archive.open(file) as fh:
        return list(csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8-sig", newline="")))


def keyed(archive, file):
    rows = table(archive, file)
    data = {r["id"]: r for r in rows}
    check(len(data) == len(rows), "Duplicate IDs in " + file)
    return data


@lru_cache(None)
def graph(s):
    mol = Chem.MolFromSmiles(s)
    check(mol is not None, "Unparseable SMILES")
    return Chem.MolToSmiles(mol, isomericSmiles=True)


@lru_cache(None)
def properties(s):
    mol = Chem.MolFromSmiles(s)
    check(mol is not None, "Unparseable SMILES")
    return CalcMolFormula(mol), Chem.MolToInchiKey(mol)


def verify(old_path, current_path):
    with ZipFile(old_path) as old, ZipFile(current_path) as current:
        base = keyed(old, "data/binary.csv")
        revised = keyed(current, "data/binary.csv")
        old_strict = keyed(old, "data/binary_strict_molecular.csv")
        strict = keyed(current, "data/binary_strict_molecular.csv")
        review = keyed(current, "validation/pcbm_v2_0_0_review.csv")
        check(len(base) == 32778 and len(old_strict) == 19299, "Wrong baseline")
        bad = {graph(base[i]["acceptor_smiles"]) for i in ("70843", "71188")}
        affected = {
            i
            for i, r in base.items()
            if r["acceptor_smiles"] and graph(r["acceptor_smiles"]) in bad
        }
        check(affected == set(review), "Review ID mismatch")
        labels = {"PC70BM": "C44H36O2", "PC71BM": "C60H26O2"}
        original = {i for i in affected if base[i]["acceptor_canonical"] in labels}
        check(
            Counter(base[i]["acceptor_canonical"] for i in original)
            == {"PC70BM": 1224, "PC71BM": 5120},
            "Old label counts",
        )
        check(
            len(original & old_strict.keys()) == 4279 and len(affected - original) == 24,
            "Old strict membership or additional labels",
        )
        check(len(revised) == 34506 and len(strict) == 20656, "Wrong candidate")
        check(
            all(
                revised[i] == r and r["donor_smiles"] and r["acceptor_smiles"]
                for i, r in strict.items()
            ),
            "Strict row mismatch",
        )
        for i, info in review.items():
            row = base[i]
            formula, _ = properties(row["acceptor_smiles"])
            check(info["v2_formula"] == formula and info["doi"] == row["doi"], i)
            if i in original:
                check(formula == labels[row["acceptor_canonical"]], i)
            check(info["group"] == ("issue_3" if i in original else "additional_label"), i)
            check(int(info["v2_strict_molecular"]) == (i in old_strict), i)
            check(int(info["current_strict_molecular"]) == (i in strict), i)
            if i not in revised:
                check(info["outcome"] == "outside_current_scope", i)
                continue
            new = revised[i]
            check(row["doi_norm"] == new["doi_norm"], i)
            changed = "|".join(k for k in FIELDS if row[k] != new[k])
            check(changed == info["measurement_fields_changed"], i)
            if not new["acceptor_smiles"]:
                check(info["outcome"] == "withheld" and i not in strict, i)
                continue
            check(
                info["outcome"] == "corrected"
                and properties(new["acceptor_smiles"]) == ("C82H14O2", KEY),
                i,
            )
        for i in [*range(70843, 70849), *range(71188, 71193)]:
            check(review[str(i)]["outcome"] == "corrected", str(i))
        for r in revised.values():
            check(not r["acceptor_smiles"] or graph(r["acceptor_smiles"]) not in bad, r["id"])
        for r in table(current, "data/materials_reference.csv"):
            check(not r["smiles"] or graph(r["smiles"]) not in bad, r["name"])
        counts = Counter(review[i]["outcome"] for i in original)
        check(
            counts == {"corrected": 6220, "withheld": 63, "outside_current_scope": 61}, "Outcomes"
        )
        print("Issue #3", dict(counts))
        print(
            "Previously strict",
            dict(Counter(review[i]["outcome"] for i in original & old_strict.keys())),
        )
        print("Additional spellings", len(affected - original))
        print(
            "Verified review CSV SHA-256",
            hashlib.sha256(current.read("validation/pcbm_v2_0_0_review.csv")).hexdigest(),
        )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python verify_pcbm.py OLD.zip CANDIDATE.zip")
    verify(*sys.argv[1:])
