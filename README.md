# LA Credit Files

A weekly, data-first look at the credit managers of Los Angeles, built only from public SEC filings.
Each episode ships as a LinkedIn carousel plus the data and code behind it, so every number can be checked.

By Prateek Shendre. Over four years in structured credit risk and analytics at TCW in downtown LA. New episode every Tuesday on [LinkedIn](https://www.linkedin.com/in/prateek-shendre).

## Start here

Short on time? Three files show how this works:

- **The latest finding:** [Episode 06, A credit carol](e06/out/LA_Credit_Files_E06.pdf). Loans that slip below 98 recover about as often as they go bad, and 95 is the line that separates them.
- **The early-warning test behind it:** [`e04/src/analysis.py`](e04/src/analysis.py). Three signs, two nine-month windows, 1,540 positions, including the idea that failed and the loans it missed.
- **The open calls:** by June 30, 2027, about 12 of the 41 loans in Episode 05 go bad, and of 231 loans marked below 98, about 43 recover and 42 go bad. Both get graded in public.

This is a personal project built only from public filings. Corrections are welcome: open an issue.

## Episodes

| # | Title | Data | Status |
|---|-------|------|--------|
| 01 | LA runs more credit than you think | SEC Form ADV (registered adviser roster, Nov 2026) | Published Nov 17, 2026 |
| 02 | Inside Ares Capital's loan book | ARCC Form 10-Q, Sep 30, 2026 | Published Nov 24, 2026 |
| 03 | Same loan, different price | Schedules of investments of 6 BDCs, Sep 30, 2026 | Published Dec 1, 2026 |
| 04 | The mark moves last | Schedules of investments of 5 BDCs, Dec 2024 to Sep 2026 | Published Dec 8, 2026 |
| 05 | The watch list | Schedules of investments of 5 BDCs, Sep 30, 2026 | Published Dec 15, 2026 |
| 06 | A credit carol | Schedules of investments of 5 BDCs, Dec 2024 to Sep 2026 | Published Dec 22, 2026 |

## Episode 06 at a glance

The question: when a private loan slips below 98, does it ever come back?

- **Past.** 165 loans at five BDCs were marked below 98 on Dec 31, 2024. By Sep 30, 2026: 33 were back at 98 or better, 42 were still below, 35 had gone bad and 55 had left the books (repaid, sold or swapped for equity).
- **Recovery does not always stick.** 35 loans had recovered by Sep 30, 2025. A year later 14 were still healthy, 10 had left the books and 11 had slipped below 98 again (one of them on non-accrual).
- **Present.** 935 performing loans at Sep 30, 2026; 637 show no warning sign and 41 show all three. Loans marked below 98 went from 172 to 231 during 2026.
- **The 95 line.** Over two nine-month windows, loans marked 95 to 98 came back 39% of the time (52 of 132) and went bad 14%. Loans below 95 came back 8% of the time (12 of 150) and went bad 29%. The gap shows up in both windows (44% vs 6%, then 34% vs 9%). All together: 64 came back, 61 went bad.
- **The 12 that came back from below 95** are named on slide 6. One of them, Spanx, came back because it was restructured: Oaktree's $18.2M loan became a $4.2M loan plus shares.
- **The call.** Of the 231 loans below 98 today, about 43 recover and about 42 go bad by June 30, 2027. This applies past rates by starting mark (95 to 98, below 95), counting loans that left the books. It is a base rate, not a forecast for any company.

Limits: the 95 line was found in this data, not set in advance. A loan at 97.9 needs far less to cross 98 than a loan at 80, so some of the gap is distance. Loans that left the books are not counted as recoveries even though some were repaid in full.

Data: `e06/data/carol.json` (every number on the slides). Build: `python3 e06/src/carol.py && python3 e06/build.py`. The passage on slide 2 is from Charles Dickens, A Christmas Carol (1843), Stave Four.

**Known issue, found Dec 22, 2026.** The lien label in `e04/data/borrower_panel.json` and `e05/data/watchlist.json` tags Ares Capital's "second lien senior secured" loans as first lien (29 Ares borrowers had one at Sep 30, 2026). No slide or headline number uses the label, except the same-loan disagreement test in Episode 04 that did not work anyway. The rule is fixed in `e04/src/borrowers.py`; the data files will be rebuilt with the Dec 31, 2026 filings.

## Episode 05 at a glance

The question: which loans on the books today show all three signs from Episode 04?

- Same five BDCs (Ares Capital, Blue Owl Capital Corp, BlackRock TCP Capital, Oaktree Specialty Lending, Kayne Anderson BDC), Sep 30, 2026. **935** performing loan positions, **$36.3B** of debt principal.
- **41** positions (**38** companies, **$2.5B**) show all three signs: marked below 98, some interest paid in kind, fair value 3%+ below amortized cost. The full list is in `e05/data/watchlist.json` and on slides 5 and 6.
- 14 of the 38 companies sell software ($853M, 34% of the list). PowerSchool, Optimizely and PDI TA are flagged at two lenders each.
- Ares Capital holds 22 of the 41 ($2.0B, 10% of its performing book), BlackRock TCP 20.7% of a much smaller book. In the back test, Ares loans with all three signs went bad 6 of 35 times, the other four lenders 13 of 30.
- **The call:** about 12 of the 41 go bad (non-accrual or marked down 10+ points) by June 30, 2027. Graded in public when those 10-Qs are filed.

Slide 2 shows one real line from Ares Capital's 10-Q (Insurity's subordinated loan: 10% PIK, principal up from $133.9M to $144.2M in nine months while fair value fell from $121.8M to $115.3M). From this episode on, the carousels use the LA Credit Files page logo (`brand/logo.png`), IBM Plex and the page's navy and gold.

Data: `e05/data/watchlist.json`. Build: `python3 e05/src/watchlist.py && python3 e05/build.py` (reads `e04/data/borrower_panel.json`; same rules as Episode 04, no new tuning).

## Episode 04 at a glance

The question: which private loans go bad, and what do the filings show nine months before?

- Five BDCs, three managed from LA (Ares Capital, Oaktree Specialty Lending, BlackRock TCP Capital), plus Blue Owl Capital Corp and Kayne Anderson BDC.
- Two nine-month windows: Dec 31, 2024 to Sep 30, 2025, and Dec 31, 2025 to Sep 30, 2026. **1,540** loan positions (one lender, one borrower) that were performing at the start and still held at the end.
- **81** went bad: **40** put on non-accrual and **41** marked down 10+ points.
- **The mark moves last.** 38 of the 81 were marked 95 or higher nine months before; 49 of 81 were at 90 or higher.
- **Tell 1, the 98 line.** Loans marked 98+ went bad 1.6% of the time (20 of 1,258). Below 98: 21.6% (61 of 282). Loans at 95 to 98 failed about as often as loans at 90 to 95 (14% vs 15%).
- **Tell 2, PIK.** 13.6% of PIK payers went bad vs 3.7% of cash payers. Among loans marked 98+: 5.7% vs 1.1%.
- **Tell 3, below cost.** Fair value 3%+ below amortized cost: 26.6% went bad vs 2.6% for the rest.
- **Count the tells.** 0 tells: 1.1%. 1: 7.6%. 2: 24.4%. 3: 29.2%. 85% of the loans that went bad had at least one tell; 25% of the healthy ones did. Each tell held in both years.
- **What it missed.** 12 of 81 had no tell; five were software loans marked 98 to 101 at the start of 2026.
- **Today.** Performing loans marked below 98 across the five: $6.7B (17% of principal) at Dec 31, 2025, $10.1B (28%) at Sep 30, 2026.
- **One idea that failed.** Lenders disagreeing on a loan's mark (Episode 03) did not predict trouble: 2 of 30.

Data: `e04/data/summary.json` (every number in the carousel), `e04/data/positions.json` (each position with its start mark, tells and outcome), `e04/data/borrower_panel.json` (one row per lender, borrower and date), `e04/data/sources.json` (filings used). Build: `python3 e04/build.py`.

## Method (Episode 04)

- Source: the SEC's XBRL rendering (R pages) of each filing's schedule of investments, listed in `e04/data/sources.json`. Each 10-Q carries the prior Dec 31 schedule, so one filing gives both ends of a window. Oaktree's fiscal year ends Sep 30, so its Dec 31 schedules come from its first-quarter 10-Qs.
- Unit: one lender and one borrower (names normalized by rule). Debt instruments are summed; mark = fair value / principal x 100 on lines with principal. Equity, funds and joint ventures (Ivy Hill, SDLP and similar) are excluded from the marks.
- Tells, measured at the start of each window: mark below 98; any debt line with a PIK rate above zero (or "PIK" in its description); debt fair value at least 3% below amortized cost.
- Went bad: any debt line on non-accrual at the end (from each filing's footnotes), or the mark down 10+ points. Positions repaid, sold or restructured into equity during the window are left out, so results describe loans that stayed. Start filter: not on non-accrual, $1M+ of principal, marked 50 or higher.
- Charts only: one non-accrual position (Ideal Image, Blue Owl) reports no principal at the end, so its end point on slides 1 and 5 is drawn at fair value / cost. Slide 3's example (BVI Medical) is read straight from Ares Capital's Sep 30, 2026 10-Q.
- BlackRock TCP sold two-thirds of its stake in 78 loans to a continuation vehicle in Aug 2026 (Form 8-K). Positions whose principal fell to 20% to 50% of the Dec 2025 level are treated as the slices it sold (35 matched); positions above 80% as kept whole (16).
- Price/NAV figures are from BDC Investor (Dec 2026); software figures for the Cliffwater Direct Lending Index from Larry Swedroe's Q3 2026 review. Nothing here is investment advice.

Rebuild from the filings: save the R pages listed in `e04/data/sources.json` into `e04/raw/`, then run `python3 e04/src/normalize.py && python3 e04/src/build_table.py && python3 e04/src/panel.py && python3 e04/src/analysis.py && python3 e04/build.py`.

## Episode 03 at a glance

- Six BDCs, three managed from LA (Ares Capital, Oaktree Specialty Lending, BlackRock TCP Capital), plus Blue Owl Capital Corp, Blackstone Secured Lending and Kayne Anderson BDC.
- **109** identical term loans are held by two or more of them: **$11.0B** of principal. Same loan = same borrower, lien, SOFR spread and maturity month.
- The median gap between the highest and lowest mark on the same loan is **0.8 cents** on the dollar. 17 loans carry the exact same price; 100 of 109 are within 3 cents.
- Gaps triple under stress: 1.0 cent on average when every holder marks at 95 or above, 3.1 cents when anyone is below 95.
- Biggest gaps: Balrog (Bakemark) second lien, Ares 71.2 vs Blue Owl 60.2; Cornerstone OnDemand (Santa Monica) second lien, Ares 64.0 vs Blue Owl 56.5, a $12.0M difference on Blue Owl's $160.4M.
- Ares vs Oaktree on 22 shared loans: Ares higher on 11, Oaktree on 10, 1 tie. Ares marks about 0.47 cents above other holders on average.

Data: `e03/data/shared_loans_q3_2026.json` (sources, method and every matched loan with each holder's principal, fair value and cost, $M). Build: `python3 e03/build.py`.

## Method (Episode 03)

- Inline XBRL facts from each filing's Sep 30, 2026 schedule of investments: `InvestmentOwnedAtFairValue`, `InvestmentOwnedAtCost`, `InvestmentOwnedBalancePrincipalAmount`, one row per `InvestmentIdentifierAxis` member. USD principal only.
- Spread and maturity read from each schedule row. Revolvers and delayed draw loans excluded; at least $1M principal per holder.
- Mark = fair value / principal x 100. Borrower names normalized by rule and the largest gaps checked by hand against the filings; some genuine matches may be missed.
- Filings: ARCC 10-Q (Oct 27, 2026), OBDC 10-Q (Nov 4), BXSL 10-Q (Nov 4), TCPC 10-Q (Nov 5), KBDC 10-Q (Nov 5), OCSL 10-K (Nov 17; fiscal year ends Sep 30).

## Episode 02 at a glance

- Ares Capital (ARCC) holds **$29.2B** at fair value across **636** companies (1,422 line items in the Schedule of Investments).
- 58% first lien loans; about 28% of the book is equity (preferred, Ivy Hill and other equity).
- Software and Services is the largest industry at 21.6% (23.8% in Dec 2025); 5 of the 8 biggest markdowns vs cost are software businesses.
- Non-accruals rose from 1.8% to 2.4% of cost; grades 1 and 2 rose from 3.8% to 5.8% of fair value; PIK was 16.4% of Q3 income.
- Of every $100 of Q3 investment income: $29 to lenders, $25 to Ares in fees, $3 admin and tax, $43 net investment income.

Data: `e02/data/arcc_q3_2026.json` (fields marked `parsed` are computed from the Schedule of Investments; the rest are as reported). Build: `python3 e02/build.py`.

## Episode 01 at a glance

- 12 credit-first firms with main offices in LA, Orange and Ventura counties manage **$5.16T** in regulatory AUM.
- PIMCO is about 71% of that. The other 11 add up to **$1.50T**.
- The Westside (Century City, West LA, Santa Monica, Marina del Rey) holds **$751B**; two Bunker Hill buildings hold **$540B**.
- Bond houses run mostly mutual funds and separate accounts; the newer shops run mostly private funds.

## Method (Episode 01)

- Source: SEC "Information About Registered Investment Advisers" roster, November 2026 file
  (`ia110226-registered.zip`), which reprints Form ADV Part 1A fields for every SEC-registered adviser.
- Fields used: Item 5.F(2)(c) total regulatory AUM, 5.F(2)(a) discretionary, 5.A and 5.B(1) staff,
  5.D(d)(3), 5.D(e)(3) and 5.D(f)(3) AUM for registered funds, BDCs and pooled vehicles, main office address.
- Firm set: hand-picked advisers whose business is mainly credit, with a main office in LA, Orange or Ventura county.
  Affiliated advisers are summed into one group (Ares: 4 entities, TCW: 3 including MetWest).
  Ares figures include its private equity and real estate businesses.
- Regulatory AUM is gross, as filed, and dated to each firm's latest annual update, so dates differ by firm.
  Summing affiliated advisers can double count sub-advised assets.
- Nothing here is investment advice.

## Run it

```bash
pip install pandas playwright
python3 e01/build.py      # writes e01/out/*.png and LA_Credit_Files_E01.pdf
```

## Layout

```
data/e01_form_adv_la_credit.csv   raw fields per adviser, as filed
e01/build.py                      stats, charts and carousel
e01/out/                          slides (PNG) and the carousel PDF
e04/src/                          parsers and the nine-month backtest
e04/data/                         panel, positions, summary and the filing list
```
