"""LA Credit Files, Episode 07: And the loan goes to... (the 2026 awards)
Picks the winners from the loan books of five BDCs and runs one new test: do the lender's own shares in a company
tell you anything about the loan above them?
Reads e04/data/borrower_panel.json, e04/data/positions.json and e03/data/shared_loans_q3_2026.json.
Writes e07/data/awards.json: every number on the slides.
Usage (from repo root):  python3 e07/src/awards.py
"""
import json, os, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "e06", "src"))
from carol import A, POS, LENDERS, D24, S25, D25, S26, WINDOWS, performing, signs, outcome  # same rules as Episodes 04 to 06

DATES = [D24, S25, D25, S26]
bad = lambda p: p["status"] in ("nonaccrual", "markdown10")
held = [p for p in POS if p["status"] not in ("exited", "restructured")]


def path(bdc, key):
    return [None if (r := A.get((bdc, key, d))) is None or r["mark"] is None else round(r["mark"], 2) for d in DATES]


def main():
    now = [r for r in A.values() if r["date"] == S26 and performing(r)]
    house = {"n": len(now), "healthy": sum(r["mark"] >= 98 for r in now), "slipping": sum(95 <= r["mark"] < 98 for r in now),
             "trouble": sum(r["mark"] < 95 for r in now), "principal_bn": round(sum(r["dpar"] for r in now) / 1000, 1),
             "below98": {d: sum(1 for r in A.values() if r["date"] == d and performing(r) and r["mark"] < 98) for d in (D24, D25, S26)}}

    # best comeback: loans that started 2026 below 95 and were back at 98 or more by Sep 30, 2026
    back = []
    for (b, k, d), x in A.items():
        if d == D25 and performing(x) and x["mark"] < 95:
            y = A.get((b, k, S26))
            if outcome(x, y) == "back":
                back.append({"borrower": x["names"][0], "lender": b, "start": round(x["mark"], 2), "end": round(y["mark"], 2), "gain": round(y["mark"] - x["mark"], 1),
                             "principal_start": round(x["dpar"], 1), "principal_end": round(y["dpar"], 1), "path": path(b, k)})
    back.sort(key=lambda r: -r["gain"])
    lo = [(outcome(x, A.get((b, k, d1)))) for d0, d1 in WINDOWS for (b, k, d), x in A.items() if d == d0 and performing(x) and x["mark"] < 95]
    lo = [o for o in lo if o != "gone"]

    # best poker face: priced 98 or more on Dec 31, 2025, gone bad by Sep 30, 2026
    poker = [{"borrower": p["borrower"], "lender": p["bdc"], "start": round(p["mark0"], 2), "end": round(p["mark1"], 2), "stopped_paying": p["status"] == "nonaccrual",
              "principal": p["par0"], "signs": int(p["below98"]) + int(p["pik"]) + int(p["belowcost"])} for p in held if p["window"] == "2026" and bad(p) and p["mark0"] >= 98]
    poker.sort(key=lambda r: r["end"] - r["start"])
    falls = sorted((p for p in held if p["window"] == "2026" and p["mark1"] is not None), key=lambda p: p["mark1"] - p["mark0"])

    # longest tab: OTG Management (Oaktree Specialty Lending): a loan whose interest is all added to the loan
    otg = [A[("OCSL", "otg", d)] if ("OCSL", "otg", d) in A else next(r for (b, k, q), r in A.items() if b == "OCSL" and q == d and "OTG" in r["names"][0]) for d in DATES]
    tab = {"dates": DATES, "principal": [round(r["dpar"], 3) for r in otg], "price": [round(r["mark"], 1) for r in otg], "shares_value": [round(r["efv"], 3) for r in otg],
           "shares_cost": round(otg[-1]["ecost"], 2), "pik_principal": [round(r["pik_par"], 3) for r in otg]}
    r = next(r for (b, k, q), r in A.items() if b == "ARCC" and q == S26 and "OTG" in r["names"][0])
    tab["second_lien"] = {"lender": "ARCC", "principal": round(r["dpar"], 1), "value": round(r["dfv"], 1), "price": round(r["mark"], 1), "non_accrual": r["na"]}

    # best supporting role: how the lender's own shares were doing at the start, and what the loan did next
    G = collections.OrderedDict((g, {"n": 0, "bad": 0, "n98": 0, "bad98": 0}) for g in ("at_least_cost", "half_to_cost", "under_half"))
    for d0, d1 in WINDOWS:
        P = {(p["bdc"], p["borrower"]): p for p in held if p["window"] == d1[:4]}
        for (b, k, d), x in A.items():
            if d != d0 or not performing(x) or x["ecost"] < 1: continue
            p = P.get((b, x["names"][0]))
            if p is None: continue
            q = x["efv"] / x["ecost"]; g = G["at_least_cost" if q >= 1 else "half_to_cost" if q >= .5 else "under_half"]
            g["n"] += 1; g["bad"] += bad(p)
            if x["mark"] >= 98: g["n98"] += 1; g["bad98"] += bad(p)
    for g in G.values(): g["rate"] = round(g["bad"] / g["n"], 4)

    # best drama: two companies that sell to bakeries
    bake = json.load(open(os.path.join(ROOT, "e03", "data", "shared_loans_q3_2026.json")))
    bk = next(l for l in bake["loans"] if "balrog" in l["name"].lower() and l["lien"] == "2L")
    find = lambda b, s: next(k for (bb, k, d) in A if bb == b and s in k)
    drama = {"decopac": {"lender": "ARCC", "path": path("ARCC", find("ARCC", "decopac")), "principal": round(A[("ARCC", find("ARCC", "decopac"), S26)]["dpar"], 1)},
             "bakemark": {"lender": "OBDC", "path": path("OBDC", find("OBDC", "balrog")), "principal": round(A[("OBDC", find("OBDC", "balrog"), S26)]["dpar"], 1)},
             "critics": {k: round(v, 2) for k, v in bk["marks"].items()}}

    # audience award: six real loans, five performing and one on non-accrual (the trap)
    def loan(b, s):
        r = next(r for (bb, k, d), r in A.items() if bb == b and d == S26 and any(s in n for n in r["names"]))
        return {"borrower": r["names"][0], "lender": b, "principal": round(r["dpar"], 1), "price": round(r["mark"], 1), "non_accrual": r["na"]}
    vote = {"A": loan("ARCC", "Reddy Ice"), "B": loan("OBDC", "Bazooka"), "C": loan("ARCC", "Chess.com"), "D": loan("ARCC", "Jones Fish"), "E": loan("OBDC", "Wedgewood"), "F": loan("KBDC", "SCORE")}

    # blooper reel: the typo found on Dec 29, 2026 (see e04/src/build_table.py)
    k = sum(bad(p) for p in held)
    out = {"dates": DATES, "house": house, "comeback": {"nominees": back[:6], "below95": {"n": len(lo), "back": lo.count("back")}},
           "poker": poker, "longest_falls": [{"borrower": p["borrower"], "start": round(p["mark0"], 1), "end": round(p["mark1"], 1)} for p in falls[:5]],
           "tab": tab, "supporting": G, "drama": drama, "vote": vote,
           "blooper": {"filing": "Kayne Anderson BDC, Form 10-Q, Sep 30, 2026, SEC R page R7", "borrower": "Alcami Corporation", "line": "First lien senior secured delayed draw loan, 9.41%, due 12/21/2029",
                       "principal": 6439000, "cost": 6439000, "fair_value_tag": 6439, "went_bad": [81, k], "below98_today": [231, house["below98"][S26]]}}
    json.dump(out, open(os.path.join(ROOT, "e07", "data", "awards.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
