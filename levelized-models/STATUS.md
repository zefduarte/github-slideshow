# Levelized Models, Product 1: PV Project Finance Model

Status on 2026-12-09: v0.1 built and arithmetic-verified. NOT ready to sell.

## Files
- `build_pv_model.py`: generates the Excel workbook (all results are live formulas).
- `verify_pv_model.py`: independent Python re-implementation; compares 8 key results with the workbook after a LibreOffice recalculation.
- `Levelized_PV_Project_Finance_Model_v0.1.xlsx`: the workbook (sheets: README, Results, Sensitivity, Inputs, Model).

## Rebuild and verify
    python3 build_pv_model.py model.xlsx
    soffice --headless --convert-to xlsx --outdir recalc model.xlsx
    python3 verify_pv_model.py recalc/model.xlsx

## Done
- Energy with degradation and P50/P90 case, revenue with escalation, OPEX with inflation.
- LCOE (nominal and real), project IRR (pre and post-tax), NPV, payback.
- Sculpted debt sized by target DSCR and gearing cap, tax with loss carry-forward, equity IRR and NPV.
- LCOE sensitivity grid (CAPEX x WACC) and tornado table with chart.
- Checked: base case, P90 case, DSCR-binding case. Debt repays to zero. No error cells.

## Before it can be sold (blockers)
1. Validate against NREL SAM on 2 or 3 cases. Differences in method (annual periods, simplified tax) must be explained in the docs. Not done yet.
2. Replace the illustrative defaults with sourced values (IRENA, NREL ATB, etc.) and cite each one.
3. Write the PDF documentation: every formula explained, assumptions, limitations.
4. Test in real Excel and Google Sheets (only LibreOffice tested so far). The file has no cached values until opened and recalculated.
5. Protect formula cells or add clear input-only guidance; add input validation (tenor <= life, integer years, P50/P90 list).
6. Trademark and domain checks for the brand name.

## Known simplifications
Annual periods, CAPEX all at year 0, no construction financing, no reserve accounts, no working capital, unlevered tax ignores loss carry-forward, DSCR sizing on EBITDA (pre-tax).
