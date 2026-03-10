"""Parser module for WhatsApp chat log files.

Supports both Android and iOS export formats. Each line of a WhatsApp log
contains a timestamp, username and message text. This module extracts those
fields and returns a list of Message objects.
"""

import logging
import re
from datetime import datetime
from pathlib import Path

from src.models import Message, Platform

logger = logging.getLogger(__name__)

# Pre-compiled regex patterns for each platform format
_PATTERNS: dict[Platform, re.Pattern[str]] = {
    Platform.ANDROID: re.compile(
        r"(\d{1,2}/\d{1,2}/\d{2,4}), (\d{1,2}:\d{2}) - ([^:]+): (.+)"
    ),
    Platform.IOS: re.compile(
        r"\[(\d{1,2}/\d{1,2}/\d{2,4}), (\d{1,2}:\d{2}):\d{2}\] ([^:]+): (.+)"
    ),
}


def parse_chat_log(
    filepath: str | Path,
    platform: Platform = Platform.ANDROID,
    encoding: str = "utf-8",
) -> list[Message]:
    """Parse a WhatsApp chat log file into a list of Message objects.

    Args:
        filepath: Path to the WhatsApp chat log file.
        platform: The platform the log was exported from (ANDROID or IOS).
        encoding: File encoding. Defaults to 'utf-8'.

    Returns:
        A list of Message objects in chronological order.

    Raises:
        FileNotFoundError: If the specified file does not exist.
        ValueError: If the platform is not supported.
    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"Chat log file not found: {filepath}")

    pattern = _PATTERNS.get(platform)
    if pattern is None:
        raise ValueError(f"Unsupported platform: {platform}")

    messages: list[Message] = []
    skipped_lines = 0

    with open(filepath, encoding=encoding) as file:
        for line in file:
            match = pattern.search(line)
            if match:
                date_str, time_str, user, text = match.groups()
                msg_date = datetime.strptime(date_str, "%d/%m/%y").date()
                msg_time = datetime.strptime(time_str, "%H:%M").time()
                messages.append(Message(msg_date, msg_time, user, text))
            else:
                skipped_lines += 1

    logger.info(
        "Parsed %d messages from '%s' (%d lines skipped)",
        len(messages), filepath.name, skipped_lines,
    )
    return messages
