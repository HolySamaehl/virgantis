from __future__ import annotations

import math
from pathlib import Path

from mmtir_two_state import MMTIR_TwoState


def linspace(start: float, stop: float, num: int) -> list[float]:
    if num < 2:
        return [start]
    step = (stop - start) / (num - 1)
    return [start + i * step for i in range(num)]


def save_svg_line_plot(
    path: Path,
    x: list[float],
    series: list[tuple[str, list[float], str]],
    title: str,
    x_label: str,
    y_label: str,
    width: int = 900,
    height: int = 420,
) -> None:
    margin_left, margin_right, margin_top, margin_bottom = 70, 20, 40, 55
    plot_w = width - margin_left - margin_right
    plot_h = height - margin_top - margin_bottom

    x_min, x_max = min(x), max(x)
    all_y = [v for _, ys, _ in series for v in ys]
    y_min, y_max = min(all_y), max(all_y)
    if y_min == y_max:
        y_min -= 1.0
        y_max += 1.0

    def sx(v: float) -> float:
        return margin_left + (v - x_min) / (x_max - x_min) * plot_w

    def sy(v: float) -> float:
        return margin_top + (1 - (v - y_min) / (y_max - y_min)) * plot_h

    lines = [
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}'>",
        "<rect width='100%' height='100%' fill='white' />",
        f"<text x='{width/2}' y='24' text-anchor='middle' font-size='18'>{title}</text>",
        f"<line x1='{margin_left}' y1='{margin_top + plot_h}' x2='{margin_left + plot_w}' y2='{margin_top + plot_h}' stroke='black' />",
        f"<line x1='{margin_left}' y1='{margin_top}' x2='{margin_left}' y2='{margin_top + plot_h}' stroke='black' />",
        f"<text x='{width/2}' y='{height-10}' text-anchor='middle' font-size='14'>{x_label}</text>",
        f"<text x='18' y='{height/2}' text-anchor='middle' font-size='14' transform='rotate(-90 18 {height/2})'>{y_label}</text>",
    ]

    # rejilla horizontal suave para lectura
    for frac in [0.0, 0.25, 0.5, 0.75, 1.0]:
        py = margin_top + frac * plot_h
        lines.append(
            f"<line x1='{margin_left}' y1='{py:.2f}' x2='{margin_left + plot_w}' y2='{py:.2f}' stroke='#dddddd' stroke-width='1' />"
        )

    for idx, (name, ys, color) in enumerate(series):
        pts = " ".join(f"{sx(xi):.2f},{sy(yi):.2f}" for xi, yi in zip(x, ys))
        lines.append(f"<polyline fill='none' stroke='{color}' stroke-width='2' points='{pts}' />")
        ly = margin_top + 18 + idx * 18
        lines.append(f"<line x1='{width-180}' y1='{ly-5}' x2='{width-160}' y2='{ly-5}' stroke='{color}' stroke-width='2' />")
        lines.append(f"<text x='{width-155}' y='{ly}' font-size='12'>{name}</text>")

    for frac in [0.0, 0.25, 0.5, 0.75, 1.0]:
        xv = x_min + frac * (x_max - x_min)
        yv = y_min + frac * (y_max - y_min)
        px = sx(xv)
        py = sy(yv)
        lines.append(f"<line x1='{px:.2f}' y1='{margin_top + plot_h}' x2='{px:.2f}' y2='{margin_top + plot_h + 5}' stroke='black' />")
        lines.append(f"<text x='{px:.2f}' y='{margin_top + plot_h + 20}' text-anchor='middle' font-size='11'>{xv:.2f}</text>")
        lines.append(f"<line x1='{margin_left-5}' y1='{py:.2f}' x2='{margin_left}' y2='{py:.2f}' stroke='black' />")
        lines.append(f"<text x='{margin_left-8}' y='{py+4:.2f}' text-anchor='end' font-size='11'>{yv:.2f}</text>")

    lines.append("</svg>")
    path.write_text("\n".join(lines), encoding="utf-8")


def save_svg_step_plot(
    path: Path,
    x: list[float],
    y: list[float],
    title: str,
    x_label: str,
    y_label: str,
    color: str = "#ff7f0e",
    width: int = 900,
    height: int = 420,
) -> None:
    """Grafica escalonada para estados discretos (evita diagonales engañosas)."""
    margin_left, margin_right, margin_top, margin_bottom = 70, 20, 40, 55
    plot_w = width - margin_left - margin_right
    plot_h = height - margin_top - margin_bottom
    x_min, x_max = min(x), max(x)

    def sx(v: float) -> float:
        return margin_left + (v - x_min) / (x_max - x_min) * plot_w

    def sy(v: float) -> float:
        return margin_top + (1 - v) * plot_h

    pts: list[tuple[float, float]] = []
    for i in range(len(x)):
        px = sx(x[i])
        py = sy(y[i])
        if i == 0:
            pts.append((px, py))
        else:
            pts.append((px, pts[-1][1]))  # tramo horizontal
            pts.append((px, py))  # salto vertical

    points = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)

    lines = [
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}'>",
        "<rect width='100%' height='100%' fill='white' />",
        f"<text x='{width/2}' y='24' text-anchor='middle' font-size='18'>{title}</text>",
        f"<line x1='{margin_left}' y1='{margin_top + plot_h}' x2='{margin_left + plot_w}' y2='{margin_top + plot_h}' stroke='black' />",
        f"<line x1='{margin_left}' y1='{margin_top}' x2='{margin_left}' y2='{margin_top + plot_h}' stroke='black' />",
        f"<text x='{width/2}' y='{height-10}' text-anchor='middle' font-size='14'>{x_label}</text>",
        f"<text x='18' y='{height/2}' text-anchor='middle' font-size='14' transform='rotate(-90 18 {height/2})'>{y_label}</text>",
        f"<polyline fill='none' stroke='{color}' stroke-width='2' points='{points}' />",
        f"<line x1='720' y1='53' x2='740' y2='53' stroke='{color}' stroke-width='2' />",
        "<text x='745' y='58' font-size='12'>state (0=L, 1=H)</text>",
    ]

    for frac, xv in enumerate([x_min, x_min + 0.25 * (x_max - x_min), x_min + 0.5 * (x_max - x_min), x_min + 0.75 * (x_max - x_min), x_max]):
        px = sx(xv)
        lines.append(f"<line x1='{px:.2f}' y1='{margin_top + plot_h}' x2='{px:.2f}' y2='{margin_top + plot_h + 5}' stroke='black' />")
        lines.append(f"<text x='{px:.2f}' y='{margin_top + plot_h + 20}' text-anchor='middle' font-size='11'>{xv:.0f}</text>")

    for yv in [0.0, 0.5, 1.0]:
        py = sy(yv)
        lines.append(f"<line x1='{margin_left-5}' y1='{py:.2f}' x2='{margin_left}' y2='{py:.2f}' stroke='black' />")
        lines.append(f"<text x='{margin_left-8}' y='{py+4:.2f}' text-anchor='end' font-size='11'>{yv:.2f}</text>")

    lines.append("</svg>")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    out_dir = Path("figures")
    out_dir.mkdir(exist_ok=True)

    model = MMTIR_TwoState()
    p_vals = linspace(-0.8, 0.8, 160)
    i_fixed = 0.15

    q_lh, q_hl = [], []
    pi_l, pi_h = [], []
    for p in p_vals:
        l2h, h2l = model.rates(p, i_fixed)
        q_lh.append(l2h)
        q_hl.append(h2l)
        s_l, s_h = model.stationary(p, i_fixed)
        pi_l.append(s_l)
        pi_h.append(s_h)

    save_svg_line_plot(
        out_dir / "rates_vs_p.svg",
        p_vals,
        [("q_LH", q_lh, "#1f77b4"), ("q_HL", q_hl, "#d62728")],
        "Tasas de transición vs P",
        "P",
        "tasa",
    )

    save_svg_line_plot(
        out_dir / "stationary_vs_p.svg",
        p_vals,
        [("pi_L", pi_l, "#2ca02c"), ("pi_H", pi_h, "#9467bd")],
        "Distribución estacionaria vs P",
        "P",
        "probabilidad",
    )

    t = list(range(220))
    p_seq = [0.35 * math.sin(i / 16) for i in t]
    i_seq = [0.18 + 0.1 * math.cos(i / 23) for i in t]
    states = model.simulate(p_seq, i_seq, init=0, dt=1.0, seed=7)

    save_svg_step_plot(
        out_dir / "simulation_states.svg",
        t,
        states,
        "Simulación de estados en el tiempo",
        "tiempo",
        "estado",
    )

    print("Graficas generadas en:")
    for f in sorted(out_dir.glob("*.svg")):
        print(f" - {f}")


if __name__ == "__main__":
    main()
