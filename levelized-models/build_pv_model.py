"""Builds the Levelized Models PV project finance workbook (v0.1, Basic + debt).

Run:  python3 build_pv_model.py out.xlsx
Every number in the workbook is a live Excel formula driven by the Inputs sheet.
Default input values are ILLUSTRATIVE placeholders and must be sourced before sale.
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.chart import BarChart, Reference
from openpyxl.workbook.defined_name import DefinedName

OUT = sys.argv[1] if len(sys.argv) > 1 else "levelized_pv_model.xlsx"
MAXY = 30  # max operating years supported

BLUE = Font(color="0000FF")
BOLD = Font(bold=True)
HDR = PatternFill("solid", fgColor="1F3864")
HDRF = Font(bold=True, color="FFFFFF")
INP = PatternFill("solid", fgColor="FFF2CC")
SEC = PatternFill("solid", fgColor="D9E1F2")
thin = Side(style="thin", color="BBBBBB")

wb = Workbook()

# ---------------------------------------------------------------- README
ws = wb.active
ws.title = "README"
readme = [
    ("Levelized Models | Utility-scale PV Project Finance Model (v0.1)", True),
    ("", False),
    ("PURPOSE", True),
    ("Preliminary financial analysis of a ground-mounted PV project: LCOE, NPV, IRR, payback, debt sizing and sensitivities.", False),
    ("", False),
    ("HOW TO USE", True),
    ("1. Change only the yellow cells with blue text on the 'Inputs' sheet.", False),
    ("2. Read results on 'Results'. Year-by-year detail is on 'Model'. LCOE sensitivities are on 'Sensitivity'.", False),
    ("3. The default values are ILLUSTRATIVE placeholders. Replace them with project-specific data.", False),
    ("", False),
    ("METHOD NOTES", True),
    ("Energy: Capacity x 8760 h x capacity factor x availability x degradation, scaled by the P50/P90 case factor.", False),
    ("LCOE: PV of CAPEX and OPEX at the nominal WACC divided by PV of energy. Real LCOE discounts energy at the real WACC, expressed in year-0 money. Pre-tax.", False),
    ("Debt sizing: sculpted repayment. Debt service each year = EBITDA / target DSCR. Debt = min(gearing cap, PV of that capacity at the interest rate).", False),
    ("Tax: straight-line depreciation, interest deductible, losses carried forward without limit. Unlevered project tax ignores interest and loss carry-forward.", False),
    ("Timing: all CAPEX at year 0, all operating flows at year-end, annual periods, no working capital, no reserve accounts, no construction financing.", False),
    ("", False),
    ("LIMITATIONS", True),
    ("Simplified model for educational and preliminary analysis. Not investment, tax or legal advice. Validate against project-specific data before any decision.", False),
]
for i, (t, b) in enumerate(readme, 1):
    c = ws.cell(row=i, column=1, value=t)
    c.font = Font(bold=b, size=14 if i == 1 else 11)
    c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 120

# ---------------------------------------------------------------- Inputs
wi = wb.create_sheet("Inputs")
wi["A1"] = "INPUTS (edit yellow cells only)"
wi["A1"].font = Font(bold=True, size=14)
for col, h in zip("ABCD", ["Parameter", "Value", "Unit", "Note"]):
    c = wi[f"{col}3"]
    c.value = h
    c.fill = HDR
    c.font = HDRF
wi.column_dimensions["A"].width = 38
wi.column_dimensions["B"].width = 14
wi.column_dimensions["C"].width = 12
wi.column_dimensions["D"].width = 70

IN = {}  # name -> absolute address on Inputs
row = [4]


def section(title):
    r = row[0]
    for col in "ABCD":
        wi[f"{col}{r}"].fill = SEC
    wi[f"A{r}"] = title
    wi[f"A{r}"].font = BOLD
    row[0] += 1


def add(name, label, value, unit, note, fmt=None, formula=False):
    r = row[0]
    wi[f"A{r}"] = label
    c = wi[f"B{r}"]
    c.value = value
    if not formula:
        c.font = BLUE
        c.fill = INP
    if fmt:
        c.number_format = fmt
    wi[f"C{r}"] = unit
    wi[f"D{r}"] = note
    IN[name] = f"Inputs!$B${r}"
    wb.defined_names[name] = DefinedName(name, attr_text=f"Inputs!$B${r}")
    row[0] += 1


PCT = "0.0%"
section("Plant")
add("Cap", "Installed capacity (AC)", 50, "MW", "Illustrative")
add("CF", "Net capacity factor (P50, year 1)", 0.21, "%", "Illustrative, Iberian-type resource", PCT)
add("Avail", "Availability", 0.99, "%", "Illustrative", PCT)
add("Deg", "Annual degradation", 0.005, "%/yr", "Illustrative", "0.00%")
add("Life", "Operating life", 30, "years", f"Integer, max {MAXY}", "0")
add("Case", "Energy case", "P50", "P50/P90", "Type P50 or P90")
add("P90r", "P90 / P50 ratio", 0.93, "ratio", "Illustrative", "0.00")
section("Costs")
add("Capex", "CAPEX", 650, "EUR/kW", "Illustrative, replace with a quote or sourced benchmark", "#,##0")
add("Opex", "Fixed OPEX (year-0 money)", 12, "EUR/kW/yr", "Illustrative; includes O&M, insurance, land, grid fees", "#,##0.0")
add("Infl", "Inflation (indexes OPEX)", 0.02, "%/yr", "Illustrative", PCT)
section("Revenue")
add("Tariff", "Tariff / PPA price (year 1)", 42, "EUR/MWh", "Illustrative", "#,##0.00")
add("TariffEsc", "Tariff escalation", 0.005, "%/yr", "Applied from year 2", PCT)
section("Tax and depreciation")
add("Tax", "Corporate tax rate", 0.25, "%", "Illustrative; check local rate and surcharges", PCT)
add("DepY", "Depreciation period (straight line)", 20, "years", "Integer", "0")
section("Discounting")
add("WACC", "Nominal WACC (project)", 0.07, "%", "Used for LCOE and project NPV", PCT)
add("Ke", "Cost of equity (nominal)", 0.10, "%", "Used for equity NPV", PCT)
add("RealWACC", "Real WACC", "=(1+WACC)/(1+Infl)-1", "%", "Calculated", "0.00%", formula=True)
section("Debt")
add("Gear", "Maximum gearing (debt / CAPEX)", 0.70, "%", "Cap on debt amount", PCT)
add("Rate", "Interest rate", 0.045, "%", "Fixed, all-in", "0.00%")
add("Tenor", "Debt tenor", 18, "years", "Integer, must be <= operating life", "0")
add("DSCR", "Target DSCR (on EBITDA)", 1.30, "x", "Sizing basis", "0.00")
add("CaseF", "Energy case factor", '=IF(Case="P90",P90r,1)', "x", "Calculated", "0.000", formula=True)
wi.freeze_panes = "A4"

# ---------------------------------------------------------------- Model
wm = wb.create_sheet("Model")
wm["A1"] = "ANNUAL MODEL (EUR unless stated)"
wm["A1"].font = Font(bold=True, size=14)
wm.column_dimensions["A"].width = 42
wm.column_dimensions["B"].width = 10
FIRST, LAST = 3, 3 + MAXY  # col C = year 0 ... col AG = year 30
cF, cL = L(FIRST + 1), L(LAST)  # first and last operating-year columns (D..AG)
c0 = L(FIRST)

R = {}
rows = [
    ("year", "Year", ""),
    ("flag", "Operating flag", "0/1"),
    ("idx", "Inflation index", "x"),
    ("deg", "Degradation factor", "x"),
    ("energy", "Energy produced", "MWh"),
    ("tariff", "Tariff", "EUR/MWh"),
    ("rev", "Revenue", "EUR"),
    ("opex", "OPEX", "EUR"),
    ("ebitda", "EBITDA", "EUR"),
    ("capex", "CAPEX", "EUR"),
    ("dep", "Depreciation", "EUR"),
    (None, "UNLEVERED", ""),
    ("utax", "Unlevered tax", "EUR"),
    ("pcf_pre", "Project cash flow, pre-tax", "EUR"),
    ("pcf_post", "Project cash flow, post-tax", "EUR"),
    ("cum", "Cumulative project CF, post-tax", "EUR"),
    ("pb", "Payback marker", "year"),
    (None, "DEBT", ""),
    ("cap_ds", "Debt service capacity (EBITDA / DSCR)", "EUR"),
    ("ds", "Debt service", "EUR"),
    ("open", "Opening balance", "EUR"),
    ("int", "Interest", "EUR"),
    ("prin", "Principal", "EUR"),
    ("close", "Closing balance", "EUR"),
    ("draw", "Debt drawdown", "EUR"),
    (None, "LEVERED TAX AND EQUITY", ""),
    ("tx_pre", "Taxable income before loss carry-forward", "EUR"),
    ("nol", "Loss carry-forward, closing", "EUR"),
    ("tx_post", "Taxable income after carry-forward", "EUR"),
    ("tax", "Tax paid", "EUR"),
    ("cfads", "CFADS (EBITDA - tax)", "EUR"),
    ("dscr", "DSCR (post-tax)", "x"),
    ("ecf", "Equity cash flow", "EUR"),
    (None, "DISCOUNT FACTORS", ""),
    ("dfn", "Discount factor, nominal WACC", "x"),
    ("dfr", "Discount factor, real WACC", "x"),
]
r = 3
for key, label, unit in rows:
    if key:
        R[key] = r
    wm.cell(row=r, column=1, value=label).font = BOLD if not key or key in ("ebitda", "ecf", "year") else Font()
    wm.cell(row=r, column=2, value=unit)
    if not key:
        for cc in range(1, LAST + 1):
            wm.cell(row=r, column=cc).fill = SEC
    r += 1

# Debt summary block (single cells)
r += 1
DS_ROW = r
wm.cell(row=r, column=1, value="DEBT SIZING").font = BOLD
labels = [("cap_dscr", "Debt capacity at target DSCR"), ("cap_gear", "Debt cap from gearing"),
          ("debt", "Debt amount"), ("scale", "Scale factor on debt service")]
for i, (k, lab) in enumerate(labels, 1):
    R[k] = r + i
    wm.cell(row=r + i, column=1, value=lab)
    wm.cell(row=r + i, column=2, value="EUR" if k != "scale" else "x")

rg = lambda key: f"${cF}${R[key]}:${cL}${R[key]}"  # operating-year range of a row
S = lambda key: f"$C${R[key]}"                      # single cell in col C

for ci in range(FIRST, LAST + 1):
    col = L(ci)
    prev = L(ci - 1)
    is0 = ci == FIRST
    a = lambda k: f"{col}{R[k]}"
    p = lambda k: f"{prev}{R[k]}"
    f = {}
    f["year"] = 0 if is0 else f"={p('year')}+1"
    f["flag"] = f"=IF(AND({a('year')}>=1,{a('year')}<=Life),1,0)"
    f["idx"] = f"=(1+Infl)^{a('year')}"
    f["deg"] = f"={a('flag')}*(1-Deg)^({a('year')}-1)" if not is0 else 0
    f["energy"] = f"={a('flag')}*Cap*8760*CF*Avail*CaseF*{a('deg')}"
    f["tariff"] = f"=Tariff*(1+TariffEsc)^({a('year')}-1)" if not is0 else 0
    f["rev"] = f"={a('energy')}*{a('tariff')}"
    f["opex"] = f"={a('flag')}*Cap*1000*Opex*{a('idx')}"
    f["ebitda"] = f"={a('rev')}-{a('opex')}"
    f["capex"] = "=Cap*1000*Capex" if is0 else 0
    f["dep"] = 0 if is0 else f"=IF({a('year')}<=DepY,${c0}${R['capex']}/DepY,0)"
    f["utax"] = 0 if is0 else f"=MAX(0,{a('ebitda')}-{a('dep')})*Tax"
    f["pcf_pre"] = f"={a('ebitda')}-{a('capex')}"
    f["pcf_post"] = f"={a('pcf_pre')}-{a('utax')}"
    f["cum"] = f"={a('pcf_post')}" if is0 else f"={p('cum')}+{a('pcf_post')}"
    f["pb"] = 0 if is0 else f"=IF(AND({a('cum')}>=0,{p('cum')}<0),{a('year')},0)"
    f["cap_ds"] = 0 if is0 else f"=IF({a('year')}<=Tenor,{a('ebitda')}/DSCR,0)"
    f["ds"] = 0 if is0 else f"={a('cap_ds')}*{S('scale')}"
    f["open"] = 0 if is0 else f"={p('close')}"
    f["int"] = 0 if is0 else f"={a('open')}*Rate"
    f["prin"] = 0 if is0 else f"={a('ds')}-{a('int')}"
    f["close"] = f"={S('debt')}" if is0 else f"={a('open')}-{a('prin')}"
    f["draw"] = f"={S('debt')}" if is0 else 0
    f["tx_pre"] = 0 if is0 else f"={a('ebitda')}-{a('dep')}-{a('int')}"
    f["nol"] = 0 if is0 else f"=MAX(0,{p('nol')}-{a('tx_pre')})"
    f["tx_post"] = 0 if is0 else f"=MAX(0,{a('tx_pre')}-{p('nol')})"
    f["tax"] = 0 if is0 else f"={a('tx_post')}*Tax"
    f["cfads"] = 0 if is0 else f"={a('ebitda')}-{a('tax')}"
    f["dscr"] = 0 if is0 else f'=IF({a("ds")}>0.5,{a("cfads")}/{a("ds")},"")'
    f["ecf"] = f"={a('ebitda')}-{a('tax')}-{a('ds')}-{a('capex')}+{a('draw')}"
    f["dfn"] = f"=1/(1+WACC)^{a('year')}"
    f["dfr"] = f"=1/(1+RealWACC)^{a('year')}"
    for k, v in f.items():
        c = wm.cell(row=R[k], column=ci, value=v)
        if k not in ("year", "flag", "pb"):
            c.number_format = {"idx": "0.000", "deg": "0.000", "dfn": "0.000", "dfr": "0.000",
                               "dscr": "0.00", "tariff": "0.00"}.get(k, "#,##0")
    wm.column_dimensions[col].width = 13
wm.cell(row=R["year"], column=1).font = BOLD
for ci in range(FIRST, LAST + 1):
    c = wm.cell(row=R["year"], column=ci)
    c.fill = HDR
    c.font = HDRF

wm.cell(row=R["cap_dscr"], column=3, value=f"=NPV(Rate,{rg('cap_ds')})").number_format = "#,##0"
wm.cell(row=R["cap_gear"], column=3, value=f"=Gear*{c0}{R['capex']}").number_format = "#,##0"
wm.cell(row=R["debt"], column=3, value=f"=MIN({S('cap_dscr')},{S('cap_gear')})").number_format = "#,##0"
wm.cell(row=R["scale"], column=3, value=f"=IF({S('cap_dscr')}>0,{S('debt')}/{S('cap_dscr')},0)").number_format = "0.000"
wm.freeze_panes = wm.cell(row=4, column=3)

M = lambda k: f"Model!{rg(k)}"            # operating years of a Model row
M0 = lambda k: f"Model!${c0}${R[k]}"      # year-0 cell of a Model row
MALL = lambda k: f"Model!${c0}${R[k]}:${cL}${R[k]}"  # years 0..MAXY

# ---------------------------------------------------------------- Results
wr = wb.create_sheet("Results", 1)
wr["A1"] = "RESULTS"
wr["A1"].font = Font(bold=True, size=14)
wr.column_dimensions["A"].width = 44
wr.column_dimensions["B"].width = 18
wr.column_dimensions["C"].width = 14
res = [
    ("Energy case", "=Case", "", "@"),
    ("Year-1 energy", f"=Model!{cF}{R['energy']}", "MWh", "#,##0"),
    ("Lifetime energy", f"=SUM({M('energy')})", "MWh", "#,##0"),
    ("Total CAPEX", f"={M0('capex')}", "EUR", "#,##0"),
    ("CAPEX per kW", "=Capex", "EUR/kW", "#,##0"),
    (None, "COST OF ENERGY", None, None),
    ("LCOE, nominal (pre-tax)", f"=({M0('capex')}+SUMPRODUCT({M('opex')},{M('dfn')}))/SUMPRODUCT({M('energy')},{M('dfn')})", "EUR/MWh", "0.00"),
    ("LCOE, real, year-0 money (pre-tax)", f"=({M0('capex')}+SUMPRODUCT({M('opex')},{M('dfn')}))/SUMPRODUCT({M('energy')},{M('dfr')})", "EUR/MWh", "0.00"),
    ("Year-1 tariff", "=Tariff", "EUR/MWh", "0.00"),
    (None, "PROJECT (UNLEVERED)", None, None),
    ("Project IRR, pre-tax", f"=IRR({MALL('pcf_pre')},0.08)", "%", "0.00%"),
    ("Project IRR, post-tax", f"=IRR({MALL('pcf_post')},0.08)", "%", "0.00%"),
    ("Project NPV at WACC, post-tax", f"={'Model!$'+c0+'$'+str(R['pcf_post'])}+NPV(WACC,{M('pcf_post')})", "EUR", "#,##0"),
    ("Payback (undiscounted, post-tax)", f'=IF(MAX({M("pb")})=0,"not reached",MAX({M("pb")}))', "year", "0"),
    (None, "DEBT AND EQUITY", None, None),
    ("Debt amount", f"={S('debt').replace('$C', 'Model!$C')}", "EUR", "#,##0"),
    ("Gearing achieved", f"=IF({M0('capex')}>0,{S('debt').replace('$C', 'Model!$C')}/{M0('capex')},0)", "%", "0.0%"),
    ("Binding constraint", f'=IF(Model!{S("cap_dscr")}<=Model!{S("cap_gear")},"DSCR","Gearing cap")', "", "@"),
    ("Minimum DSCR (post-tax)", f"=MIN({M('dscr')})", "x", "0.00"),
    ("Average DSCR (post-tax)", f"=AVERAGE({M('dscr')})", "x", "0.00"),
    ("Equity invested", f"={M0('capex')}-Model!{S('debt')}".replace("Model!$C", "Model!$C"), "EUR", "#,##0"),
    ("Equity IRR", f"=IRR({MALL('ecf')},0.1)", "%", "0.00%"),
    ("Equity NPV at cost of equity", f"={'Model!$'+c0+'$'+str(R['ecf'])}+NPV(Ke,{M('ecf')})", "EUR", "#,##0"),
]
rr = 3
RES = {}
for lab, fm, unit, fmt in res:
    if lab is None:
        for col in "ABC":
            wr[f"{col}{rr}"].fill = SEC
        wr[f"A{rr}"] = fm
        wr[f"A{rr}"].font = BOLD
    else:
        wr[f"A{rr}"] = lab
        wr[f"B{rr}"] = fm
        wr[f"B{rr}"].number_format = fmt
        wr[f"B{rr}"].alignment = Alignment(horizontal="right")
        wr[f"C{rr}"] = unit
        RES[lab] = rr
    rr += 1
wr[f"A{rr+1}"] = "Educational and preliminary analysis only. Not investment advice. Default inputs are illustrative."
wr[f"A{rr+1}"].font = Font(italic=True)

# ---------------------------------------------------------------- Sensitivity
wsn = wb.create_sheet("Sensitivity", 2)
wsn["A1"] = "LCOE SENSITIVITIES (real, EUR/MWh, pre-tax)"
wsn["A1"].font = Font(bold=True, size=14)
wsn.column_dimensions["A"].width = 30


def lcoe(capex_mult="1", opex_mult="1", yield_mult="1", wacc="WACC"):
    wreal = f"((1+{wacc})/(1+Infl)-1)"
    yr = MALL("year")
    cost = f"({capex_mult})*{M0('capex')}+({opex_mult})*SUMPRODUCT({MALL('opex')}/(1+{wacc})^{yr})"
    en = f"({yield_mult})*SUMPRODUCT({MALL('energy')}/(1+{wreal})^{yr})"
    return f"=({cost})/({en})"


wsn["A3"] = "Table 1: CAPEX change (rows) vs nominal WACC (columns)"
wsn["A3"].font = BOLD
waccs = [-0.02, -0.01, 0, 0.01, 0.02]
capex_d = [-0.2, -0.1, 0, 0.1, 0.2]
wsn["A4"] = "CAPEX change \\ WACC"
for j, w in enumerate(waccs):
    c = wsn.cell(row=4, column=2 + j, value=f"=WACC+({w})")
    c.number_format = "0.0%"
    c.fill = HDR
    c.font = HDRF
for i, d in enumerate(capex_d):
    c = wsn.cell(row=5 + i, column=1, value=d)
    c.number_format = "+0%;-0%;0%"
    c.font = BOLD
    for j in range(len(waccs)):
        wc = f"{L(2+j)}$4"
        cell = wsn.cell(row=5 + i, column=2 + j,
                        value=lcoe(capex_mult=f"1+$A{5+i}", wacc=wc))
        cell.number_format = "0.00"
for j in range(len(waccs)):
    wsn.column_dimensions[L(2 + j)].width = 12

wsn["A12"] = "Table 2: one-at-a-time swings (tornado data)"
wsn["A12"].font = BOLD
for col, h in zip("ABCDE", ["Driver", "Low case", "High case", "LCOE low", "LCOE high"]):
    c = wsn[f"{col}13"]
    c.value = h
    c.fill = HDR
    c.font = HDRF
drivers = [
    ("CAPEX -/+20%", "-20%", "+20%", dict(capex_mult="0.8"), dict(capex_mult="1.2")),
    ("OPEX -/+20%", "-20%", "+20%", dict(opex_mult="0.8"), dict(opex_mult="1.2")),
    ("Energy yield +/-10%", "+10%", "-10%", dict(yield_mult="1.1"), dict(yield_mult="0.9")),
    ("WACC -/+1.5pp", "-1.5pp", "+1.5pp", dict(wacc="(WACC-0.015)"), dict(wacc="(WACC+0.015)")),
]
for i, (name, lo, hi, klo, khi) in enumerate(drivers):
    r_ = 14 + i
    wsn[f"A{r_}"] = name
    wsn[f"B{r_}"] = lo
    wsn[f"C{r_}"] = hi
    wsn[f"D{r_}"] = lcoe(**klo)
    wsn[f"E{r_}"] = lcoe(**khi)
    wsn[f"D{r_}"].number_format = wsn[f"E{r_}"].number_format = "0.00"
    wsn[f"F{r_}"] = f"=E{r_}-D{r_}"
    wsn[f"F{r_}"].number_format = "0.00"
wsn["F13"] = "Swing"
wsn["F13"].fill = HDR
wsn["F13"].font = HDRF
wsn["A19"] = "Base LCOE (real)"
wsn["B19"] = lcoe()
wsn["B19"].number_format = "0.00"
wsn["C19"] = "check vs Results:"
wsn["D19"] = f"=B19-Results!B{RES['LCOE, real, year-0 money (pre-tax)']}"
wsn["D19"].number_format = "0.0000"

ch = BarChart()
ch.type = "bar"
ch.title = "LCOE swing by driver (EUR/MWh)"
ch.add_data(Reference(wsn, min_col=6, min_row=13, max_row=17), titles_from_data=True)
ch.set_categories(Reference(wsn, min_col=1, min_row=14, max_row=17))
ch.legend = None
ch.height, ch.width = 7, 16
wsn.add_chart(ch, "A22")

# Rename names that could collide with Excel cell refs or functions.
import re
RENAME = {"CF": "CapFac", "Rate": "IntRate", "Tax": "TaxRate", "Case": "EnCase", "Deg": "DegRate", "Life": "LifeYrs"}
pat = re.compile(r"(?<![A-Za-z0-9_$.!])(" + "|".join(RENAME) + r")(?![A-Za-z0-9_(])")
for sh in wb.worksheets:
    for rw in sh.iter_rows():
        for c in rw:
            if isinstance(c.value, str) and c.value.startswith("="):
                c.value = pat.sub(lambda m: RENAME[m.group(1)], c.value)
for old, new in RENAME.items():
    dn = wb.defined_names.pop(old)
    wb.defined_names[new] = DefinedName(new, attr_text=dn.attr_text)

wb.calculation.fullCalcOnLoad = True
wb.save(OUT)
print("saved", OUT)
