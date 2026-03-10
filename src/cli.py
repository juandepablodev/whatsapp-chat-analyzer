"""Command-line interface for WhatsApp Chat Analyzer.

Usage:
    python -m src.cli <logfile> [options]

Examples:
    python -m src.cli data/bigbangtheory_es.txt
    python -m src.cli data/bigbangtheory_es.txt --user Sheldon
    python -m src.cli data/bigbangtheory_es.txt --wordcloud Sheldon
    python -m src.cli data/bigbangtheory_es.txt --report --save-to output/
"""

import argparse
import sys
from pathlib import Path

from src.models import Platform
from src.parser import parse_chat_log
from src.analyzer import (
    get_users,
    count_messages_by_user,
    count_messages_by_month,
    count_messages_by_weekday,
    count_messages_by_time_of_day,
    average_hours_between_messages,
)
from src.visualizer import generate_report, generate_word_cloud


def _print_header(text: str) -> None:
    """Print a formatted section header."""
    print(f"\n{'─' * 50}")
    print(f"  {text}")
    print(f"{'─' * 50}")


def _print_dict(data: dict, indent: int = 4) -> None:
    """Print a dictionary in a formatted table-like layout."""
    max_key_len = max(len(str(k)) for k in data.keys()) if data else 0
    for key, value in data.items():
        print(f"{' ' * indent}{str(key):<{max_key_len}}  {value}")


def run_analysis(args: argparse.Namespace) -> None:
    """Execute the analysis based on parsed CLI arguments."""
    platform = Platform(args.platform)
    messages = parse_chat_log(args.logfile, platform=platform)

    print(f"\n✓ Loaded {len(messages)} messages from '{args.logfile}'")

    # Filter by user if specified
    if args.user:
        messages = [m for m in messages if m.user == args.user]
        print(f"  Filtered to {len(messages)} messages from '{args.user}'")

    if not messages:
        print("No messages found. Exiting.")
        return

    # Users
    users = get_users(messages)
    _print_header("Users")
    for user in users:
        print(f"    • {user}")

    # Messages per user
    _print_header("Messages per User")
    _print_dict(count_messages_by_user(messages))

    # Messages per month
    _print_header("Messages per Month")
    month_data = count_messages_by_month(messages)
    _print_dict(dict(sorted(month_data.items())))

    # Messages per weekday
    _print_header("Messages per Weekday")
    _print_dict(count_messages_by_weekday(messages))

    # Messages per time of day
    _print_header("Messages per Time of Day")
    _print_dict(count_messages_by_time_of_day(messages))

    # Average hours between messages
    if len(messages) >= 2:
        avg = average_hours_between_messages(messages)
        _print_header("Response Time")
        print(f"    Average hours between messages: {avg:.2f}")

    # Word cloud
    if args.wordcloud:
        save_path = None
        if args.save_to:
            out_dir = Path(args.save_to)
            out_dir.mkdir(parents=True, exist_ok=True)
            save_path = out_dir / f"wordcloud_{args.wordcloud}.png"

        generate_word_cloud(messages, args.wordcloud, save_path=save_path)

    # Visual report
    if args.report:
        save_path = None
        if args.save_to:
            out_dir = Path(args.save_to)
            out_dir.mkdir(parents=True, exist_ok=True)
            save_path = out_dir / "report.png"

        generate_report(messages, user=args.user, save_path=save_path)


def main() -> None:
    """Entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="whatsapp-analyzer",
        description="Analyze WhatsApp chat logs and generate visual reports.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python -m src.cli data/bigbangtheory_es.txt\n"
            "  python -m src.cli data/chat.txt --user Alice --report\n"
            "  python -m src.cli data/chat.txt --wordcloud Bob --save-to output/\n"
        ),
    )
    parser.add_argument("logfile", help="Path to the WhatsApp chat log file")
    parser.add_argument(
        "--platform", choices=["android", "ios"], default="android",
        help="Platform the log was exported from (default: android)",
    )
    parser.add_argument(
        "--user", default=None,
        help="Filter analysis to a specific user",
    )
    parser.add_argument(
        "--report", action="store_true",
        help="Generate a visual analysis report",
    )
    parser.add_argument(
        "--wordcloud", metavar="USER",
        help="Generate a word cloud for the specified user",
    )
    parser.add_argument(
        "--save-to", metavar="DIR",
        help="Save output files to this directory instead of showing",
    )

    args = parser.parse_args()
    try:
        run_analysis(args)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
