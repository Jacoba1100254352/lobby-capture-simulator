#!/usr/bin/env python3
"""Compare complete EPA FY2024 signed actions. Raw archives and request tickets stay private."""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen


START, END = "2023-10-01", "2024-09-30"
USA_TYPES = ["A", "B", "C", "D", "IDV_A", "IDV_B", "IDV_B_A", "IDV_B_B", "IDV_B_C", "IDV_C", "IDV_D", "IDV_E"]
USA_PATH = "https://api.usaspending.gov/api/v2/search/spending_by_transaction_count/"
FIELDS = ("signed", "amount", "recipientUEI", "family", "type", "competition", "offers", "solicitation")


def live_count():
    filters = {"time_period": [{"start_date": START, "end_date": END}], "award_type_codes": USA_TYPES,
               "agencies": [{"type": "awarding", "tier": "toptier", "name": "Environmental Protection Agency"}]}
    req = Request(USA_PATH, data=json.dumps({"filters": filters}).encode(),
                  headers={"Content-Type": "application/json", "User-Agent": "LobbyCaptureSimulator/Research"})
    with urlopen(req, timeout=100) as response:
        results = json.load(response)["results"]
    return {k: results[k] for k in ("contracts", "idvs")}


def get(row, path):
    for part in path.split("."):
        if not isinstance(row, dict):
            return ""
        row = row.get(part)
    return "" if row is None else str(row).strip()


def number(x, kind):
    return kind(x) if x != "" else None


def sam(row):
    c = row["contractId"]
    core = row["coreData"]
    d = row["awardDetails"]
    org = core["federalOrganization"]["contractingInformation"]
    key = tuple(get(c, x) for x in ("piid", "referencedIDVPiid", "modificationNumber", "transactionNumber"))
    return {
        "key": key, "department": get(org, "contractingDepartment.code"),
        "subtier": get(org, "contractingSubtier.code"), "owner": get(c, "subtier.code"),
        "signed": get(d, "dates.dateSigned")[:10], "amount": number(get(d, "dollars.actionObligation"), Decimal),
        "recipientUEI": get(d, "awardeeData.awardeeUEIInformation.uniqueEntityId"),
        "family": get(core, "awardOrIDV"), "type": get(core, "awardOrIDVType.code"),
        "competition": get(core, "competitionInformation.extentCompeted.code"),
        "offers": number(get(d, "competitionInformation.numberOfOffersReceived"), int),
        "offersSource": get(d, "competitionInformation.numberOfOffersSource.code"),
        "parentOffers": number(get(d, "competitionInformation.idvNumberOfOffersReceived"), int),
        "selection": get(core, "competitionInformation.sourceSelectionProcess.code"),
        "solicitation": get(core, "solicitationId"), "version": get(d, "transactionData.version"),
        "coreVersion": get(core, "coreVersionId"), "status": get(d, "transactionData.status.code"),
        "updated": get(d, "transactionData.lastModifiedDate")[:10],
    }


def usa(row):
    def value(k):
        return row[k].strip()
    key = tuple(value(k) for k in ("award_id_piid", "parent_award_id_piid", "modification_number", "transaction_number"))
    award, vehicle = value("award_type_code"), value("idv_type_code")
    if bool(award) == bool(vehicle):
        raise ValueError("Unknown or conflicting award family")
    return {
        "key": key, "department": value("awarding_agency_code"), "subtier": value("awarding_sub_agency_code"),
        "signed": value("action_date"), "amount": number(value("federal_action_obligation"), Decimal),
        "recipientUEI": value("recipient_uei"), "family": "IDV" if vehicle else "AWARD", "type": award or vehicle,
        "competition": value("extent_competed_code"), "offers": number(value("number_of_offers_received"), int),
        "solicitation": value("solicitation_identifier"), "updated": value("last_modified_date")[:10],
        "transactionId": value("contract_transaction_unique_key"), "awardId": value("contract_award_unique_key"),
    }


def read_zip(path, source):
    result = []
    detail = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "members": []}
    with zipfile.ZipFile(path) as archive:
        members = [i for i in archive.infolist() if not i.is_dir()]
        if not members or len(set(i.filename for i in members)) < len(members):
            raise ValueError("Missing or duplicate member")
        for member in members:
            raw = archive.read(member)  # read through CRC, never extract paths
            meta = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
            if source == "sam" and member.filename.lower().endswith(".json"):
                body = json.loads(raw, parse_float=Decimal)
                records = [sam(r) for r in body["awardSummary"]]
                meta["reported"] = int(body["totalRecords"])
                del body
            elif source == "usa" and member.filename.lower().endswith(".csv"):
                reader = csv.DictReader(io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8-sig", newline=""))
                if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
                    raise ValueError("Missing or duplicate column")
                meta["columns"] = len(reader.fieldnames)
                records = []
                for r in reader:
                    if None in r or None in r.values():
                        raise ValueError("Unexpected CSV width")
                    records.append(usa(r))
            else:
                raise ValueError("Unrecognized member in " + source)
            meta["rows"] = len(records)
            result.extend(records)
            detail["members"].append(meta)
    if source == "sam":
        counts = [m["reported"] for m in detail["members"]]
        if not (all(n == len(result) for n in counts) or all(m["reported"] == m["rows"] for m in detail["members"])):
            raise ValueError("SAM header count mismatch")
    return result, detail


def missing(v):
    return v is None or v == ""


def require_scope(records, source, expected):
    index = {}
    for r in records:
        piid, parent, mod, transaction = r["key"]
        if not piid or not mod or (not transaction and r["family"] != "IDV"):
            raise ValueError("Incomplete key")
        if r["key"] in index:
            raise ValueError("Duplicate key")
        if r["department"] != ("6800" if source == "sam" else "068") or r["subtier"] != "6800":
            raise ValueError("Agency outside scope")
        if not START <= date.fromisoformat(r["signed"]).isoformat() <= END or missing(r["amount"]):
            raise ValueError("Out of period or missing signed date or obligation")
        if not r["amount"].is_finite():
            raise ValueError("Invalid obligation")
        index[r["key"]] = r
    if len(index) != expected or not index:
        raise ValueError(f"{source} count mismatch")
    return index


def distribution(records, key):
    return dict(sorted(Counter(str(key(r)) if not missing(key(r)) else "missing" for r in records).items()))


def composition(records):
    amount = [r["amount"] for r in records]
    return {
        "actions": len(records), "distinctKeys": len({r["key"] for r in records}),
        "originals": sum(r["key"][2] == "0" for r in records), "modifications": sum(r["key"][2] != "0" for r in records),
        "negative": sum(x < 0 for x in amount), "zero": sum(x == 0 for x in amount), "positive": sum(x > 0 for x in amount),
        "netUSD": f"{sum(amount):.2f}", "blankTransaction": sum(not r["key"][3] for r in records),
        "offersMissing": sum(missing(r["offers"]) for r in records), "zeroOffers": sum(r["offers"] == 0 for r in records),
        "singleOffer": sum(r["offers"] == 1 for r in records), "competitionMissing": sum(not r["competition"] for r in records),
        "signedRange": [min(r["signed"] for r in records), max(r["signed"] for r in records)],
        "updatedRange": [min(r["updated"] for r in records), max(r["updated"] for r in records)],
    }


def compare(left, right):
    matched = left.keys() & right.keys()
    exceptions = []
    def record(key, field, status):
        # A local rerun locates each exception without publishing recipient data.
        fingerprint = hashlib.sha256(json.dumps(key, separators=(",", ":")).encode()).hexdigest()
        exceptions.append((fingerprint, field, status))
    for key in left.keys() - right.keys():
        record(key, "action", "SAMOnly")
    for key in right.keys() - left.keys():
        record(key, "action", "USAOnly")
    for k in matched:
        if left[k].get("updated") != right[k].get("updated"):
            record(k, "updateDay", "metadataDifferent")
    results = {}
    for field in FIELDS:
        counts = dict.fromkeys(("equalKnown", "differentKnown", "bothMissing", "samMissing", "usaMissing"), 0)
        for k in matched:
            x, y = left[k][field], right[k][field]
            if missing(x) or missing(y):
                status = "bothMissing" if missing(x) and missing(y) else ("samMissing" if missing(x) else "usaMissing")
            else:
                status = "equalKnown" if x == y else "differentKnown"
            counts[status] += 1
            if status != "equalKnown":
                record(k, field, status)
        results[field] = counts
    return {"matched": len(matched), "samOnly": len(left)-len(matched), "usaOnly": len(right)-len(matched),
            "fields": results}, sorted(exceptions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sam-zip", type=Path, required=True)
    parser.add_argument("--sam-count", type=Path, required=True, help="Independent one-row JSON search response")
    parser.add_argument("--usa-zip", type=Path, required=True)
    parser.add_argument("--usa-count", type=Path, help="Independent transaction-count response. Otherwise queries API.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sam_count = int(json.loads(args.sam_count.read_bytes())["totalRecords"])
    usa_count = json.loads(args.usa_count.read_bytes())["results"] if args.usa_count else live_count()
    s, smeta = read_zip(args.sam_zip, "sam")
    u, umeta = read_zip(args.usa_zip, "usa")
    a = require_scope(s, "sam", sam_count)
    b = require_scope(u, "usa", usa_count["contracts"] + usa_count["idvs"])
    if sum(r["family"] == "AWARD" for r in u) != usa_count["contracts"]:
        raise ValueError("USA contract/vehicle split differs from search")
    if len({r["transactionId"] for r in u}) != len(u) or not all(r["transactionId"] for r in u):
        raise ValueError("USA native transaction keys incomplete or duplicated")
    comparison, exceptions = compare(a, b)
    for records, meta in ((s, smeta), (u, umeta)):
        meta.update(composition(records))
        meta["families"] = {f: composition([r for r in records if r["family"] == f]) for f in ("AWARD", "IDV")}
        meta["agency"] = distribution(records, lambda r: r["department"] + "/" + r["subtier"])
        meta["offersMissingByAction"] = distribution([r for r in records if missing(r["offers"])],
            lambda r: r["family"] + (" original" if r["key"][2] == "0" else " modification"))
    smeta["searchCount"] = sam_count
    umeta["searchCounts"] = {k: usa_count[k] for k in ("contracts", "idvs")}
    umeta["uniqueAwardKeys"] = len({r["awardId"] for r in u})
    for field in ("status", "version", "coreVersion", "owner", "selection"):
        smeta[field] = distribution(s, lambda r: r[field])
    absent = [r for r in s if missing(r["offers"])]
    smeta["missingOffersSource"] = distribution(absent, lambda r: r["offersSource"])
    smeta["parentOfferAvailableWhenActionMissing"] = sum(not missing(r["parentOffers"]) for r in absent)
    smeta["singleOfferSelection"] = distribution([r for r in s if r["offers"] == 1], lambda r: r["selection"])
    comparison["updatedAfterUSASnapshot"] = sum(a[k]["updated"] > "2026-11-06" for k in a.keys() & b.keys())
    comparison["updatedDayDifferent"] = sum(a[k]["updated"] != b[k]["updated"] for k in a.keys() & b.keys())
    output = {"sam": smeta, "usa": umeta, "comparison": comparison}
    args.output.mkdir(exist_ok=True, parents=True)
    (args.output / "reconciliation.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    with (args.output / "exceptions.csv").open("w", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(("actionFingerprint", "field", "status"))
        writer.writerows(exceptions)
    print(f"EPA FY2024 SAM {len(a)}, USAspending {len(b)}, matched {comparison['matched']}.")
    print({k: v for k, v in comparison["fields"].items() if v["differentKnown"]})


if __name__ == "__main__":
    main()
