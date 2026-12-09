"""Validate the Levelized Models PV workbook against NREL SAM (PySAM Single Owner).

Usage (needs nrel-pysam, openpyxl and LibreOffice):
    python sam_validate.py path/to/build_pv_model.py

What is compared: the FINANCIAL engine. SAM receives the exact same energy as
the workbook (an hourly generation profile whose annual total equals the
workbook's year-1 energy), so differences come from finance, not from yield.

Alignment choices (documented in VALIDATION.md):
- O&M: the workbook indexes year-0 OPEX by (1+infl)^t, SAM escalates a year-1
  cost from year 2. SAM therefore gets om_capacity = Opex * (1+infl).
- Depreciation: SAM custom schedule of 100/DepY % per year (no half-year rule).
- Discount: SAM real discount rate set so that its nominal rate equals the
  workbook's cost of equity, so SAM's after-tax NPV is comparable to Equity NPV.
- Taxes: federal = workbook tax rate, state = 0. No ITC, PTC, incentives,
  insurance, property tax, reserves, fees, construction financing or salvage.
"""
import os
import subprocess
import sys
import tempfile

import PySAM.Singleowner as so
from openpyxl import load_workbook

BUILD = sys.argv[1]
TMP = tempfile.mkdtemp()

# Tax is set to 0 in every case: PySAM 8.0 Single Owner ignored our depreciation
# allocation (every class produced a MACRS 5-year schedule), so taxes cannot be
# aligned. Tax logic is checked against verify_pv_model.py instead.
NOTAX = {"Corporate tax rate": 0}
CASES = {
    "A_base_gearing_binds": {**NOTAX},
    "B_dscr_binds": {**NOTAX, "Maximum gearing (debt / CAPEX)": 1.0},
    "C_p90_short_life_dscr_binds": {**NOTAX, "Energy case": "P90", "Operating life": 25,
                                    "Debt tenor": 15, "Tariff / PPA price (year 1)": 38,
                                    "Maximum gearing (debt / CAPEX)": 0.9},
}


def workbook_case(name, overrides):
    raw = os.path.join(TMP, f"{name}.xlsx")
    subprocess.run([sys.executable, BUILD, raw], check=True, capture_output=True)
    wb = load_workbook(raw)
    ws = wb["Inputs"]
    rows = {ws.cell(r, 1).value: r for r in range(1, ws.max_row + 1)}
    for label, v in overrides.items():
        ws.cell(rows[label], 2).value = v
    wb.save(raw)
    out = os.path.join(TMP, "recalc")
    subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", out, raw],
                   check=True, capture_output=True)
    wb = load_workbook(os.path.join(out, f"{name}.xlsx"), data_only=True)
    ins = {wb["Inputs"].cell(r, 1).value: wb["Inputs"].cell(r, 2).value
           for r in range(1, wb["Inputs"].max_row + 1)}
    res = {wb["Results"].cell(r, 1).value: wb["Results"].cell(r, 2).value
           for r in range(1, wb["Results"].max_row + 1)}
    m = wb["Model"]
    mrow = {m.cell(r, 1).value: r for r in range(1, m.max_row + 1)}
    series = lambda lab: [m.cell(mrow[lab], c).value for c in range(3, 34)]
    return ins, res, series


def run_sam(ins, y1_energy_mwh):
    m = so.default("PVWattsSingleOwner")
    cap_kw = ins["Installed capacity (AC)"] * 1000
    life = int(ins["Operating life"])
    infl = ins["Inflation (indexes OPEX)"]
    ke = ins["Cost of equity (nominal)"]
    # flat hourly profile with the same annual energy (kWh)
    m.SystemOutput.gen = [y1_energy_mwh * 1000 / 8760] * 8760
    m.SystemOutput.system_capacity = cap_kw
    m.SystemOutput.degradation = [ins["Annual degradation"] * 100]
    m.Lifetime.system_use_lifetime_output = 0
    fp = m.FinancialParameters
    fp.analysis_period = life
    fp.system_capacity = cap_kw
    fp.inflation_rate = infl * 100
    fp.real_discount_rate = ((1 + ke) / (1 + infl) - 1) * 100
    fp.federal_tax_rate = [ins["Corporate tax rate"] * 100]
    fp.state_tax_rate = [0]
    fp.insurance_rate = 0
    fp.property_tax_rate = 0
    fp.salvage_percentage = 0
    fp.construction_financing_cost = 0
    fp.cost_debt_closing = 0
    fp.cost_debt_fee = 0
    fp.cost_other_financing = 0
    fp.months_working_reserve = 0
    fp.months_receivables_reserve = 0
    fp.dscr_reserve_months = 0
    fp.reserves_interest = 0
    fp.equip1_reserve_cost = fp.equip2_reserve_cost = fp.equip3_reserve_cost = 0
    fp.debt_option = 1  # 1 = size by DSCR (0 = fixed debt percent)
    fp.dscr = ins["Target DSCR (on EBITDA)"]
    fp.dscr_limit_debt_fraction = 1
    fp.dscr_maximum_debt_fraction = ins["Maximum gearing (debt / CAPEX)"] * 100
    fp.term_tenor = int(ins["Debt tenor"])
    fp.term_int_rate = ins["Interest rate"] * 100
    fp.loan_moratorium = 0
    fp.payment_option = 0
    sc = m.SystemCosts
    sc.total_installed_cost = cap_kw * ins["CAPEX"]
    sc.om_capacity = [ins["Fixed OPEX (year-0 money)"] * (1 + infl)]
    sc.om_capacity_escal = 0
    sc.om_fixed = [0]
    sc.om_production = [0]
    rv = m.Revenue
    rv.ppa_soln_mode = 1
    rv.ppa_price_input = [ins["Tariff / PPA price (year 1)"] / 1000]  # per kWh
    rv.ppa_escalation = ins["Tariff escalation"] * 100
    rv.ppa_multiplier_model = 0
    rv.dispatch_tod_factors = [1] * 9
    d = m.Depreciation
    for k in list(d.export().keys()):
        if k.startswith("depr_alloc_") or k.startswith("depr_bonus_") or k.startswith("depr_itc_"):
            setattr(d, k, 0)
    d.depr_alloc_custom_percent = 100
    dep_y = int(ins["Depreciation period (straight line)"])
    d.depr_custom_schedule = [100 / dep_y] * dep_y
    d.depr_fedbas_method = 1
    d.depr_stabas_method = 1
    t = m.TaxCreditIncentives
    for k, v in t.export().items():
        if k.endswith("_amount") or k.endswith("_percent"):
            setattr(t, k, [0] if isinstance(v, tuple) else 0)
    if hasattr(m, "PaymentIncentives"):
        p = m.PaymentIncentives
        for k, v in p.export().items():
            if isinstance(v, (int, float)) and ("amount" in k or "percent" in k):
                setattr(p, k, 0)
            elif isinstance(v, tuple) and ("amount" in k):
                setattr(p, k, [0])
    m.execute()
    return m  # keep the SAM object alive; its Outputs die with it


def pct(a, b):
    return (a - b) / b * 100 if b else float("nan")


report = []
all_ok = True
for name, ov in CASES.items():
    ins, res, series = workbook_case(name, ov)
    y1 = res["Year-1 energy"]
    sam = run_sam(ins, y1)
    o = sam.Outputs
    capex = ins["Installed capacity (AC)"] * 1000 * ins["CAPEX"]
    ebitda = series("EBITDA")
    tax = series("Tax paid")
    ds = series("Debt service")
    sam_ebitda = list(o.cf_ebitda)
    sam_ds = [abs(x) for x in o.cf_debt_payment_total]
    rows = [
        ("Year-1 energy (MWh)", y1, o.cf_energy_net[1] / 1000, 0.01),
        ("Year-1 EBITDA", ebitda[1], sam_ebitda[1], 0.01),
        ("Year-20 EBITDA", ebitda[20], sam_ebitda[20], 0.01),
        ("Debt amount", res["Debt amount"], o.size_of_debt, 0.1),
        ("Year-1 debt service", ds[1], sam_ds[1], 0.1),
        ("Total debt service", sum(ds), sum(sam_ds), 0.1),
        ("Equity invested", res["Equity invested"], o.size_of_equity, 0.1),
        ("Equity IRR, after tax (%)", res["Equity IRR"] * 100, o.project_return_aftertax_irr, 0.5),
        ("Equity NPV at cost of equity", res["Equity NPV at cost of equity"], o.project_return_aftertax_npv, 1.0),
    ]
    rows.append(("Min DSCR on EBITDA (x)", min(e/d for e, d in zip(ebitda[1:], ds[1:]) if d > 0.5), o.min_dscr, 0.1))
    report.append(f"\n### Case {name}\nOverrides: {ov or 'none'}\n")
    report.append("| Metric | Workbook | SAM | Diff % | Tolerance % | Pass |")
    report.append("|---|---:|---:|---:|---:|:---:|")
    for lab, a, b, tol in rows:
        dif = pct(a, b)
        ok = abs(dif) <= tol
        all_ok &= ok
        report.append(f"| {lab} | {a:,.2f} | {b:,.2f} | {dif:+.3f} | {tol} | {'yes' if ok else 'NO'} |")

text = "\n".join(report)
print(text)
print("\nALL PASS" if all_ok else "\nSOME CHECKS FAILED")
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sam_results.md"), "w") as fh:
    fh.write("# SAM comparison results (generated by sam_validate.py)\n" + text +
             ("\n\nALL PASS\n" if all_ok else "\n\nSOME CHECKS FAILED\n"))
sys.exit(0 if all_ok else 1)
