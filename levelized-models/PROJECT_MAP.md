# Levelized Models, Product 1: project map (v1.0 target)

Goal: a deeper model, not a bigger one. A model that answers ONE question the way a lender or investor would, from raw data, with evidence outside the author that it is right.

**The question:** "For a utility-scale PV plant in Iberia, what PPA price (or merchant exposure) clears the lender's DSCR test and the equity hurdle, and how confident can we be?"

Everything below serves that question. Features that do not serve it are out of scope.

---

## 1. Scope changes from v0.1

| Area | v0.1 (now) | v1.0 (target) |
|---|---|---|
| Energy | Capacity factor typed in; P90 = fixed ratio | Hourly yield from a multi-year irradiance series; P50, P90 1-year and P90 10-year derived from interannual variability plus an uncertainty stack |
| Revenue | Flat tariff with escalation | PPA (pay-as-produced) and merchant tail, priced from historical hourly market prices: capture price, capture rate, curtailment and zero/negative-price hours |
| Debt | Annual, sized on EBITDA | Semi-annual debt periods, sized on post-tax CFADS with the circularity solved explicitly; sized on the binding case of P50 at DSCR(P50) and P90 1-year at DSCR(P90); DSRA |
| Costs | One CAPEX and one OPEX figure | CAPEX split (modules, inverters, BoS, grid, development, contingency); inverter replacement; decommissioning |
| Tax | Generic rate, 20-year straight line | Portuguese IRC with municipal and state surcharges, statutory depreciation rates, loss carry-forward with the legal time limit and cap |
| Outputs | LCOE, IRR, NPV | Breakeven PPA price for the lender and for equity; distribution of equity IRR (Monte Carlo on yield and price) |
| Integrity | One verification script | Model built to a published modelling standard, a checks sheet that must read zero, and a regression test suite run on every change |

Explicitly out of scope for v1.0: batteries, wind, hybrid plants, multiple currencies, partnership flip structures.

---

## 2. Raw material (start here, not from benchmarks)

| Need | Raw source | Replaces |
|---|---|---|
| Solar resource | PVGIS hourly time series for the site (multi-year), cross-checked with ERA5 reanalysis | Typed capacity factor |
| Market prices | OMIE hourly day-ahead prices for Portugal and Spain, multiple years | Flat tariff |
| Actual generation | ENTSO-E Transparency Platform: actual solar generation for Portugal (free API key) | Nothing (used for back-testing) |
| Equipment | Module and inverter datasheets (temperature coefficients, degradation warranty) | Typed degradation |
| Costs | IRENA Renewable Cost Database and NREL ATB, raw tables, converted to EUR | Typed CAPEX |
| Financing terms | Rating agency criteria for solar projects (DSCR by P-level, sizing cases) | Typed DSCR |
| Tax | Portuguese IRC code and Decreto Regulamentar 25/2009 (depreciation rates) | Generic tax rate |
| Real deals | Public prospectuses and rating reports of solar project bonds; Portuguese solar auction results | Nothing (used for reconciliation) |

Rule: every default value in the workbook cites one of these sources, with the date it was retrieved.

---

## 3. Methods and tools

- **Energy:** pvlib (Python) to turn hourly irradiance into AC output; PySAM PVWatts as a second, independent energy model.
- **P-values:** interannual variability from the multi-year series; uncertainty stack (resource, model, soiling, availability) combined by root-sum-square; P90 1-year and P90 10-year from the normal distribution.
- **Prices:** capture price = generation-weighted average of hourly prices; capture rate trend; share of zero and negative hours; a simple forward curve scenario (base, low, high) for the merchant tail.
- **Debt:** sculpted repayment on post-tax CFADS; circularity (interest to tax to CFADS to debt) solved by iteration in Python and by a copy-paste or algebraic method in Excel; breakeven PPA by goal seek.
- **Risk:** Monte Carlo (numpy), about 10,000 draws on yield and price, giving the equity IRR distribution and the probability of a DSCR breach.
- **Model craft:** FAST Standard (or the ICAEW Financial Modelling Code); one formula per row; a timing and flags block; a checks sheet.
- **Engineering:** the Python model is the "shadow model" and the source of truth for tests; pytest regression suite; git history; every release has a changelog.

These also cover weeks of the 52-week energy-modelling programme (pvlib, data handling, time series), so the learning time counts twice.

---

## 4. Evidence that it is right (from outside you and Claude)

Each gate has a pass criterion. A gate that fails blocks the sale.

| Gate | Evidence | Pass criterion | Status |
|---|---|---|---|
| G1 | Independent Python model, same specification | All key outputs within 1e-6 relative | PASS (v0.1) |
| G2 | NREL SAM Single Owner, identical inputs, tax off | Debt, debt service, IRR, NPV within 0.1% | PASS (v0.1, 3 cases) |
| G2b | NREL SAM with tax on (desktop application) | Tax and equity IRR within 0.5% | OPEN: PySAM ignores depreciation allocation |
| G3 | Energy: pvlib vs PVGIS vs PySAM PVWatts for the same site | Annual yield within 3% of each other | To do |
| G4 | Back-test: modelled hourly profile x historical OMIE prices vs ENTSO-E actual solar generation x the same prices | Modelled capture rate within 3 percentage points of the realised capture rate | To do |
| G5 | Reconcile with a real disclosed project (bond prospectus or rating report): reproduce its base-case yield, DSCR and debt size from its stated inputs | Within 5%, with each difference explained | To do |
| G6 | Sanity against markets: modelled breakeven PPA vs Portuguese auction results and published Iberian PPA price indices | Inside the observed range, or the gap explained | To do |
| G7 | Model review against the FAST or ICAEW checklist by a third person (for example a former professor, in private; no public exposure needed) | No critical findings open | To do |
| G8 | Buyers | Refund rate under 5% and no reported calculation errors after 20 sales | After launch |

---

## 5. Order of work

1. G2b: taxed SAM comparison (desktop SAM on the Windows PC, about 1 hour).
2. Raw data pipeline: PVGIS hourly and OMIE prices for one Portuguese site, saved with retrieval dates.
3. Energy engine (pvlib) and G3.
4. Price engine (capture price, merchant tail) and G4.
5. Semi-annual debt on post-tax CFADS with circularity, two sizing cases, DSRA; extend G1 and G2.
6. Portuguese tax module; Monte Carlo; breakeven PPA.
7. G5 and G6 reconciliations; write the documentation from them.
8. G7 review, then launch.

Your time: mostly review and decisions; Claude builds and tests. Estimated 60 to 80 hours of your time in total, spread from March. If that is too much, cut items 6 and 7 back and ship a narrower v1.0. Do not skip the gates.
