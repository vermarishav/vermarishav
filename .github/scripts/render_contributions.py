import datetime
import json
import pathlib
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

PALETTES = {
    True: {
        "bg": "#0d1117",
        "border": "#30363d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "levels": {
            "NONE": "#161b22",
            "FIRST_QUARTILE": "#0e4429",
            "SECOND_QUARTILE": "#006d32",
            "THIRD_QUARTILE": "#26a641",
            "FOURTH_QUARTILE": "#39d353",
        },
    },
    False: {
        "bg": "#ffffff",
        "border": "#d0d7de",
        "text": "#1f2328",
        "muted": "#656d76",
        "levels": {
            "NONE": "#ebedf0",
            "FIRST_QUARTILE": "#9be9a8",
            "SECOND_QUARTILE": "#40c463",
            "THIRD_QUARTILE": "#30a14e",
            "FOURTH_QUARTILE": "#216e39",
        },
    },
}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def render(data: dict, out_svg: str, dark: bool) -> None:
    pal = PALETTES[dark]
    weeks = data["weeks"]
    n_weeks = max(len(weeks), 1)
    step, r, x0, y0 = 14.2, 5.1, 52.0, 56.0
    w_px = x0 + (n_weeks - 1) * step + r + 20.0
    h_px = 182.0

    fig = plt.figure(figsize=(w_px / 100.0, h_px / 100.0), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_px)
    ax.set_ylim(h_px, 0)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(
        FancyBboxPatch(
            (1, 1),
            w_px - 2,
            h_px - 2,
            boxstyle="round,pad=0,rounding_size=8",
            facecolor=pal["bg"],
            edgecolor=pal["border"],
            linewidth=1.0,
        )
    )

    tc = data["totalContributions"]
    noun = "contribution" if tc == 1 else "contributions"
    ax.text(
        20,
        23,
        f"{tc:,} {noun} in the last year",
        color=pal["text"],
        fontsize=10.5,
        fontweight="semibold",
        fontfamily="sans-serif",
        va="center",
        ha="left",
    )

    all_dates = [d["date"] for wk in weeks for d in wk["contributionDays"]]
    if all_dates:
        d0 = datetime.date.fromisoformat(all_dates[0]).strftime("%b %d, %Y")
        d1 = datetime.date.fromisoformat(all_dates[-1]).strftime("%b %d, %Y")
        ax.text(
            w_px - 20,
            23,
            f"{d0} - {d1}",
            color=pal["muted"],
            fontsize=8.2,
            fontfamily="sans-serif",
            va="center",
            ha="right",
        )

    for wd, lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        ax.text(
            x0 - 10,
            y0 + wd * step,
            lbl,
            color=pal["muted"],
            fontsize=8.0,
            fontfamily="sans-serif",
            va="center",
            ha="right",
        )

    last_m, last_mx = None, -999.0
    for wi, wk in enumerate(weeks):
        cx = x0 + wi * step
        for day in wk["contributionDays"]:
            dt = datetime.date.fromisoformat(day["date"])
            if dt.day <= 7 and dt.month != last_m:
                if cx - last_mx >= 26:
                    ax.text(
                        cx - r,
                        y0 - 14,
                        MONTHS[dt.month - 1],
                        color=pal["muted"],
                        fontsize=8.0,
                        fontfamily="sans-serif",
                        va="center",
                        ha="left",
                    )
                    last_mx = cx
                last_m = dt.month
            cy = y0 + day["weekday"] * step
            lvl = day.get("contributionLevel", "NONE")
            color = pal["levels"].get(lvl, pal["levels"]["NONE"])
            ax.add_patch(Circle((cx, cy), radius=r, facecolor=color, edgecolor="none"))

    leg_y = h_px - 17.0
    leg_right = w_px - 20.0
    ax.text(
        leg_right,
        leg_y,
        "More",
        color=pal["muted"],
        fontsize=8.0,
        fontfamily="sans-serif",
        va="center",
        ha="right",
    )
    sx = leg_right - 33.0
    order = ["FOURTH_QUARTILE", "THIRD_QUARTILE", "SECOND_QUARTILE", "FIRST_QUARTILE", "NONE"]
    for idx, lv in enumerate(order):
        ax.add_patch(Circle((sx - idx * 12.5, leg_y), radius=4.3, facecolor=pal["levels"][lv], edgecolor="none"))
    ax.text(
        sx - 4 * 12.5 - 9.0,
        leg_y,
        "Less",
        color=pal["muted"],
        fontsize=8.0,
        fontfamily="sans-serif",
        va="center",
        ha="right",
    )

    fig.savefig(out_svg, format="svg", transparent=True)
    plt.close(fig)


def main() -> None:
    data = json.loads(pathlib.Path("/tmp/calendar.json").read_text(encoding="utf-8"))
    pathlib.Path("assets").mkdir(parents=True, exist_ok=True)
    render(data, "assets/contributions-dark.svg", True)
    render(data, "assets/contributions-light.svg", False)


if __name__ == "__main__":
    main()
