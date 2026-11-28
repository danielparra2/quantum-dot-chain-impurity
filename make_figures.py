#!/usr/bin/env python3
"""Reproduce the thesis figures 9-19 from ``data/eigenvalues.csv``.

Run from the repository root:

    python make_figures.py

The outputs are written to ``figures/generated/`` with the thesis figure
numbers in their names.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.transforms import blended_transform_factory

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "eigenvalues.csv"
OUT = ROOT / "figures" / "generated"
AUX_MOMENTO = ROOT / "figures" / "aux" / "momento"
AUX_VON = ROOT / "figures" / "aux" / "von_neumann"

IMG_DIR = str(AUX_MOMENTO)
IMG_DIR_VON = str(AUX_VON)

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.titleweight": "semibold",
        "axes.labelweight": "normal",
        "xtick.labelsize": 13,
        "ytick.labelsize": 13,
        "axes.labelsize": 14,
        "axes.titlesize": 14,
    }
)

SOURCES = [
    "caso1.txt", "caso2_2.txt", "caso3.txt",
    "c1_F.txt", "c2_2_F.txt", "c3_F.txt",
    "EvsxiR5=10d-10.txt", "EvsxiR5=10d0.txt", "EvsxiR5=10d10.txt",
    "EvsxiR5=50d-10.txt", "EvsxiR5=50d0.txt", "EvsxiR5=50d10.txt",
    "EvsR5sind-10.txt", "EvsR5sind0.txt", "EvsR5sind10.txt",
    "EvsR5xi=0d-10.txt", "EvsR5xi=0d0.txt", "EvsR5xi=0d10.txt",
    "EvsR5xi=R5d-10.txt", "EvsR5xi=R5d0.txt", "EvsR5xi=R5d10.txt",
    "AEvsF_R10_d_-10.txt", "AEvsF_R10_d_0.txt", "AEvsF_R10_d_10.txt",
    "AEvsF_R50_d_-10.txt", "AEvsF_R50_d_0.txt", "AEvsF_R50_d_10.txt",
]


def load_case(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """Return ``X`` plus one ``VP_n`` column per mode for one source file."""
    sub = df[df["source_file"] == source]
    if sub.empty:
        raise ValueError(f"no rows for {source}")
    unit = sub["sweep_unit"].iloc[0]
    table = sub.pivot(index="sweep_value", columns="mode", values="E_eV").sort_index()
    table.columns = [f"VP_{int(column)}" for column in table.columns]
    table = table.reset_index().rename(columns={"sweep_value": "X"})
    if unit == "nm":
        table["X"] = table["X"] / 1e9
    return table


def estilizar(ax):
    ax.grid(False)
    for spine in ["top", "right", "left", "bottom"]:
        ax.spines[spine].set_visible(True)
        ax.spines[spine].set_linewidth(1.2)
        ax.spines[spine].set_color("#333333")
    ax.tick_params(axis="both", which="both", length=0, colors="#333333", labelleft=True)
    return ax


def _limpio(val):
    return f"{val:.6f}".rstrip("0").rstrip(".")


def fmt_mev(v, pos=None):
    val = v * 1000
    if abs(val - round(val)) < 1e-6:
        return str(int(round(val)))
    return _limpio(val)


def recortar_orbital(img, pad=5):
    tiene_alpha = img.ndim == 3 and img.shape[2] == 4 and bool((img[:, :, 3] < 0.99).any())
    if tiene_alpha:
        mask = img[:, :, 3] > 0.01
    else:
        rgb = img[:, :, :3]
        corner = rgb[0, 0]
        mask = np.abs(rgb - corner).sum(axis=2) > 0.02
    ys, xs = np.where(mask)
    if len(ys) == 0:
        return img
    h, w = img.shape[:2]
    y0 = max(0, ys.min() - pad)
    y1 = min(h, ys.max() + 1 + pad)
    x0 = max(0, xs.min() - pad)
    x1 = min(w, xs.max() + 1 + pad)
    return img[y0:y1, x0:x1]


def recortar_puntos(img, pad=15):
    al = img[:, :, 3]
    op = al > 0.01
    if not op.any():
        return img
    lum = img[:, :, :3].mean(axis=2)
    dark = op & (lum < 0.35)
    h, w = dark.shape
    filas_largas = dark.sum(axis=1) > 0.5 * max(1, op.sum(axis=1).max())
    cols_largas = dark.sum(axis=0) > 0.5 * max(1, op.sum(axis=0).max())
    core = dark.copy()
    core[filas_largas, :] = False
    core[:, cols_largas] = False
    ys, xs = np.where(core)
    if len(ys) == 0:
        ys, xs = np.where(dark)
    y0 = max(0, ys.min() - pad)
    y1 = min(h, ys.max() + 1 + pad)
    x0 = max(0, xs.min() - pad)
    x1 = min(w, xs.max() + 1 + pad)
    return img[y0:y1, x0:x1]


def pendiente_forzada(x, y, x0, y0):
    return np.sum((x - x0) * (y - y0)) / np.sum((x - x0) ** 2)


def _save(fig, name):
    path = OUT / name
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  {path.relative_to(ROOT)}")


def fig09(D):
    """Thesis figure 9: uniform chain, energy vs impurity position."""
    xinf = [-130, -152, -182]
    xsup = [130, 152, 182]
    yinf = -0.022
    ysup = 0.005
    xi1_inf, xi1_sup = -130, 130
    yinfa1, ysupa1 = -0.02144, -0.0210

    casos = [
        {"df": D["caso3.txt"], "titulo": "a) d = -10 nm"},
        {"df": D["caso1.txt"], "titulo": "b) d = 0 nm"},
        {"df": D["caso2_2.txt"], "titulo": "c) d = 10 nm"},
    ]
    k_cols = D["caso1.txt"].columns[1:11]
    colors = plt.get_cmap("viridis")(np.linspace(0.15, 0.85, len(k_cols)))

    fig = plt.figure(figsize=(12, 14), dpi=150)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.8, 1])
    ax_a = fig.add_subplot(gs[0, :])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1], sharey=ax_b)
    axs = [ax_a, ax_b, ax_c]
    etiquetas_estados = [rf"$\lambda_{{{i}}}$" for i in range(1, len(k_cols) + 1)]

    for idx, caso in enumerate(casos):
        ax = axs[idx]
        df_actual = caso["df"]
        xi_nm = df_actual["X"] * 1e9
        for i, col in enumerate(k_cols, start=1):
            ax.plot(xi_nm, df_actual[col], color=colors[i - 1], lw=2.5, alpha=0.95,
                    solid_capstyle="round")
        if idx == 0:
            ax_inset = ax.inset_axes([0.35, 0.18, 0.30, 0.32])
            first_state_col = k_cols[0]
            ax_inset.plot(xi_nm, df_actual[first_state_col], color=colors[0],
                          lw=1.5, alpha=0.95, solid_capstyle="round")
            ax_inset.set_title(r"$\mathbf{a_1}$) Oscilaciones primer estado",
                               fontsize=10, pad=3)
            ax_inset.set_ylim(yinfa1, ysupa1)
            ax_inset.set_xlim(xi1_inf, xi1_sup)
            ax_inset.yaxis.set_major_locator(MaxNLocator(nbins=5))
            ax_inset.yaxis.set_major_formatter(FuncFormatter(fmt_mev))
            ax_inset.spines[["top", "right", "bottom", "left"]].set_visible(True)
            ax_inset.spines[["top", "right", "bottom", "left"]].set_color("black")
            ax_inset.spines[["top", "right", "bottom", "left"]].set_linewidth(0.8)
            ax_inset.tick_params(axis="both", labelsize=10)
            red_puntos = [
                {"xi": -110, "off": (10, 24), "ha": "left"},
                {"xi": 0, "off": (0, 26), "ha": "center"},
                {"xi": 25, "off": (0, 24), "ha": "center"},
            ]
            for p in red_puntos:
                j = (df_actual["X"] * 1e9 - p["xi"]).abs().idxmin()
                y_pt = df_actual.loc[j, first_state_col]
                x_pt = df_actual.loc[j, "X"] * 1e9
                ax_inset.scatter(x_pt, y_pt, s=110, color="red", edgecolor="white",
                                 linewidth=1.3, zorder=5)
                ax_inset.annotate(rf"$x_i = {p['xi']}$", xy=(x_pt, y_pt),
                                  xytext=p["off"], textcoords="offset points",
                                  ha=p["ha"], va="center", fontsize=12, color="red",
                                  fontweight="bold")
        if xinf[idx] is not None:
            ax.set_xlim(xinf[idx], xsup[idx])
        ax.set_ylim(yinf, ysup)
        ax.set_title(caso["titulo"], fontsize=14, pad=10)
        ax = estilizar(ax)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(True)
            ax.spines[spine].set_linewidth(1.2)
            ax.spines[spine].set_color("#333333")
        ax.tick_params(axis="x", pad=7)

    axs[0].set_ylabel(r"$\mathbf{Energía (meV)}$", fontsize=14)
    axs[1].set_ylabel(r"$\mathbf{Energía (meV)}$", fontsize=14)
    axs[2].set_ylabel(r"$\mathbf{Energía (meV)}$", fontsize=14)
    for _ax in axs:
        _ax.yaxis.set_major_formatter(FuncFormatter(fmt_mev))
    axs[0].set_xlabel(r"$\mathbf{x_i\ (nm)}$", fontsize=14)
    axs[1].set_xlabel(r"$\mathbf{x_i\ (nm)}$", fontsize=14)
    axs[2].set_xlabel(r"$\mathbf{x_i\ (nm)}$", fontsize=14)

    lines = [Line2D([0], [0], color=c, lw=2.5) for c in colors]
    fig.legend(lines, etiquetas_estados, title="Estados", title_fontsize="10",
               loc="upper left", bbox_to_anchor=(0.91, 0.88), frameon=True,
               facecolor="white", edgecolor="gray")
    fig.suptitle("Energía vs posición de la impureza para diferentes d",
                 fontsize=18, weight="semibold", y=0.96)
    plt.subplots_adjust(top=0.90, bottom=0.14, left=0.08, right=0.90,
                        hspace=0.18, wspace=0.32)

    fig.canvas.draw()
    _res = fig.canvas.get_renderer()
    for ax, _caso in zip(axs, casos):
        _df = _caso["df"]
        minimo = min(_df[c].min() for c in k_cols)
        _bbox = ax.xaxis.label.get_window_extent(_res)
        _y_fig = fig.transFigure.inverted().transform(
            (_bbox.x0, (_bbox.y0 + _bbox.y1) / 2)
        )[1]
        _t_min = blended_transform_factory(ax.transAxes, fig.transFigure)
        ax.text(0.0, _y_fig, f"Mín: {int(minimo * 1000 * 100) / 100:.2f}",
                fontsize=10, color="black", ha="left", va="center",
                transform=_t_min)

    _save(fig, "fig09_uniform_impurity_position.png")


def _xi_scan(D, sources, title, out, xinf, xsup, yinf, ysup, inset_limits):
    xi1_inf, xi1_sup, yinfa1, ysupa1 = inset_limits
    casos = [
        {"df": D[sources[0]], "titulo": "a) d = -10 nm"},
        {"df": D[sources[1]], "titulo": "b) d = 0 nm"},
        {"df": D[sources[2]], "titulo": "c) d = 10 nm"},
    ]
    k_cols = D["caso1.txt"].columns[1:11]
    colors = plt.get_cmap("viridis")(np.linspace(0.15, 0.85, len(k_cols)))

    fig = plt.figure(figsize=(12, 14), dpi=150)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.8, 1])
    ax_a = fig.add_subplot(gs[0, :])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1], sharey=ax_b)
    axs = [ax_a, ax_b, ax_c]
    etiquetas_estados = [rf"$\lambda_{{{i}}}$" for i in range(1, len(k_cols) + 1)]

    for idx, caso in enumerate(casos):
        ax = axs[idx]
        df_actual = caso["df"]
        xi_nm = df_actual["X"] * 1e9
        for i, col in enumerate(k_cols, start=1):
            ax.plot(xi_nm, df_actual[col], color=colors[i - 1], lw=2.5, alpha=0.95,
                    solid_capstyle="round")
        if idx == 0:
            ax_inset = ax.inset_axes([0.35, 0.18, 0.30, 0.32])
            first_state_col = k_cols[0]
            ax_inset.plot(xi_nm, df_actual[first_state_col], color=colors[0],
                          lw=1.5, alpha=0.95, solid_capstyle="round")
            ax_inset.set_title(r"$\mathbf{a_1}$) Oscilaciones primer estado",
                               fontsize=10, pad=3)
            ax_inset.set_ylim(yinfa1, ysupa1)
            ax_inset.set_xlim(xi1_inf, xi1_sup)
            ax_inset.yaxis.set_major_locator(MaxNLocator(nbins=5))
            ax_inset.yaxis.set_major_formatter(FuncFormatter(fmt_mev))
            ax_inset.spines[["top", "right", "bottom", "left"]].set_visible(True)
            ax_inset.spines[["top", "right", "bottom", "left"]].set_color("black")
            ax_inset.spines[["top", "right", "bottom", "left"]].set_linewidth(0.8)
            ax_inset.tick_params(axis="both", labelsize=10)
        ax.set_xlim(xinf[idx], xsup[idx])
        ax.set_ylim(yinf, ysup)
        ax.set_title(caso["titulo"], fontsize=14, pad=10)
        ax = estilizar(ax)
        ax.tick_params(axis="x", pad=7)

    axs[0].set_ylabel(r"$\mathbf{Energía (meV)}$", fontsize=14)
    axs[1].set_ylabel(r"$\mathbf{Energía (meV)}$", fontsize=14)
    axs[2].set_ylabel(r"$\mathbf{Energía (meV)}$", fontsize=14)
    for _ax in axs:
        _ax.yaxis.set_major_formatter(FuncFormatter(fmt_mev))
    axs[0].set_xlabel(r"$\mathbf{x_i\ (nm)}$", fontsize=14)
    axs[1].set_xlabel(r"$\mathbf{x_i\ (nm)}$", fontsize=14)
    axs[2].set_xlabel(r"$\mathbf{x_i\ (nm)}$", fontsize=14)

    fig.canvas.draw()
    _res = fig.canvas.get_renderer()
    for ax, caso in zip(axs, casos):
        df_actual = caso["df"]
        minimo = min(df_actual[c].min() for c in k_cols)
        _bbox = ax.xaxis.label.get_window_extent(_res)
        _y_fig = fig.transFigure.inverted().transform(
            (_bbox.x0, (_bbox.y0 + _bbox.y1) / 2)
        )[1]
        _t_min = blended_transform_factory(ax.transAxes, fig.transFigure)
        ax.text(0.0, _y_fig, f"Mín: {int(minimo * 1000 * 100) / 100:.2f}",
                fontsize=10, color="black", ha="left", va="center",
                transform=_t_min)

    lines = [Line2D([0], [0], color=c, lw=2.5) for c in colors]
    fig.legend(lines, etiquetas_estados, title="Estados", title_fontsize="10",
               loc="upper left", bbox_to_anchor=(0.91, 0.88), frameon=True,
               facecolor="white", edgecolor="gray")
    fig.suptitle(title, fontsize=18, weight="semibold", y=0.96)
    plt.subplots_adjust(top=0.90, bottom=0.14, left=0.08, right=0.90,
                        hspace=0.18, wspace=0.32)
    _save(fig, out)


def fig13(D):
    _xi_scan(
        D,
        ["EvsxiR5=10d-10.txt", "EvsxiR5=10d0.txt", "EvsxiR5=10d10.txt"],
        r"Energia vs $\mathbf{x_i}$ con $\mathbf{R_5=10}$ nm",
        "fig13_nonuniform_impurity_R5-10.png",
        [-132, -155, -180], [90, 113, 132], -0.022, 0.005,
        (-120, 75, -0.0215, -0.0210),
    )


def fig14(D):
    _xi_scan(
        D,
        ["EvsxiR5=50d-10.txt", "EvsxiR5=50d0.txt", "EvsxiR5=50d10.txt"],
        r"Energia vs $\mathbf{x_i}$ con $\mathbf{R_5=50}$ nm",
        "fig14_nonuniform_impurity_R5-50.png",
        [-132, -155, -180], [171, 193, 215], -0.022, 0.0035,
        (-130, 160, -0.02145, -0.021),
    )


def fig10(D):
    xinf = [-1, -1, -1]
    xsup = [3.0, 2.7, 2.5]
    yinf = [-0.03, -0.03, -0.03]
    ysup = [0.004, 0.004, 0.005]
    casos_a = [
        {"df": D["c3_F.txt"], "titulo": "a) d = -10 nm"},
        {"df": D["c1_F.txt"], "titulo": "b) d = 0 nm"},
        {"df": D["c2_2_F.txt"], "titulo": "c) d = 10 nm"},
    ]
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.0), dpi=150)
    for idx, caso in enumerate(casos_a):
        ax = axs[idx]
        df_actual = caso["df"]
        k_act = df_actual.columns[1:]
        colors_act = plt.get_cmap("viridis")(np.linspace(0.15, 0.85, len(k_act)))
        for i, col in enumerate(k_act, start=1):
            ax.plot(df_actual["X"], df_actual[col], color=colors_act[i - 1],
                    lw=2.5, alpha=0.95, linestyle=":", solid_capstyle="round")
        ax.set_xlabel(r"$\mathbf{F\ \left(\frac{kV}{cm}\right)}$")
        ax.set_ylabel(r"$\mathbf{Energía\ (meV)}$")
        ax.yaxis.set_major_formatter(FuncFormatter(fmt_mev))
        ax.set_xlim(xinf[idx], xsup[idx])
        ax.set_ylim(yinf[idx], ysup[idx])
        ax.set_title(caso["titulo"], fontsize=14, pad=10)
        ax = estilizar(ax)
        ax.tick_params(axis="x", pad=7)
    fig.suptitle("Energía vs campo eléctrico (cadena uniforme)",
                 fontsize=18, weight="semibold")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    _save(fig, "fig10_uniform_electric_field.png")


def _dipole_panels(D, sources, images, p_table, out, title, decimals=3):
    casos_b = [
        {"df": D[sources[0]], "titulo": "a) d = -10 nm",
         "img_iz": images[0], "img_d": images[1], "etq": "a"},
        {"df": D[sources[1]], "titulo": "b) d = 0 nm",
         "img_iz": images[2], "img_d": images[3], "etq": "b"},
        {"df": D[sources[2]], "titulo": "c) d = 10 nm",
         "img_iz": images[4], "img_d": images[5], "etq": "c"},
    ]
    fig = plt.figure(figsize=(16, 10), dpi=150)
    gs = fig.add_gridspec(2, 6, height_ratios=[1.7, 0.24], hspace=0.30, wspace=0.35)
    for idx, caso in enumerate(casos_b):
        df_actual = caso["df"]
        f_all = np.array(df_actual["X"])
        col = df_actual.columns[1]
        e_all = np.array(df_actual[col])
        mask = (f_all >= -1.1) & (f_all <= 2.0)
        fm, em = f_all[mask], e_all[mask]
        i0 = int(np.argmax(em))
        f_quiebre = fm[i0]
        f1, e1 = fm[:i0 + 1], em[:i0 + 1]
        f2, e2 = fm[i0:], em[i0:]
        pendiente_forzada(f1, e1, f_quiebre, em[i0])
        pendiente_forzada(f2, e2, f_quiebre, em[i0])
        dkey = caso["titulo"].split("d = ")[1].replace(" nm", "")
        p1, p2 = p_table[dkey]
        pend1 = np.full_like(f_all, np.nan, dtype=float)
        pend2 = np.full_like(f_all, np.nan, dtype=float)
        pend1[np.isin(f_all, f1)] = p1
        pend2[np.isin(f_all, f2)] = p2

        ax = fig.add_subplot(gs[0, 2 * idx:2 * idx + 2])
        ax.plot(f_all, pend1, color="black", linestyle="-", lw=3)
        ax.plot(f_all, pend2, color="black", linestyle="--", lw=3)
        ax.axvline(f_quiebre, color="#4FC3F7", linestyle=":", lw=3)
        span = (p2 - p1) / 0.44
        ax.text(0.06, p1 + 0.02 * span, rf"$\mathbf{{p_1 = {p1:.{decimals}f}}}$ u.a.",
                transform=ax.get_yaxis_transform(), fontsize=16, color="black",
                ha="left", va="bottom")
        ax.text(0.94, p2 + 0.02 * span, rf"$\mathbf{{p_2 = {p2:.{decimals}f}}}$ u.a.",
                transform=ax.get_yaxis_transform(), fontsize=16, color="black",
                ha="right", va="bottom")
        ax.text(f_quiebre + 0.05, 0.45, rf"$\mathbf{{{f_quiebre:.3f}\ \frac{{kV}}{{cm}}}}$",
                transform=ax.get_xaxis_transform(), color="#2E75B6", fontsize=18,
                ha="left", va="center")
        ax.set_xlabel(r"$\mathbf{F\ \left(\frac{kV}{cm}\right)}$")
        if idx == 0:
            ax.set_ylabel(r"$\mathbf{P\ (u.a.)}$")
        ax.set_xlim(f_quiebre - 0.8, f_quiebre + 0.8)
        ylo = p1 - 0.28 * span
        yhi = p2 + 0.28 * span
        ax.set_ylim(ylo, yhi)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 5, 10]))
        ax = estilizar(ax)
        ax.tick_params(axis="x", pad=7)
        ax.set_title(caso["titulo"], fontsize=14, pad=10)

        orbitales = [(caso["img_d"], rf"$\mathbf{{{caso['etq']}_1}}$"),
                     (caso["img_iz"], rf"$\mathbf{{{caso['etq']}_2}}$")]
        for j, (img_nombre, etiqueta) in enumerate(orbitales):
            axo = fig.add_subplot(gs[1, 2 * idx + j])
            axo.imshow(recortar_orbital(mpimg.imread(f"{IMG_DIR}/{img_nombre}")),
                       aspect="auto")
            axo.axis("off")
            axo.set_title(etiqueta, fontsize=14, pad=2, loc="center")
            for spine in axo.spines.values():
                spine.set_visible(True)
                spine.set_color("#333333")
                spine.set_linewidth(1.2)

    if title:
        fig.suptitle(title, fontsize=18, weight="semibold")
    plt.tight_layout()
    _save(fig, out)


def fig11(D):
    _dipole_panels(
        D,
        ["c3_F.txt", "c1_F.txt", "c2_2_F.txt"],
        ["iz_d_-10.png", "d_d_-10.png", "i_d=0.png", "d_d=0.png", "i_d=10.png", "d_d=10.png"],
        {"-10": (-9.8934, 10.4221), "0": (-11.9967, 12.5312), "10": (-14.9987, 15.2961)},
        "fig11_uniform_dipole.png",
        "Momento dipolar inducido vs campo eléctrico (cadena uniforme)",
        decimals=2,
    )


def _r5_panel(D, dfs, out, title, yinf, ysup, with_zoom):
    xinf = [10, 10, 10]
    xsup = [60, 60, 60]
    k_cols = D["EvsR5sind0.txt"].columns[1:]
    n = len(k_cols)
    colors = plt.get_cmap("viridis")(np.linspace(0.15, 0.85, n))
    tits = ["a) d = -10 nm", "b) d = 0 nm", "c) d = 10 nm"]

    if with_zoom:
        fig = plt.figure(figsize=(16, 12), dpi=150)
        gs = fig.add_gridspec(2, 6, height_ratios=[1.6, 1.2], hspace=0.32)
        axs = [fig.add_subplot(gs[0, 2 * i:2 * i + 2]) for i in range(3)]
        axs[1].sharey(axs[0])
        axs[2].sharey(axs[0])
    else:
        fig, axs = plt.subplots(1, 3, figsize=(18, 6.5), dpi=150, sharey=True)

    for idx, (df_actual, t) in enumerate(zip(dfs, tits)):
        ax = axs[idx]
        xi_nm = df_actual["X"] * 1e9
        for i, col in enumerate(k_cols, start=1):
            ax.plot(xi_nm, df_actual[col], color=colors[i - 1], lw=2.5, alpha=0.95,
                    solid_capstyle="round")
        ax.set_xlim(xinf[idx], xsup[idx])
        ax.set_ylim(yinf, ysup)
        ax.set_title(t, fontsize=14, pad=10)
        ax = estilizar(ax)
        ax.tick_params(axis="x", pad=7)

    for ax in axs:
        ax.set_ylabel(r"$\mathbf{Energía (meV)}$", fontsize=14)
        ax.set_xlabel(r"$\mathbf{R_5\ (nm)}$", fontsize=14)
        ax.yaxis.set_major_formatter(FuncFormatter(fmt_mev))
        ax.tick_params(axis="y", labelleft=True)

    if with_zoom:
        ax_z = fig.add_subplot(gs[1, 1:5])
        dfz = dfs[0]
        x_z = dfz["X"] * 1e9
        col1, col2 = k_cols[0], k_cols[1]
        c1, c2 = colors[0], colors[20]
        ax_z.plot(x_z, dfz[col1], color=c1, lw=3, solid_capstyle="round")
        ax_z.plot(x_z, dfz[col2], color=c2, lw=3, solid_capstyle="round")
        ax_z.set_xlim(8.5, 60)
        ax_z.set_ylim(0.25e-3, 3.55e-3)
        ax_z.set_title(r"$\mathbf{a_1)}$ Zoom para el primer y segundo nivel $\mathbf{(d = -10\ nm)}$",
                       fontsize=14, pad=10)
        ax_z.set_xlabel(r"$\mathbf{R_5\ (nm)}$", fontsize=14)
        ax_z.set_ylabel(r"$\mathbf{Energía (meV)}$", fontsize=14)
        ax_z.yaxis.set_major_formatter(FuncFormatter(fmt_mev))
        ax_z = estilizar(ax_z)
        ax_z.tick_params(axis="x", pad=7)

        orbitales = [
            {"r5": 10, "nivel": col1, "img": "1_E1.png", "color": "#D62728"},
            {"r5": 10, "nivel": col2, "img": "1_E2.png", "color": "#D62728"},
            {"r5": 35, "nivel": col1, "img": "3.5_E1.png", "color": "#2CA02C"},
            {"r5": 35, "nivel": col2, "img": "3.5_E2.png", "color": "#2CA02C"},
            {"r5": 50, "nivel": col1, "img": "5_E1.png", "color": "#C736C1"},
            {"r5": 50, "nivel": col2, "img": "5_E2.png", "color": "#C736C1"},
        ]
        for orb in orbitales:
            r5 = orb["r5"]
            j = (x_z - r5).abs().idxmin()
            xp = x_z.loc[j]
            yp = dfz.loc[j, orb["nivel"]]
            ax_z.scatter(xp, yp, s=70, color=orb["color"], edgecolor="white",
                         linewidth=1.2, zorder=6)
            es_e1 = orb["nivel"] == col1
            dy = ({10: -0.38e-3, 35: -0.38e-3, 50: -0.22e-3}[r5] if es_e1
                  else {10: 0.25e-3, 35: 0.66e-3, 50: 0.10e-3}[r5])
            ya = yp + dy
            ha = 0.0 if r5 == 10 else (1.0 if r5 == 50 else 0.5)
            va = 1.0 if es_e1 else 0.0
            img = recortar_puntos(mpimg.imread(f"{IMG_DIR_VON}/{orb['img']}"))
            ab = AnnotationBbox(OffsetImage(img, zoom=0.20), (xp, ya),
                                xycoords="data", box_alignment=(ha, va),
                                frameon=True, pad=0.15,
                                bboxprops=dict(edgecolor=orb["color"], linewidth=1.4))
            ax_z.add_artist(ab)
            ax_z.annotate("", xy=(xp, yp), xytext=(xp, ya),
                          arrowprops=dict(arrowstyle="-|>", color=orb["color"],
                                          lw=2.0, shrinkA=2, shrinkB=2), zorder=5)

        leg_handles = [
            Line2D([0], [0], color=c1, lw=3, label=r"$\lambda_1$"),
            Line2D([0], [0], color=c2, lw=3, label=r"$\lambda_2$"),
            Line2D([0], [0], color="#D62728", lw=3, label=r"$R_5 = 10$ nm"),
            Line2D([0], [0], color="#2CA02C", lw=3, label=r"$R_5 = 35$ nm"),
            Line2D([0], [0], color="#C736C1", lw=3, label=r"$R_5 = 50$ nm"),
        ]
        ax_z.legend(handles=leg_handles, loc="upper center",
                    bbox_to_anchor=(0.5, -0.16), ncol=5, frameon=False, fontsize=12)
        fig.suptitle(title, fontsize=18, weight="semibold", y=0.98)
        plt.subplots_adjust(top=0.92, bottom=0.08, left=0.07, right=0.93, wspace=0.32)
    else:
        fig.canvas.draw()
        _res = fig.canvas.get_renderer()
        for ax, df_actual in zip(axs, dfs):
            minimo = min(df_actual[c].min() for c in k_cols)
            _bbox = ax.xaxis.label.get_window_extent(_res)
            _y_fig = fig.transFigure.inverted().transform(
                (_bbox.x0, (_bbox.y0 + _bbox.y1) / 2)
            )[1]
            _t_min = blended_transform_factory(ax.transAxes, fig.transFigure)
            ax.text(0.0, _y_fig, f"Mín: {int(minimo * 1000 * 100) / 100:.2f}",
                    fontsize=10, color="black", ha="left", va="center",
                    transform=_t_min)
        fig.suptitle(title, fontsize=18, weight="semibold", y=0.98)
        plt.subplots_adjust(top=0.85, bottom=0.14, left=0.08, right=0.90, wspace=0.32)

    _save(fig, out)


def fig15(D):
    _r5_panel(
        D,
        [D["EvsR5sind-10.txt"], D["EvsR5sind0.txt"], D["EvsR5sind10.txt"]],
        "fig15_nonuniform_R5_no_impurity.png",
        r"Energía vs $\mathbf{R_5}$ sin impureza",
        0.0, 0.01, True,
    )


def fig16(D):
    _r5_panel(
        D,
        [D["EvsR5xi=0d-10.txt"], D["EvsR5xi=0d0.txt"], D["EvsR5xi=0d10.txt"]],
        "fig16_nonuniform_R5_xi0.png",
        r"Energía vs $\mathbf{R_5}$ con impureza en $\mathbf{x_i=0}$",
        -0.022, 0.010, False,
    )


def fig17(D):
    _r5_panel(
        D,
        [D["EvsR5xi=R5d-10.txt"], D["EvsR5xi=R5d0.txt"], D["EvsR5xi=R5d10.txt"]],
        "fig17_nonuniform_R5_xiR5.png",
        r"Energia vs $\mathbf{R_5}$ con impureza en $\mathbf{x_i=R_5}$",
        -0.022, 0.010, False,
    )


def fig18a(D):
    _field_asym(D, ["AEvsF_R10_d_-10.txt", "AEvsF_R10_d_0.txt", "AEvsF_R10_d_10.txt"],
                "fig18a_nonuniform_field_R5-10.png",
                r"Energía vs campo eléctrico (cadena no uniforme $R_5=10$ nm)")


def fig18b(D):
    _field_asym(D, ["AEvsF_R50_d_-10.txt", "AEvsF_R50_d_0.txt", "AEvsF_R50_d_10.txt"],
                "fig18b_nonuniform_field_R5-50.png",
                r"Energía vs campo eléctrico (cadena no uniforme $R_5=50$ nm)")


def _field_asym(D, sources, out, title):
    xinf = [-1, -1, -1]
    xsup = [3.0, 2.7, 2.5]
    yinf = [-0.03, -0.03, -0.03]
    ysup = [0.004, 0.004, 0.005]
    casos_a = [
        {"df": D[sources[0]], "titulo": "d = -10 nm"},
        {"df": D[sources[1]], "titulo": "d = 0 nm"},
        {"df": D[sources[2]], "titulo": "d = 10 nm"},
    ]
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.0), dpi=150)
    for idx, caso in enumerate(casos_a):
        ax = axs[idx]
        df_actual = caso["df"]
        k_act = df_actual.columns[1:]
        colors_act = plt.get_cmap("viridis")(np.linspace(0.15, 0.85, len(k_act)))
        for i, col in enumerate(k_act, start=1):
            ax.plot(df_actual["X"], df_actual[col], color=colors_act[i - 1],
                    lw=2.5, alpha=0.95, linestyle=":", solid_capstyle="round")
        ax.set_xlabel(r"$\mathbf{F\ \left(\frac{kV}{cm}\right)}$")
        ax.set_ylabel(r"$\mathbf{Energía\ (meV)}$")
        ax.yaxis.set_major_formatter(FuncFormatter(fmt_mev))
        ax.set_xlim(xinf[idx], xsup[idx])
        ax.set_ylim(yinf[idx], ysup[idx])
        ax.set_title(caso["titulo"], fontsize=14, pad=10)
        ax = estilizar(ax)
        ax.tick_params(axis="x", pad=7)
    fig.suptitle(title, fontsize=18, weight="semibold")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    _save(fig, out)


def fig19a(D):
    _dipole_panels(
        D,
        ["AEvsF_R10_d_-10.txt", "AEvsF_R10_d_0.txt", "AEvsF_R10_d_10.txt"],
        ["i_R10_-10.png", "d_R10_-10.png", "i_R10_0.png", "d_R10_0.png",
         "i_R10_10.png", "d_R10_10.png"],
        {"-10": (-7.908, 10.522), "0": (-9.984, 11.757), "10": (-11.553, 14.501)},
        "fig19a_nonuniform_dipole_R5-10.png",
        r"Momento dipolar inducido vs campo eléctrico (cadena no uniforme $R_5=10$ nm)",
    )


def fig19b(D):
    _dipole_panels(
        D,
        ["AEvsF_R50_d_-10.txt", "AEvsF_R50_d_0.txt", "AEvsF_R50_d_10.txt"],
        ["i_R50-10.png", "d_R50-10.png", "i_R50_0.png", "d_R50_0.png",
         "i_R50_10.png", "d_R50_10.png"],
        {"-10": (-11.759, 10.498), "0": (-13.535, 12.533), "10": (-15.301, 14.278)},
        "fig19b_nonuniform_dipole_R5-50.png",
        r"Momento dipolar inducido vs campo eléctrico (cadena no uniforme $R_5=50$ nm)",
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA)
    D = {source: load_case(df, source) for source in SOURCES}
    print(f"{len(df):,} rows | {len(D)} datasets")
    print("figures:")
    fig09(D)
    fig10(D)
    fig11(D)
    fig13(D)
    fig14(D)
    fig15(D)
    fig16(D)
    fig17(D)
    fig18a(D)
    fig18b(D)
    fig19a(D)
    fig19b(D)


if __name__ == "__main__":
    main()
