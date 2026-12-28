"""Prospective design in docs/research/switching-design.md. No fitted parameters."""
import csv

PRIMARY = "moderate60_a0"
FAMILIES = (("low", 20), ("low", 35), ("moderate", 45), ("moderate", 60), ("strong", 90))
FIELDS = "cell,regime,mix,evasion,adaptive,response,finance,fee,detection,cutoff,trigger,procurement,stream,weight".split(",")


def design():
    cells = []
    def add(prefix, regime="moderate", evasion=60, adaptive=0, mix="standard", responses=("off", "full", "route"),
            finance="open", fee=0, detection=0, cutoff=.48, trigger=.31, procurement="ZERO", stream="indexed", weight=1):
        for response in responses:
            share = weight if response in ("full", "score") else 0
            row = (prefix + "_" + response, regime, mix, evasion/100, adaptive, response, finance, fee,
                   detection, cutoff, trigger, procurement, stream, share)
            cells.append(dict(zip(FIELDS, row, strict=True)))
    for family, level in FAMILIES:
        for a in range(2):
            add(f"{family}{level}_a{a}", family, level, a, "heavy" if family == "strong" else "standard",
                ("off", "full", "route", "score", "placebo"))
    for a in range(2):
        add(f"equal_a{a}", adaptive=a, finance="fixed")
        add(f"sequential_a{a}", adaptive=a, stream="sequential")
    for family in ("low", "strong"):
        add(family + "60_a0", family)
    add("heavy", mix="heavy")
    for fee in (25, 50):
        add("fee" + str(fee), fee=fee/100)
    for shift, name in ((-.20, "lower"), (.20, "higher")):
        add("detection_" + name, detection=shift)
    for threshold in (42, 54):
        add("cut" + str(threshold), cutoff=threshold/100)
    for trigger in (15, 55):
        add("trigger" + str(trigger), trigger=trigger/100)
    for assumption in ("OBSERVED", "LOWER", "UPPER", "LEGACY"):
        add("bridge_" + assumption.lower(), procurement=assumption)
    for share in (25, 50, 75):
        add("dose" + str(share), responses=("full",), weight=share/100)
    assert len(set(c["cell"] for c in cells)) == len(cells)
    return cells


def save(path):
    with path.open("w", newline="") as target:
        writer = csv.DictWriter(target, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(design())
