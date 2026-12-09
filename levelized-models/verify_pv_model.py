"""Independent re-implementation of the PV model to cross-check the workbook."""
import sys
from openpyxl import load_workbook

def irr(cfs, lo=-0.9, hi=1.0):
    f = lambda r: sum(c / (1 + r) ** t for t, c in enumerate(cfs))
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0: hi = mid
        else: lo = mid
    return (lo + hi) / 2

P = dict(cap=50, cf=.21, av=.99, deg=.005, life=30, p90=1.0, capex=650, opex=12, infl=.02,
         tar=42, tesc=.005, tax=.25, depy=20, wacc=.07, ke=.10, gear=.7, rate=.045, tenor=18, dscr=1.3)
N = P["life"]
yrs = range(1, N + 1)
en = [P["cap"]*8760*P["cf"]*P["av"]*P["p90"]*(1-P["deg"])**(t-1) for t in yrs]
rev = [e*P["tar"]*(1+P["tesc"])**(t-1) for e, t in zip(en, yrs)]
opx = [P["cap"]*1000*P["opex"]*(1+P["infl"])**t for t in yrs]
ebd = [r-o for r, o in zip(rev, opx)]
capex = P["cap"]*1000*P["capex"]
dep = [capex/P["depy"] if t <= P["depy"] else 0 for t in yrs]
rw = (1+P["wacc"])/(1+P["infl"])-1
lc_nom_cost = capex + sum(o/(1+P["wacc"])**t for o, t in zip(opx, yrs))
lcoe_real = lc_nom_cost / sum(e/(1+rw)**t for e, t in zip(en, yrs))
lcoe_nom = lc_nom_cost / sum(e/(1+P["wacc"])**t for e, t in zip(en, yrs))
pre = [-capex] + ebd
utax = [max(0, b-d)*P["tax"] for b, d in zip(ebd, dep)]
post = [-capex] + [b-u for b, u in zip(ebd, utax)]
cap_ds = [b/P["dscr"] if t <= P["tenor"] else 0 for b, t in zip(ebd, yrs)]
cap_pv = sum(c/(1+P["rate"])**t for c, t in zip(cap_ds, yrs))
debt = min(cap_pv, P["gear"]*capex)
scale = debt/cap_pv
ds = [c*scale for c in cap_ds]
bal = debt; ints = []; 
for d in ds:
    i = bal*P["rate"]; ints.append(i); bal -= d - i
nol = 0; tax = []
for b, d, i in zip(ebd, dep, ints):
    ti = b-d-i; tax.append(max(0, ti-nol)*P["tax"]); nol = max(0, nol-ti)
ecf = [-(capex-debt)] + [b-t-d for b, t, d in zip(ebd, tax, ds)]
dscrs = [(b-t)/d for b, t, d in zip(ebd, tax, ds) if d > .5]
exp = {
 "LCOE, nominal (pre-tax)": lcoe_nom, "LCOE, real, year-0 money (pre-tax)": lcoe_real,
 "Project IRR, pre-tax": irr(pre), "Project IRR, post-tax": irr(post),
 "Debt amount": debt, "Minimum DSCR (post-tax)": min(dscrs), "Equity IRR": irr(ecf),
 "Lifetime energy": sum(en),
}
wb = load_workbook(sys.argv[1], data_only=True)
ws = wb["Results"]
got = {ws.cell(r, 1).value: ws.cell(r, 2).value for r in range(1, ws.max_row + 1)}
ok = True
for k, v in exp.items():
    g = got[k]
    flag = abs(g - v) <= 1e-6 * max(1, abs(v))
    ok &= flag
    print(f"{'OK ' if flag else 'BAD'} {k:42s} sheet={g:,.6f}  python={v:,.6f}")
for k in ("Payback (undiscounted, post-tax)", "Gearing achieved", "Binding constraint", "Project NPV at WACC, post-tax", "Equity NPV at cost of equity"):
    print("   ", k, got[k])
sn = wb["Sensitivity"]
print("sensitivity base check:", sn["D19"].value)
errs = [(s.title, c.coordinate, c.value) for s in wb.worksheets for row in s.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("#")]
print("error cells:", errs[:10] or "none")
sys.exit(0 if ok and not errs else 1)
