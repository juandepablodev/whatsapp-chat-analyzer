"""Statistical analysis functions for WhatsApp chat messages.

Provides functions to compute user activity metrics, temporal distribution
of messages, and response time statistics.
"""

from collections import Counter
from datetime import datetime

from src.models import Message, TimeOfDay

# Weekday labels (Monday=0 ... Sunday=6)
_WEEKDAY_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def get_users(messages: list[Message]) -> list[str]:
    """Return a sorted list of unique users in the chat.

    Args:
        messages: List of parsed messages.

    Returns:
        Alphabetically sorted list of user names.
    """
    return sorted({msg.user for msg in messages})


def count_messages_by_user(messages: list[Message]) -> dict[str, int]:
    """Count the total number of messages sent by each user.

    Args:
        messages: List of parsed messages.

    Returns:
        Dictionary mapping user names to their message count.
    """
    return dict(Counter(msg.user for msg in messages))


def count_messages_by_month(messages: list[Message]) -> dict[str, int]:
    """Count messages grouped by month/year (e.g., '02/2016').

    Args:
        messages: List of parsed messages.

    Returns:
        Dictionary mapping 'MM/YYYY' strings to message counts.
    """
    return dict(Counter(msg.date.strftime("%m/%Y") for msg in messages))


def count_messages_by_weekday(messages: list[Message]) -> dict[str, int]:
    """Count messages grouped by day of the week.

    Args:
        messages: List of parsed messages.

    Returns:
        Dictionary mapping weekday labels (Mon-Sun) to message counts,
        ordered from Monday to Sunday.
    """
    counter = Counter(_WEEKDAY_LABELS[msg.date.weekday()] for msg in messages)
    return {day: counter.get(day, 0) for day in _WEEKDAY_LABELS}


def count_messages_by_time_of_day(
    messages: list[Message],
) -> dict[str, int]:
    """Count messages grouped by time of day (MORNING, AFTERNOON, NIGHT).

    Time ranges:
        - MORNING:   07:00 - 13:59
        - AFTERNOON: 14:00 - 20:59
        - NIGHT:     21:00 - 06:59

    Args:
        messages: List of parsed messages.

    Returns:
        Dictionary mapping TimeOfDay names to message counts.
    """
    counter = Counter(
        TimeOfDay.from_hour(msg.time.hour).value for msg in messages
    )
    return dict(counter)


def average_hours_between_messages(messages: list[Message]) -> float:
    """Calculate the average number of hours between consecutive messages.

    Uses datetime.combine to merge each message's date and time, then
    computes the time difference using total_seconds().

    Args:
        messages: List of parsed messages (must have at least 2).

    Returns:
        Average hours between consecutive messages.

    Raises:
        ValueError: If fewer than 2 messages are provided.
    """
    if len(messages) < 2:
        raise ValueError("Need at least 2 messages to compute average gap.")

    total_hours = 0.0
    for prev_msg, next_msg in zip(messages, messages[1:]):
        dt1 = datetime.combine(prev_msg.date, prev_msg.time)
        dt2 = datetime.combine(next_msg.date, next_msg.time)
        total_hours += (dt2 - dt1).total_seconds() / 3600

    return total_hours / (len(messages) - 1)
