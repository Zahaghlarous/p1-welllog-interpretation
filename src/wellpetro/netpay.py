"""Reservoir and pay flags, and zone summaries."""
import pandas as pd


def pay_flags(vsh, phie, sw, vsh_cut, phi_cut, sw_cut):
    """Returns (reservoir, pay). Reservoir: Vsh and porosity cutoffs. Pay: reservoir and Sw cutoff."""
    res = (vsh < vsh_cut) & (phie > phi_cut)
    return res, res & (sw < sw_cut)


def summarise(df, top, base, step):
    """Gross, net reservoir, net pay, N/G and pay-averaged properties for top..base (m MD).

    Needs columns RES, PAY, PHIE, SW, VSH. Thickness = sample count x step.
    """
    z = df.loc[top:base]
    pay = z[z.PAY]
    gross = len(z) * step
    return pd.Series({
        "top_m": top, "base_m": base, "gross_m": gross,
        "net_res_m": z.RES.sum() * step, "net_pay_m": len(pay) * step,
        "N/G_pay": len(pay) * step / gross,
        "phi_avg_pay": pay.PHIE.mean(), "sw_avg_pay": pay.SW.mean(), "vsh_avg_pay": pay.VSH.mean(),
        "phi_h_m": (pay.PHIE * step).sum(), "hc_pore_thickness_m": (pay.PHIE * (1 - pay.SW) * step).sum(),
    })
