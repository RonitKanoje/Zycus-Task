"""
Matplotlib chart generators for the presentation package.
"""
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .constants import RAG_HEX, CHART_W_IN, CHART_H_IN


def generate_rag_chart(rag_distribution: dict, fig_w_in: float = CHART_W_IN, fig_h_in: float = CHART_H_IN) -> io.BytesIO:
    """Pie chart for RAG distribution. Returns a PNG BytesIO buffer."""
    fig, ax = plt.subplots(figsize=(fig_w_in, fig_h_in), dpi=150)
    labels, sizes, colors = [], [], []
    for k, v in (rag_distribution or {}).items():
        if v and v > 0:
            labels.append(k)
            sizes.append(v)
            colors.append(RAG_HEX.get(k, "#999999"))
    if sizes:
        ax.pie(sizes, labels=labels, colors=colors, autopct="%1.0f%%",
               startangle=90, textprops={"fontsize": 9})
        ax.set_title("RAG Distribution", fontsize=11, fontweight="bold", pad=10)
    else:
        ax.text(0.5, 0.5, "No Data", ha="center", va="center", fontsize=11, color="#888888")
        ax.axis("off")
    ax.axis("equal")
    fig.tight_layout(pad=0.6)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return buf


def generate_status_chart(status_distribution: dict, fig_w_in: float = CHART_W_IN, fig_h_in: float = CHART_H_IN) -> io.BytesIO:
    """Bar chart for task-status distribution. Returns a PNG BytesIO buffer."""
    fig, ax = plt.subplots(figsize=(fig_w_in, fig_h_in), dpi=150)
    labels = list((status_distribution or {}).keys())
    values = list((status_distribution or {}).values())
    if labels:
        ax.bar(labels, values, color="#3B6E91")
        ax.set_ylabel("Count", fontsize=9)
        ax.set_title("Task Status", fontsize=11, fontweight="bold", pad=10)
        ax.tick_params(axis="x", labelrotation=30, labelsize=8)
        ax.tick_params(axis="y", labelsize=8)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    else:
        ax.text(0.5, 0.5, "No Data", ha="center", va="center", fontsize=11, color="#888888")
        ax.axis("off")
    fig.tight_layout(pad=0.6)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return buf
