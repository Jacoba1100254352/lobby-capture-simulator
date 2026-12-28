#!/usr/bin/env python3
"""Audit complete, rendered Regulation & Governance manuscripts and supporting information."""
import argparse
from paper_word_counts import abstract_and_keywords, rendered, record

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--named-only", action="store_true", help="Check before compiling the anonymous package")
    args = parser.parse_args()
    results = rendered(complete=not args.named_only)
    for k, row in results.items():
        print(f"{k} inclusive {row['inclusive']} (layout {row['layout']}, linear {row['linear']})")
        if not k.startswith("supplement") and not 8000 <= row["inclusive"] <= 11000:
            raise SystemExit("Manuscript outside the project range of 8,000 to 11,000 words.")
    if not abstract_and_keywords():
        raise SystemExit("Wrapper, keyword or abstract mismatch.")
    if not args.named_only:
        record(results)
        combined = sum(row["inclusive"] for k, row in results.items() if k.endswith("-anonymous"))
        print(f"Anonymous article plus separately supplied supporting information: {combined}")
