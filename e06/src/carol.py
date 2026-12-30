"""LA Credit Files, Episode 06: A credit carol
Past, present and yet to come for five BDC loan books, plus one question the series had not asked:
how often does a loan that slips below 98 recover?
Reads e04/data/borrower_panel.json and e04/data/positions.json (built from the filings in Episode 04).
Writes e06/data/carol.json: every number on the slides.
Usage (from repo root):  python3 e06/src/carol.py
"""
import json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load = lambda *p: json.load(open(os.path.join(ROOT, *p)))
PANEL = load("e04", "data", "borrower_panel.json")
POS = load("e04", "data", "positions.json")
A = {(r["bdc"], r["key"], r["date"]): r for r in PANEL}
LENDERS = ["ARCC", "OBDC", "TCPC", "OCSL", "KBDC"]
D24, S25, D25, S26 = "2024-12-31", "2025-09-30", "2025-12-31", "2026-09-30"
WINDOWS = [(D24, S25), (D25, S26)]

# Display names for the loans that came back (borrower as filed, shortened)
NAME = {"physician partners": "Physician Partners", "laboratories": "Laboratories Bidco", "spanx": "Spanx",
        "aero operating": "Aero Operating", "ten x": "Ten-X", "notorious": "Beauty Industry Group",
        "novipax l l c": "Novipax", "pelican products": "Pelican Products", "selectquote": "SelectQuote",
        "lj perimeter": "LJ Perimeter", "3 step sports": "3 Step Sports", "beacon wellness brands": "Beacon Wellness Brands",
        "phoenix operating": "Phoenix Operating"}


def signs(r):
    return int(r["mark"] < 98) + int(bool(r["pik"])) + int((r.get("debt_vs_cost") or 1) < 0.97)


def performing(r):
    """Same start filter as Episodes 04 and 05"""
    return r["bdc"] in LENDERS and r["dpar"] >= 1 and r["mark"] is not None and not r["na"] and r["mark"] >= 50


def outcome(x, y):
    """Where a loan that started below 98 ended up. 'bad' is the Episode 04 rule, unchanged."""
    if y is None: return "gone"
    drop = y["mark"] - x["mark"] if y["mark"] is not None else None
    if y["na"]: return "bad"
    if y["dpar"] < 1 and y["ecost"] > x["ecost"] + 0.5: return "gone"      # loan swapped for equity
    if drop is not None and drop <= -10: return "bad"
    if y["dpar"] < 1: return "gone"
    return "back" if y["mark"] >= 98 else "still"


def cohort(d0, d1):
    out = []
    for (b, k, d), x in A.items():
        if d == d0 and performing(x) and x["mark"] < 98:
            y = A.get((b, k, d1)); out.append((outcome(x, y), b, k, x, y))
    return out


def count(rows):
    c = collections.Counter(r[0] for r in rows)
    return {"n": len(rows), **{s: c[s] for s in ("back", "still", "bad", "gone")}}


def main():
    # ---------------------------------------------------------------- past: the Dec 2024 class, 21 months on
    past = cohort(D24, S26)
    P = count(past)
    P["principal"] = round(sum(r[3]["dpar"] for r in past), 1)
    P["principal_by_outcome"] = {s: round(sum(r[3]["dpar"] for r in past if r[0] == s), 1) for s in ("back", "still", "bad", "gone")}
    # relapse: loans back above 98 by Sep 2025, looked at again at Sep 2026
    first = [r for r in cohort(D24, S25) if r[0] == "back"]
    rel = collections.Counter()
    for _, b, k, x, y in first:
        z = A.get((b, k, S26))
        if z is None or (z["dpar"] < 1 and not z["na"]): rel["left"] += 1
        elif z["na"] or z["mark"] < 98: rel["slipped"] += 1
        else: rel["healthy"] += 1
    P["relapse"] = {"back_by_sep25": len(first), **rel}

    # ---------------------------------------------------------------- present: every performing loan, by signs
    now = [r for r in PANEL if r["date"] == S26 and performing(r)]
    present = {"n": len(now), "principal": round(sum(r["dpar"] for r in now), 1),
               "by_signs": [sum(signs(r) == s for r in now) for s in range(4)],
               "by_price": {"healthy": sum(r["mark"] >= 98 for r in now), "slipping": sum(95 <= r["mark"] < 98 for r in now), "trouble": sum(r["mark"] < 95 for r in now)},
               "below98": {}}
    for d in (D24, D25, S26):
        g = [r for r in PANEL if r["date"] == d and performing(r) and r["mark"] < 98]
        present["below98"][d] = {"n": len(g), "principal": round(sum(r["dpar"] for r in g), 1)}

    # ---------------------------------------------------------------- the odds: both nine-month windows together
    pool = cohort(*WINDOWS[0]) + cohort(*WINDOWS[1])
    hi = [r for r in pool if r[3]["mark"] >= 95]; lo = [r for r in pool if r[3]["mark"] < 95]
    def held(rows):
        c = count([r for r in rows if r[0] != "gone"])
        return {**c, "back_rate": c["back"] / c["n"], "bad_rate": c["bad"] / c["n"]}
    odds = {"all": count(pool), "held": held(pool), "from95to98": held(hi), "below95": held(lo),
            "all_from95to98": count(hi), "all_below95": count(lo),
            "by_window": {w[1]: {"from95to98": held([r for r in cohort(*w) if r[3]["mark"] >= 95]),
                                 "below95": held([r for r in cohort(*w) if r[3]["mark"] < 95])} for w in WINDOWS},
            "below95_cash": held([r for r in lo if not r[3]["pik"]]), "below95_pik": held([r for r in lo if r[3]["pik"]])}
    # check against Episode 04: same loans, same number that went bad
    e4 = [p for p in POS if p["below98"] and p["status"] not in ("exited", "restructured")]
    assert len(e4) == odds["held"]["n"] and sum(p["status"] != "ok" for p in e4) == odds["held"]["bad"], "does not tie to Episode 04"

    # ---------------------------------------------------------------- the loans that came back from below 95
    saved = []
    for o, b, k, x, y in lo:
        if o != "back": continue
        saved.append({"borrower": NAME.get(k, x["names"][0]), "filed_as": x["names"][0], "lender": b, "from": x["date"], "to": y["date"],
                      "mark0": round(x["mark"], 1), "mark1": round(y["mark"], 1), "principal0": round(x["dpar"], 1), "principal1": round(y["dpar"], 1),
                      "equity_cost0": round(x["ecost"], 1), "equity_cost1": round(y["ecost"], 1), "signs0": signs(x), "signs1": signs(y),
                      "restructured": bool(y["ecost"] > x["ecost"] + 0.1 * x["dcost"] or y["dpar"] < 0.5 * x["dpar"])})
    saved.sort(key=lambda r: r["mark0"])

    # ---------------------------------------------------------------- yet to come: today's loans below 98, at the past rates
    t_hi = [r for r in now if 95 <= r["mark"] < 98]; t_lo = [r for r in now if r["mark"] < 95]
    f = lambda s: len(t_hi) * odds["all_from95to98"][s] / odds["all_from95to98"]["n"] + len(t_lo) * odds["all_below95"][s] / odds["all_below95"]["n"]
    call = {"n": len(t_hi) + len(t_lo), "from95to98": len(t_hi), "below95": len(t_lo),
            "expected": {s: round(f(s), 1) for s in ("back", "still", "bad", "gone")}, "by": "2027-06-30"}

    out = {"dates": [D24, S25, D25, S26], "past": P, "present": present, "odds": odds, "saved": saved, "call": call,
           "dickens": {"source": "Charles Dickens, A Christmas Carol (1843), Stave Four. Public domain, Project Gutenberg eBook 46",
                       "text": ["when I tried to see him and obtain a week's delay; and what I thought was a mere excuse to avoid me; turns out to have been quite true. He was not only very ill, but dying, then.",
                                "To whom will our debt be transferred?",
                                "I don't know. But before that time we shall be ready with the money; and even though we were not, it would be a bad fortune indeed to find so merciless a creditor in his successor."]}}
    json.dump(out, open(os.path.join(ROOT, "e06", "data", "carol.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "dickens"}, indent=1))


if __name__ == "__main__":
    main()
