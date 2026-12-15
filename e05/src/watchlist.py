"""LA Credit Files, Episode 05: The watch list
Reads e04/data/borrower_panel.json (built from the BDC filings in Episode 04) and writes e05/data/watchlist.json:
every performing loan position at Sep 30, 2026 that shows all three tells from Episode 04.
Usage (from repo root):  python3 e05/src/watchlist.py
"""
import json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PANEL = json.load(open(os.path.join(ROOT, "e04", "data", "borrower_panel.json")))
E4 = json.load(open(os.path.join(ROOT, "e04", "data", "summary.json")))
DATE = "2026-09-30"

LENDER = {"ARCC": "Ares Capital", "OBDC": "Blue Owl Capital Corp", "TCPC": "BlackRock TCP Capital",
          "OCSL": "Oaktree Specialty Lending", "KBDC": "Kayne Anderson BDC"}
SHORT = {"ARCC": "Ares", "OBDC": "Blue Owl", "TCPC": "BlackRock TCP", "OCSL": "Oaktree", "KBDC": "Kayne"}

# Display names (borrower as filed, shortened; "dba" names from the filings in brackets)
NAME = {
    "adonis": "Adonis Acquisition Holdings", "plaskolite ppc": "Plaskolite", "himalaya": "Himalaya TopCo (BCPE Hyperlink)",
    "hgh": "Horizon Services (HGH Purchaser)", "huskies gi insurity": "Insurity (Huskies Parent)", "symplr software": "Symplr Software",
    "bvi medical": "BVI Medical", "severin": "PowerSchool (Severin Acquisition)", "ati restoration": "ATI Restoration",
    "webpt": "WebPT", "inovalon": "Inovalon", "hs": "Help/Systems (HS Purchaser)", "jobandtalent": "Jobandtalent",
    "nmc skincare": "NMC Skincare", "mario": "Len the Plumber (Mario Midco)", "usic": "USIC Holdings",
    "tvg mgt upper": "TVG-MGT", "connect america com": "Connect America", "diligent": "Diligent",
    "shade store": "The Shade Store", "pdi ta": "PDI TA Holdings", "pdi ta peachtree": "PDI TA Holdings",
    "vertex service partners": "Vertex Service Partners", "phoenix finance": "Phoenix Finance", "sep eiger": "Beqom (SEP Eiger)",
    "coolsys": "CoolSys", "optimizely north america": "Optimizely", "allentown": "Allentown", "worldwide produce": "Worldwide Produce",
    "mountaineer merger": "Mountaineer Merger", "pinnacle mep": "Pinnacle MEP", "douglas": "Docupace (Douglas Holdings)",
    "reinstated s r l": "Netceed (Reinstated NewCo)", "integrate com": "Integrate.com", "gotham greens pbc": "Gotham Greens",
    "accuserve solutions": "Accuserve Solutions", "dfs": "DFS Holding", "fusion": "Finalsite (Fusion Holding)", "revalize": "Revalize",
}
# Borrowers whose business is software, from each company's own description of what it sells
SOFTWARE = {"huskies gi insurity", "symplr software", "severin", "webpt", "inovalon", "hs", "diligent", "phoenix finance",
            "sep eiger", "optimizely north america", "douglas", "integrate com", "fusion", "revalize"}
SAME = {"pdi ta peachtree": "pdi ta"}  # one borrower filed under two names


def tells(r):
    return int(r["mark"] < 98) + int(bool(r["pik"])) + int((r.get("debt_vs_cost") or 1) < 0.97)


def main():
    # Same start filter as Episode 04: performing (not on non-accrual), $1M+ of principal, marked 50 or higher
    cur = [r for r in PANEL if r["date"] == DATE and not r["na"] and (r.get("dpar") or 0) >= 1
           and r.get("mark") is not None and r["mark"] >= 50]
    tot = sum(r["dpar"] for r in cur)
    by_tells = []
    for k in range(4):
        g = [r for r in cur if tells(r) == k]
        by_tells.append({"tells": k, "n": len(g), "par": round(sum(r["dpar"] for r in g), 1)})
    hit = [r for r in cur if tells(r) == 3]
    hit.sort(key=lambda r: -r["dpar"])
    rows = []
    for r in hit:
        key = SAME.get(r["key"], r["key"])
        rows.append({"borrower": NAME[r["key"]], "key": key, "lender": r["bdc"], "lender_name": LENDER[r["bdc"]],
                     "principal": round(r["dpar"], 1), "fair_value": round(r["dfv"], 1), "cost": round(r["dcost"], 1),
                     "mark": round(r["mark"], 1), "pik_share": round((r["pik_par"] or 0) / r["dpar"], 3),
                     "fv_vs_cost": round(r["debt_vs_cost"] - 1, 3), "lien": r["lien"], "software": key in SOFTWARE})
    lenders = []
    for b in ["ARCC", "OBDC", "TCPC", "OCSL", "KBDC"]:
        book = sum(r["dpar"] for r in cur if r["bdc"] == b)
        w = [x for x in rows if x["lender"] == b]
        lenders.append({"lender": b, "name": LENDER[b], "short": SHORT[b], "n": len(w), "par": round(sum(x["principal"] for x in w), 1),
                        "book": round(book, 1), "share": round(sum(x["principal"] for x in w) / book, 3)})
    borrowers = collections.defaultdict(list)
    for x in rows:
        borrowers[x["key"]].append(x["lender"])
    shared = {NAME[k] if k in NAME else k: v for k, v in borrowers.items() if len(v) > 1}
    sw = [x for x in rows if x["software"]]
    sc3 = next(s for s in E4["score"] if s["tells"] == 3)
    out = {
        "date": DATE, "performing_positions": len(cur), "performing_principal": round(tot, 1),
        "below98_principal": round(sum(r["dpar"] for r in cur if r["mark"] < 98), 1),
        "by_tells": by_tells,
        "watch": {"positions": len(rows), "borrowers": len(borrowers), "principal": round(sum(x["principal"] for x in rows), 1),
                  "fair_value": round(sum(x["fair_value"] for x in rows), 1), "cost": round(sum(x["cost"] for x in rows), 1),
                  "first_lien": sum(x["lien"] == "1L" for x in rows),
                  "pik_share": round(sum(x["pik_share"] * x["principal"] for x in rows) / sum(x["principal"] for x in rows), 3)},
        "software": {"borrowers": len({x["key"] for x in sw}), "positions": len(sw), "principal": round(sum(x["principal"] for x in sw), 1)},
        "shared": shared, "lenders": lenders,
        "backtest": {"three_tells_n": sc3["n"], "three_tells_bad": sc3["bad"], "rate": sc3["rate"],
                     "expected_bad": round(len(rows) * sc3["rate"], 1),
                     "score": E4["score"]},
        "rows": rows,
    }
    # Slide 2: one real filing line, copied from Ares Capital's Sep 30, 2026 10-Q (SEC R page R5), $M
    out["example"] = {
        "borrower": "Insurity (Huskies Parent, Inc., GI Insurity Parent LLC and GI Insurity TopCo LP)", "lender": "Ares Capital",
        "line": "Senior subordinated loan",
        "source": "Ares Capital Form 10-Q, Sep 30, 2026, consolidated schedule of investments (SEC R page R5)",
        "dec_2025": {"principal": 133.9, "cost": 133.9, "fair_value": 121.8, "pik": 0.10},
        "sep_2026": {"principal": 144.2, "cost": 144.2, "fair_value": 115.3, "pik": 0.10},
        "first_lien_1_sep_2026": {"principal": 58.3, "cost": 58.3, "fair_value": 53.0, "coupon": 0.0997, "spread": 0.06, "pik": 0.005}}
    # Slide 4: principal by number of signs, cumulative
    out["funnel"] = {"performing": out["performing_principal"],
                     "one_plus": round(sum(x["par"] for x in by_tells if x["tells"] >= 1), 1),
                     "two_plus": round(sum(x["par"] for x in by_tells if x["tells"] >= 2), 1),
                     "three": by_tells[3]["par"]}
    # Slide 7: back test, positions with all three signs at the start, Ares vs the other four lenders
    pos = json.load(open(os.path.join(ROOT, "e04", "data", "positions.json")))
    kept = [x for x in pos if x["status"] not in ("exited", "restructured") and x["below98"] and x["pik"] and x["belowcost"]]
    grp = lambda f: {"n": sum(1 for x in kept if f(x)), "bad": sum(1 for x in kept if f(x) and x["status"] != "ok")}
    out["backtest"]["by_lender_group"] = {"ARCC": grp(lambda x: x["bdc"] == "ARCC"), "others": grp(lambda x: x["bdc"] != "ARCC")}
    os.makedirs(os.path.join(ROOT, "e05", "data"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "e05", "data", "watchlist.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("rows", "backtest")}, indent=1))
    print("expected bad", out["backtest"]["expected_bad"])


if __name__ == "__main__":
    main()
