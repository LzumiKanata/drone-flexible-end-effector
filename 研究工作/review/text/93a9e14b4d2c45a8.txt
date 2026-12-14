from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures_tikz" / "fig10_stiffness_allocation.png"
OUT_PDF = OUT.with_suffix(".pdf")


def configure_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "Microsoft YaHei",
            "font.size": 9,
            "axes.titlesize": 11,
            "axes.labelsize": 9,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "axes.linewidth": 0.8,
            "axes.edgecolor": "#18212A",
            "axes.labelcolor": "#18212A",
            "xtick.color": "#4D5964",
            "ytick.color": "#4D5964",
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def main() -> None:
    configure_style()
    fig = plt.figure(figsize=(15.2, 8.7), dpi=240)
    grid = fig.add_gridspec(2, 2, width_ratios=(1.05, 1.25), height_ratios=(1, 1), wspace=0.33, hspace=0.44)
    ax1 = fig.add_subplot(grid[:, 0])
    ax2 = fig.add_subplot(grid[0, 1])
    ax3 = fig.add_subplot(grid[1, 1])

    alpha = np.linspace(10, 75, 500)
    rad = np.deg2rad(alpha)
    normal = 3.0 * np.cos(rad) ** 2
    lateral = 1.5 * np.sin(rad) ** 2
    ax1.axvspan(10, 25, color="#EAF3F8", alpha=0.85)
    ax1.axvspan(25, 45, color="#EAF5F1", alpha=0.92)
    ax1.axvspan(45, 75, color="#FBF1DE", alpha=0.85)
    ax1.plot(alpha, normal, color="#1C6996", lw=2.2, label=r"$k_n/k_s=3\cos^2\alpha$")
    ax1.plot(alpha, lateral, color="#CC6F18", lw=2.2, label=r"$k_t/k_s=1.5\sin^2\alpha$")
    ax1.axvline(25, color="#8A969F", lw=0.8, ls=(0, (3, 3)))
    ax1.axvline(45, color="#8A969F", lw=0.8, ls=(0, (3, 3)))
    ax1.text(17.5, 0.17, "横向过软\n滑移风险", ha="center", va="center", color="#32739A", fontsize=9)
    ax1.text(35.0, 0.17, "参数折中区\n需整体优化", ha="center", va="center", color="#26805C", fontsize=9)
    ax1.text(59.5, 0.17, "法向过硬\n冲击与限位风险", ha="center", va="center", color="#A66417", fontsize=9)
    ax1.set_xlim(10, 75)
    ax1.set_ylim(0, 3.25)
    ax1.set_xlabel("支撑角 α / °")
    ax1.set_ylabel("归一化等效刚度 / -")
    ax1.set_title("(a) 三斜撑候选：同一支撑角无法同时满足两类刚度", loc="left", fontweight="bold")
    ax1.grid(axis="y", color="#D7DEE4", lw=0.65)
    ax1.legend(frameon=False, loc="upper right")

    labels = ["法向刚度\n$k_n/k_s$", "横向刚度\n$k_t/k_s$", "目标刚度比\n$k_t/k_n$"]
    values = [3.0, 3.6, 1.2]
    colors = ["#1C6996", "#6A427D", "#26805C"]
    bars = ax2.bar(labels, values, color=colors, width=0.52, edgecolor="#18212A", linewidth=0.6)
    for bar, value in zip(bars, values):
        ax2.text(bar.get_x() + bar.get_width() / 2, value + 0.08, f"{value:.1f}", ha="center", va="bottom", fontsize=9)
    ax2.set_ylim(0, 4.2)
    ax2.set_ylabel("相对名义 $k_s=500$ N/m 的比值")
    ax2.set_title("(b) 拟设计方案：弹簧与柔性叶片承担独立刚度路径", loc="left", fontweight="bold")
    ax2.grid(axis="y", color="#D7DEE4", lw=0.65)
    ax2.text(
        0.99,
        0.96,
        "名义参数仅用于设计初选\n最终值由单簧、支撑单元和整机标定确定",
        transform=ax2.transAxes,
        ha="right",
        va="top",
        fontsize=8.5,
        color="#5B6671",
    )

    ax3.fill_between([800, 2200], 1000, 2500, color="#EAF5F1", alpha=0.9)
    ax3.plot([800, 2200], [1000, 2500], color="#8A969F", lw=0.8, ls=(0, (3, 3)))
    ax3.scatter([1500], [1800], s=95, color="#26805C", edgecolor="#18212A", linewidth=0.7, zorder=3)
    ax3.annotate(
        "初选工作点\n(1500, 1800) N/m",
        xy=(1500, 1800),
        xytext=(1720, 1330),
        fontsize=8.5,
        color="#1D6248",
        arrowprops={"arrowstyle": "-", "color": "#5F6B75", "lw": 0.8},
    )
    ax3.text(905, 2350, "目标设计窗", ha="left", va="top", fontsize=9, color="#1D6248", fontweight="bold")
    ax3.set_xlim(600, 2400)
    ax3.set_ylim(600, 2700)
    ax3.set_xlabel("法向刚度 $k_n$ / (N·m$^{-1}$)")
    ax3.set_ylabel("横向刚度 $k_t$ / (N·m$^{-1}$)")
    ax3.set_title("(c) 方向性刚度设计窗：由任务误差与允许漂移共同确定", loc="left", fontweight="bold")
    ax3.grid(color="#D7DEE4", lw=0.65)

    fig.suptitle(
        "方向性刚度分配：从单一弹簧折中到弹簧—柔性叶片解耦",
        x=0.045,
        y=0.985,
        ha="left",
        fontsize=15,
        fontweight="bold",
        color="#18212A",
    )
    fig.text(
        0.045,
        0.935,
        "左图用于说明三斜撑候选的结构局限；右图给出本项目并联弹簧与独立横向约束的参数设计域。",
        fontsize=9.5,
        color="#5B6671",
    )
    fig.subplots_adjust(left=0.075, right=0.975, top=0.855, bottom=0.10)
    fig.savefig(OUT, dpi=240)
    fig.savefig(OUT_PDF)
    plt.close(fig)
    print(OUT)
    print(OUT_PDF)


if __name__ == "__main__":
    main()
