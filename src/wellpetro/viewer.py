"""Interactive plots for the web page. Each function returns a plotly Figure. Needs plotly (the "app" extra).

colours: {zone name: colour}. Every plot uses it, so one zone has one colour everywhere.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go

WATER, WATER_COLOUR = "Water sand", "#0072B2"
ZONE_COLOURS = ["#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"]    # Okabe-Ito, safe for colour-blind readers
LOG_SCALE = ["RDEP"]
# left and right edge of each curve's track, as on a paper log (NPHI runs backwards)
RANGES = pd.DataFrame.from_dict({
    "GR": ("gAPI", 0.0, 120.0), "CALI": ("in", 6.0, 18.0), "BS": ("in", 6.0, 18.0), "RDEP": ("ohm.m", 0.2, 2000.0),
    "RHOB": ("g/cc", 1.65, 2.65), "NPHI": ("v/v", 0.60, 0.0),
    "VSH": ("v/v", 0.0, 1.0), "PHIE": ("v/v", 0.0, 1.0), "SW": ("v/v", 0.0, 1.0),
}, orient="index", columns=["unit", "left", "right"]).rename_axis("curve")
TRACKS = [["GR", "CALI", "BS"], ["RDEP"], ["RHOB", "NPHI"], ["VSH", "PHIE"], ["SW"]]
COLOURS = {"GR": "green", "CALI": "black", "BS": "grey", "RDEP": "black", "RHOB": "red", "NPHI": "blue",
           "VSH": "olive", "PHIE": "blue", "SW": "darkcyan"}


def groups(df, p, colours):
    """(name, colour, samples) for each zone and then the water sand."""
    for name, (top, base) in p["zones"].items():
        yield name, colours[name], df.loc[top:base]
    yield WATER, WATER_COLOUR, df.loc[p["water_top"]:p["water_base"]]


def bad_ranges(ranges):
    """Names of the curves whose left and right edges cannot be used."""
    bad = ranges.left.isna() | ranges.right.isna() | (ranges.left == ranges.right)
    bad |= ranges.index.isin(LOG_SCALE) & (ranges[["left", "right"]] <= 0).any(axis=1)
    return list(ranges.index[bad])


def position(values, curve, ranges):
    """Where values fall across the track: 0 is the left edge, 1 the right edge."""
    left, right = ranges.loc[curve, ["left", "right"]].astype(float)
    if curve in LOG_SCALE:
        values = np.log10(pd.Series(values, dtype=float).where(lambda v: v > 0))
        left, right = np.log10(left), np.log10(right)
    return (values - left) / (right - left)


def shading(left, right, where, depth):
    """x and y of the area between left and right where `where` is True: one closed shape per interval, gaps between."""
    left, right = (np.broadcast_to(np.asarray(v, dtype=float), len(depth)) for v in (left, right))
    where = np.asarray(where, dtype=bool)
    half = (depth[1] - depth[0]) / 2 if len(depth) > 1 else 0    # so that one sample is still visible
    x, y = [], []
    for run in np.split(np.arange(len(depth)), np.flatnonzero(np.diff(where)) + 1):
        if len(run) and where[run[0]]:
            i = [run[0], *run, run[-1]]
            d = [depth[run[0]] - half, *depth[run], depth[run[-1]] + half]
            x += [*left[i], *right[i[::-1]], None]
            y += [*d, *d[::-1], None]
    return x, y


def log_view(df, tops, p, colours, lo, hi, ranges=RANGES):
    """Log tracks that share one depth axis. The Vsh, porosity, Sw and pay tracks appear once df has those curves."""
    s = df.loc[lo:hi]
    depth = s.index.to_numpy()
    tracks = [t for t in TRACKS if t[0] in s]
    at = {c: position(s[c], c, ranges) for t in tracks for c in t}
    fig = go.Figure()

    def fill(track, colour, label, *area):
        x, y = shading(*area, depth)
        fig.add_scatter(x=x, y=y, xaxis=f"x{track}", yaxis="y", mode="lines", line_width=0, fill="toself",
                        fillcolor=colour, name=label, hoverinfo="skip")

    fill(3, "rgba(255,230,0,0.6)", "Gas crossover", at["RHOB"], at["NPHI"], at["NPHI"] > at["RHOB"])
    if "PAY" in s:
        fill(1, "rgba(220,0,0,0.6)", "Bad hole", 0.94, 1, s.BADHOLE)
        fill(4, "rgba(128,128,0,0.4)", "Vsh", position(0, "VSH", ranges), at["VSH"], s.VSH.notna())
        fill(5, "rgba(214,39,40,0.35)", "Pay", 0, 1, s.PAY)

    gap = 0.012
    width = (1 - gap * (len(tracks) - 1)) / len(tracks)
    for i, track in enumerate(tracks, 1):
        start = (i - 1) * (width + gap)
        left, right = ranges.loc[track[0], ["left", "right"]].astype(float)
        if track[0] in LOG_SCALE:    # a line at each power of ten
            tens = np.arange(np.floor(np.log10(min(left, right))), np.ceil(np.log10(max(left, right))) + 1)
            grid = position(10.0 ** tens, track[0], ranges)
        else:
            grid = [0, 0.25, 0.5, 0.75, 1]
        fig.update_layout({f"xaxis{i}": dict(domain=[start, min(start + width, 1)], anchor="y", range=[0, 1],
                                             fixedrange=True, tickvals=list(grid), showticklabels=False, mirror=True,
                                             showline=True, linecolor="black", zeroline=False)})
        for row, c in enumerate(reversed(track)):
            unit, left, right = ranges.loc[c]
            fig.add_scatter(x=at[c], y=depth, xaxis=f"x{i}", yaxis="y", mode="lines", name=c, showlegend=False,
                            line=dict(color=COLOURS[c], width=1, dash="dot" if c == "BS" else "solid"),
                            customdata=s[c], hovertemplate=f"{c} %{{customdata:.4~g}} {unit}<extra></extra>")
            for x, text, anchor in [(0, f"{left:g}", "left"), (0.5, f"{c} ({unit})", "center"),
                                    (1, f"{right:g}", "right")]:
                fig.add_annotation(x=x, y=1, xref=f"x{i} domain" if i > 1 else "x domain", yref="paper", xanchor=anchor, yanchor="bottom",
                                   yshift=3 + 15 * row, text=text, showarrow=False,
                                   font=dict(color=COLOURS[c], size=11))

    for name, colour, z in groups(s, p, colours):
        if len(z):
            fig.add_shape(type="rect", xref="paper", x0=0, x1=1, y0=z.index[0], y1=z.index[-1], layer="below",
                          fillcolor=colour, opacity=0.25, line_width=0)
            fig.add_annotation(text=name, xref="paper", x=1, xanchor="right", y=z.index[0], yanchor="top",
                               showarrow=False, bgcolor="rgba(255,255,255,0.8)", font=dict(size=12, color="black"))
    for t in tops[tops.top_md_m.between(lo, hi)].itertuples():
        fig.add_shape(type="line", xref="paper", x0=0, x1=1, y0=t.top_md_m, y1=t.top_md_m,
                      line=dict(color="black", width=0.8, dash="dash"),
                      label=dict(text=t.formation, textposition="start", yanchor="bottom", font_size=10))
    fig.update_yaxes(title="Depth (m MD)", range=[hi, lo], hoverformat=".2f", showspikes=True, spikemode="across",
                     spikesnap="cursor", spikethickness=1, spikecolor="black", spikedash="solid")
    # hoversubplots="axis": pointing at one track gives the values of all of them
    fig.update_layout(template="plotly_white", height=850, margin=dict(l=60, r=10, t=60, b=40), dragmode="pan",
                      hovermode="y unified", hoversubplots="axis", uirevision=f"{lo} {hi}",
                      legend=dict(orientation="h", y=-0.01, yanchor="top"))
    return fig


def gr_histogram(df, p, colours, lo, hi):
    """GR from lo to hi, stacked by zone, with the clean and shale picks marked."""
    s = df.loc[lo:hi]
    rest = pd.Series(True, index=s.index)
    fig = go.Figure()
    bars = []
    for name, colour, z in groups(s, p, colours):
        bars.append((name, colour, z.GR))
        rest[z.index] = False
    for name, colour, gr in [*bars, ("Other depths", "lightgrey", s.GR[rest])]:
        fig.add_histogram(x=gr.dropna(), name=name, marker_color=colour, xbins=dict(start=0, size=2), autobinx=False)
    for key, label in [("gr_clean", "GR clean"), ("gr_shale", "GR shale")]:
        fig.add_vline(x=p[key], line_dash="dash", annotation_text=label)
    fig.update_layout(template="plotly_white", barmode="stack", height=400, margin_t=40, xaxis_title="GR (gAPI)",
                      yaxis_title="Samples", legend=dict(orientation="h", y=-0.2, yanchor="top"))
    return fig


def zone_points(fig, df, p, colours, x, y):
    """Add one cloud of points per zone; pointing at a sample shows its depth."""
    for name, colour, z in groups(df, p, colours):
        z = z.dropna(subset=[x, y])
        fig.add_scatter(x=z[x], y=z[y], mode="markers", name=name, customdata=np.c_[z.index, z.VSH],
                        marker=dict(color=colour, size=5, opacity=0.6),
                        hovertemplate=f"%{{customdata[0]:.2f}} m<br>{x} %{{x:.3f}}<br>{y} %{{y:.4~g}}"
                                      "<br>Vsh %{customdata[1]:.2f}")
    fig.update_layout(template="plotly_white", height=550, margin=dict(t=20, r=20), legend=dict(orientation="h", y=-0.15, yanchor="top"))


def nd_crossplot(df, p, colours):
    """NPHI-RHOB crossplot coloured by zone, with the clean sandstone line and the shale point."""
    fig = go.Figure()
    zone_points(fig, df, p, colours, "NPHI", "RHOB")
    fig.add_scatter(x=[0, 1], y=[p["rho_ma"], p["rho_fl"]], mode="lines", line_color="red", name="Clean sandstone line")
    fig.add_scatter(x=[p["nphi_sh"]], y=[p["rho_sh"]], mode="markers", name="Shale point",
                    marker=dict(color="black", symbol="square", size=10))
    fig.update_xaxes(title="NPHI (v/v)", range=[-0.05, 0.6])
    fig.update_yaxes(title="RHOB (g/cc)", range=[2.8, 1.6])
    return fig


def pickett_plot(df, p, colours, rw):
    """RDEP against PHIE on log-log axes, coloured by zone, with Sw = 100%, 50% and 20% lines."""
    fig = go.Figure()
    zone_points(fig, df[df.PHIE > 0.02], p, colours, "PHIE", "RDEP")
    phi = np.logspace(-2, 0, 50)
    for sw, dash in [(1.0, "solid"), (0.5, "dash"), (0.2, "dot")]:
        fig.add_scatter(x=phi, y=p["a"] * rw / (phi ** p["m"] * sw ** p["n"]), mode="lines", name=f"Sw = {sw:.0%}",
                        line=dict(color="black", dash=dash, width=1), hoverinfo="skip")
    fig.update_xaxes(title="PHIE (v/v)", type="log", range=[-2, 0], dtick=1)
    fig.update_yaxes(title="RDEP (ohm.m)", type="log", range=[-1, 3.5], dtick=1)
    return fig
