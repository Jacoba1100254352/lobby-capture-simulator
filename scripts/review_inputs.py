"""Minimum columns for the offline experiment, with opaque labels in place of public names."""
import csv
from pathlib import Path

BASE = Path("data/snapshots/2024-env/normalized")
FINANCE = "source recipient issueDomain amount flowType traceability largeDonorShare disclosureLag"
COLUMNS = {
    "fec-campaign-finance": FINANCE,
    "public-financing": FINANCE,
    "dark-money": FINANCE,
    "lda-lobbying": "client registrant issueDomain amount disclosureLag coveredOfficialShare",
    "regulatory-dockets": "docketId issueDomain agency commentVolume genuineShare templateShare technicalClaimCredibility authenticationShare",
    "usaspending-awards": "awardId recipient agency subAgency amount issueDomain uei piid modificationNumber actionDate competitionType numberOfOffers priceOnlyAward exPostModification protestFiled exclusionFlag firewallCovered",
    "revolving-door": "person organization sector agency formerOfficialRole coolingOffMonths influenceShare confidence",
    "intermediaries": "organization subsection issueDomain revenue politicalSpend grantmaking donorDisclosure",
}
LABEL = set("source recipient client registrant awardId uei piid person organization".split())


def minimize(source: Path, target: Path):
    """Preserve row order, empty cells and grouping, without publishing the label map."""
    labels = {}
    target.mkdir(parents=True, exist_ok=False)
    counts = {}
    for stem, cols in COLUMNS.items():
        name = stem+".csv"
        fields = cols.split()
        with (source/name).open(encoding="utf-8-sig", newline="") as f, (target/name).open("w", newline="") as dst:
            reader = csv.DictReader(f)
            if not set(fields) <= set(reader.fieldnames):
                raise ValueError((name, set(fields)-set(reader.fieldnames)))
            writer = csv.DictWriter(dst, fields, lineterminator="\n", extrasaction="ignore")
            writer.writeheader()
            counts[name] = 0
            for row in reader:
                for field in sorted(LABEL.intersection(fields)):
                    if row[field].strip():
                        key = field, row[field].strip()
                        labels.setdefault(key, f"{field}-{len(labels)+1:05d}")
                        row[field] = labels[key]
                if "formerOfficialRole" in row and row["formerOfficialRole"].strip():
                    row["formerOfficialRole"] = "reported"
                writer.writerow(row)
                counts[name] += 1
    return counts



def minimize_alias_panel(source: Path, target: Path):
    path = Path("data/calibration/first-wave/substitution-estimation-panel.csv")
    (target/path).parent.mkdir(parents=True, exist_ok=True)
    fields = "canonicalActorId quarter includedInPrimary treated prePostClass sourceSystem".split()
    with (source/path).open(newline="") as f, (target/path).open("w", newline="") as out:
        writer = csv.DictWriter(out, fields, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        groups = {}
        for row in csv.DictReader(f):
            if row["includedInPrimary"] == "yes":
                row["canonicalActorId"] = groups.setdefault(row["canonicalActorId"], f"actor-{len(groups)+1:02d}")
                writer.writerow(row)
