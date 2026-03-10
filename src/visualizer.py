"""Visualization module for WhatsApp chat analysis.

Generates professional matplotlib charts for message distribution by month,
weekday, time of day, and user. Also supports word cloud generation for
user-specific characteristic words.
"""

import matplotlib.pyplot as plt
from pathlib import Path

from src.models import Message
from src.analyzer import (
    count_messages_by_month,
    count_messages_by_weekday,
    count_messages_by_time_of_day,
    count_messages_by_user,
    average_hours_between_messages,
)
from src.nlp import compute_characteristic_words

# Professional color palette
COLORS = {
    "primary": "#4A90D9",
    "secondary": "#7CB342",
    "accent": "#EF5350",
    "neutral": "#78909C",
    "bars": ["#4A90D9", "#7CB342", "#EF5350", "#FFA726", "#AB47BC",
             "#26C6DA", "#EC407A", "#8D6E63"],
}


def _apply_style(ax: plt.Axes, title: str) -> None:
    """Apply a consistent professional style to a chart axis."""
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.grid(True, axis="y", alpha=0.3, linestyle="--")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def plot_messages_by_user(ax: plt.Axes, messages: list[Message]) -> None:
    """Draw a horizontal bar chart of message count per user."""
    data = count_messages_by_user(messages)
    users = sorted(data.keys())
    counts = [data[u] for u in users]

    bars = ax.barh(users, counts, color=COLORS["bars"][:len(users)], height=0.6)
    for bar, count in zip(bars, counts):
        ax.text(bar.get_width() + max(counts) * 0.01, bar.get_y() + bar.get_height() / 2,
                str(count), va="center", fontsize=9, color="#555")

    _apply_style(ax, "Messages per User")
    ax.set_xlabel("Number of Messages")


from datetime import datetime

def plot_messages_by_month(ax: plt.Axes, messages: list[Message]) -> None:
    """Draw a line chart of message count over months."""
    data = count_messages_by_month(messages)
    months = sorted(data.keys(), key=lambda x: datetime.strptime(x, "%m/%Y"))
    counts = [data[m] for m in months]

    ax.plot(months, counts, marker="o", color=COLORS["primary"],
            linewidth=2, markersize=5, markerfacecolor="white",
            markeredgewidth=2, markeredgecolor=COLORS["primary"])
    ax.fill_between(range(len(months)), counts, alpha=0.1, color=COLORS["primary"])

    step = max(1, len(months) // 10)
    ax.set_xticks(range(0, len(months), step))
    ax.set_xticklabels([months[i] for i in range(0, len(months), step)],
                       rotation=45, ha="right", fontsize=9)

    _apply_style(ax, "Message Activity Over Time")
    ax.set_ylabel("Messages")


def plot_messages_by_weekday(ax: plt.Axes, messages: list[Message]) -> None:
    """Draw a bar chart of messages per weekday."""
    data = count_messages_by_weekday(messages)
    days = list(data.keys())
    counts = list(data.values())

    ax.bar(days, counts, color=COLORS["secondary"], width=0.6, edgecolor="white")
    _apply_style(ax, "Messages by Day of the Week")
    ax.set_ylabel("Messages")


def plot_messages_by_time_of_day(ax: plt.Axes, messages: list[Message]) -> None:
    """Draw a bar chart of messages per time of day."""
    data = count_messages_by_time_of_day(messages)
    labels = list(data.keys())
    counts = list(data.values())
    colors = [COLORS["primary"], COLORS["secondary"], COLORS["accent"]]

    ax.bar(labels, counts, color=colors[:len(labels)], width=0.5, edgecolor="white")
    _apply_style(ax, "Messages by Time of Day")
    ax.set_ylabel("Messages")


def generate_report(
    messages: list[Message],
    title: str = "WhatsApp Chat Analysis Report",
    user: str | None = None,
    save_path: str | Path | None = None,
) -> None:
    """Generate a full analysis report with multiple charts.

    Args:
        messages: List of parsed messages.
        title: Report title.
        user: If specified, filter messages to only this user.
        save_path: If specified, save the figure to this path instead of showing.
    """
    if user is not None:
        messages = [m for m in messages if m.user == user]

    if len(messages) < 2:
        print("Not enough messages to generate a report.")
        return

    avg_hours = average_hours_between_messages(messages)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(
        f"{title}\nAvg. hours between messages: {avg_hours:.2f}",
        fontsize=15, fontweight="bold", y=0.98,
    )

    plot_messages_by_user(axes[0, 0], messages)
    plot_messages_by_month(axes[0, 1], messages)
    plot_messages_by_weekday(axes[1, 0], messages)
    plot_messages_by_time_of_day(axes[1, 1], messages)

    plt.tight_layout(rect=[0, 0, 1, 0.93])

    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"Report saved to: {save_path}")
    else:
        plt.show()

    plt.close(fig)


def generate_word_cloud(
    messages: list[Message],
    target_user: str,
    max_words: int = 150,
    save_path: str | Path | None = None,
) -> None:
    """Generate a word cloud of characteristic words for a specific user.

    Args:
        messages: List of parsed messages.
        target_user: The user to generate the word cloud for.
        max_words: Maximum number of words in the cloud. Defaults to 150.
        save_path: If specified, save the figure instead of showing.
    """
    try:
        from wordcloud import WordCloud
    except ImportError:
        print("Error: 'wordcloud' package is required. Install with: pip install wordcloud")
        return

    word_scores = compute_characteristic_words(messages, target_user)
    if not word_scores:
        print(f"No characteristic words found for user '{target_user}'.")
        return

    font_path = Path(__file__).parent.parent / "data" / "seguiemj.ttf"
    wc_kwargs: dict = {
        "background_color": "white",
        "width": 1800,
        "height": 1000,
        "max_words": max_words,
        "normalize_plurals": False,
        "colormap": "viridis",
    }
    if font_path.exists():
        wc_kwargs["font_path"] = str(font_path)

    wordcloud = WordCloud(**wc_kwargs).generate_from_frequencies(word_scores)

    fig, ax = plt.subplots(figsize=(12, 7))
    ax.imshow(wordcloud, interpolation="bilinear")
    ax.set_title(f"Characteristic Words — {target_user}",
                 fontsize=14, fontweight="bold", pad=15)
    ax.axis("off")

    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"Word cloud saved to: {save_path}")
    else:
        plt.show()

    plt.close(fig)
