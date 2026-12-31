"""Standard plots. Each function returns a matplotlib Figure; saving and showing is up to the caller."""
import matplotlib.pyplot as plt
import numpy as np


def draw_tops(ax, tops, lo, hi, label=False):
    """Dashed line at each formation top between lo and hi (m MD). tops: DataFrame from read_tops."""
    for _, t in tops.iterrows():
        if lo <= t.top_md_m <= hi:
            ax.axhline(t.top_md_m, color="k", lw=0.6, ls="--")
            if label:
                ax.text(ax.get_xlim()[0], t.top_md_m, " " + t.formation, va="bottom", fontsize=7)


def quick_look(df, tops, p, lo, hi):
    """GR and RDEP with the reservoir zones (yellow) and water sand (blue) shaded."""
    s = df.loc[lo:hi]
    fig, ax = plt.subplots(1, 2, figsize=(7, 9), sharey=True)
    ax[0].plot(s.GR, s.index, "g", lw=0.7); ax[0].set_xlim(0, 120); ax[0].set_xlabel("GR (gAPI)")
    ax[1].semilogx(s.RDEP, s.index, "k", lw=0.7); ax[1].set_xlim(0.2, 2000); ax[1].set_xlabel("RDEP (ohm.m)")
    ax[0].set_ylim(hi, lo); ax[0].set_ylabel("Depth (m MD)")
    draw_tops(ax[0], tops, lo, hi, label=True); draw_tops(ax[1], tops, lo, hi)
    top, base = next(iter(p["zones"].values()))
    for a in ax:
        a.axhspan(top, base, color="gold", alpha=0.25)
        a.axhspan(p["water_top"], p["water_base"], color="tab:blue", alpha=0.15)
    fig.suptitle("Quick look: reservoir (yellow) and water sand (blue)")
    fig.tight_layout()
    return fig


def gr_histogram(gr, gr_clean, gr_shale, label="GR (gAPI)"):
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.hist(gr.dropna(), bins=80, color="tab:green", alpha=0.7)
    for v, lab in [(gr_clean, "GR clean"), (gr_shale, "GR shale")]:
        ax.axvline(v, color="k", ls="--"); ax.text(v, ax.get_ylim()[1] * 0.9, " " + lab)
    ax.set_xlabel(label); ax.set_ylabel("Samples")
    return fig


def nd_crossplot(df, p, lo, hi, title=""):
    """NPHI-RHOB crossplot coloured by Vsh, with the clean sandstone line, the shale point and the first zone."""
    s = df.loc[lo:hi].dropna(subset=["NPHI", "RHOB"])
    fig, ax = plt.subplots(figsize=(6.5, 6))
    sc = ax.scatter(s.NPHI, s.RHOB, c=s.VSH, cmap="viridis_r", s=4, vmin=0, vmax=1)
    ax.plot([0, 1], [p["rho_ma"], p["rho_fl"]], "r-", lw=1.5, label="clean sandstone line")
    ax.plot(p["nphi_sh"], p["rho_sh"], "ks", ms=9, label="shale point")
    name, (top, base) = next(iter(p["zones"].items()))
    z = df.loc[top:base]
    ax.scatter(z.NPHI, z.RHOB, facecolors="none", edgecolors="orange", s=10, lw=0.5, label=name)
    ax.set_xlim(-0.05, 0.6); ax.set_ylim(2.8, 1.6)
    ax.set_xlabel("NPHI (v/v)"); ax.set_ylabel("RHOB (g/cc)"); ax.legend(loc="lower left")
    fig.colorbar(sc, label="Vsh"); ax.set_title(title)
    return fig


def pickett_plot(df, p, rw, lo, hi, title=""):
    """RDEP against PHIE on log-log axes, with Sw = 100%, 50% and 20% lines."""
    r = df.loc[lo:hi].dropna(subset=["PHIE", "RDEP"])
    r = r[r.PHIE > 0.02]
    phi_line = np.logspace(-2, 0, 50)
    fig, ax = plt.subplots(figsize=(6.5, 6))
    sc = ax.scatter(r.PHIE, r.RDEP, c=r.VSH, cmap="viridis_r", s=4, vmin=0, vmax=1)
    for sw, ls in [(1.0, "-"), (0.5, "--"), (0.2, ":")]:
        ax.plot(phi_line, p["a"] * rw / (phi_line ** p["m"] * sw ** p["n"]), "b" + ls, lw=1, label=f"Sw = {sw:.0%}")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.01, 1); ax.set_ylim(0.1, 3000)
    ax.set_xlabel("PHIE (v/v)"); ax.set_ylabel("RDEP (ohm.m)"); ax.legend()
    fig.colorbar(sc, label="Vsh"); ax.set_title(title)
    return fig


def log_plot(df, tops, lo, hi, title=""):
    """Five tracks: GR + CALI/BS/bad hole, RDEP, RHOB + NPHI (gas crossover), Vsh + PHIE, Sw + pay."""
    s = df.loc[lo:hi]
    fig, ax = plt.subplots(1, 5, figsize=(15, 11), sharey=True)

    ax[0].plot(s.GR, s.index, "g", lw=0.8, label="GR")
    ax[0].set_xlim(0, 120); ax[0].set_xlabel("GR (gAPI)")
    t0 = ax[0].twiny(); t0.plot(s.CALI, s.index, "k", lw=0.6, label="CALI"); t0.plot(s.BS, s.index, "k:", lw=0.8, label="BS")
    t0.set_xlim(6, 18); t0.set_xlabel("CALI, BS (in)")
    t0.fill_betweenx(s.index, 6, 7, where=s.BADHOLE, color="red", alpha=0.6, step="mid")

    ax[1].semilogx(s.RDEP, s.index, "k", lw=0.8); ax[1].set_xlim(0.2, 2000); ax[1].set_xlabel("RDEP (ohm.m)")

    ax[2].plot(s.RHOB, s.index, "r", lw=0.8); ax[2].set_xlim(1.65, 2.65); ax[2].set_xlabel("RHOB (g/cc)", color="r")
    t2 = ax[2].twiny(); t2.plot(s.NPHI, s.index, "b", lw=0.8); t2.set_xlim(0.60, 0.0); t2.set_xlabel("NPHI (v/v)", color="b")
    nphi_on_rhob = 1.65 + (0.60 - s.NPHI) / 0.60 * (2.65 - 1.65)    # NPHI rescaled onto the RHOB axis
    ax[2].fill_betweenx(s.index, s.RHOB, nphi_on_rhob, where=nphi_on_rhob > s.RHOB, color="yellow", alpha=0.6, label="gas crossover")

    ax[3].fill_betweenx(s.index, 0, s.VSH, color="tab:olive", alpha=0.6, label="Vsh")
    ax[3].plot(s.PHIE, s.index, "b", lw=0.8, label="PHIE")
    ax[3].set_xlim(0, 1); ax[3].set_xlabel("Vsh, PHIE (v/v)"); ax[3].legend(loc="lower right", fontsize=8)

    ax[4].plot(s.SW, s.index, "c", lw=0.8)
    ax[4].fill_betweenx(s.index, 0, 1, where=s.PAY, color="tab:red", alpha=0.35, step="mid", label="pay")
    ax[4].set_xlim(0, 1); ax[4].set_xlabel("Sw (v/v)"); ax[4].legend(loc="lower right", fontsize=8)

    ax[0].set_ylim(hi, lo); ax[0].set_ylabel("Depth (m MD)")
    for a in ax:
        draw_tops(a, tops, lo, hi)
    for _, t in tops.iterrows():
        if lo <= t.top_md_m <= hi:
            ax[0].text(1, t.top_md_m, t.formation, fontsize=7, va="bottom")
    fig.suptitle(title, y=1.0)
    fig.tight_layout()
    return fig
