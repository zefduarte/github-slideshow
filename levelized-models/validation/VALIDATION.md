# Validation log

## V1. Arithmetic: workbook vs independent Python model (`../verify_pv_model.py`)
Status: PASS (2026-12-09). Eight results (LCOE nominal and real, project IRR pre and post-tax, debt, min DSCR, equity IRR, lifetime energy) agree to 1e-6 relative. Includes tax with loss carry-forward.
Limit: both implementations were written from the same specification by the same author, so this catches formula and reference errors, not specification errors.

## V2. Financial engine: workbook vs NREL SAM 2025 (PySAM 8.0.0, Single Owner) (`sam_validate.py`)
Status: PASS (2026-12-09), 3 cases, 10 metrics each, all within tolerance (actual differences below 1e-6 %).
- A: base case, gearing cap binds.
- B: debt sized by DSCR (sculpted), gearing cap removed.
- C: P90, 25-year life, 15-year tenor, lower tariff, DSCR binds.

Metrics: year-1 energy, EBITDA in years 1 and 20, debt amount, year-1 and total debt service, equity invested, equity IRR, equity NPV at cost of equity, minimum DSCR.

Alignment: SAM receives the workbook's year-1 energy as a flat hourly profile; O&M entered as year-1 cost (workbook year-0 OPEX x (1+inflation)); SAM real discount rate set so its nominal rate equals the workbook cost of equity; no incentives, reserves, fees, insurance, property tax, construction financing or salvage.

Open gap: TAX IS NOT VALIDATED AGAINST SAM. In PySAM 8.0.0 the depreciation allocation inputs were ignored: every class tested (MACRS 15, SL 5, 15, 20, 39, custom) produced a 5-year MACRS schedule. All SAM cases therefore use a 0% tax rate. Next step: repeat a taxed case in the SAM desktop application (Windows), where allocations can be set in the UI, or find the PySAM input that drives the allocation.

What V2 does not prove: that the method is the right one for a real project (annual periods, DSCR on EBITDA, simplified tax). SAM shares several of these simplifications. See PROJECT_MAP.md, gates G3 to G5, for the evidence that would.

## Reproduce
    python3 -m venv samenv && samenv/bin/pip install nrel-pysam openpyxl
    samenv/bin/python sam_validate.py ../build_pv_model.py   # needs LibreOffice (soffice)
Results are written to `sam_results.md`.
