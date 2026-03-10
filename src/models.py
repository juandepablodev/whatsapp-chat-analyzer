"""Data models for WhatsApp Chat Analyzer."""

from dataclasses import dataclass
from datetime import date, time
from enum import Enum


class Platform(Enum):
    """Supported mobile platforms for WhatsApp log formats."""
    ANDROID = "android"
    IOS = "ios"


class TimeOfDay(Enum):
    """Time-of-day classification for message analysis."""
    MORNING = "MORNING"      # 07:00 - 13:59
    AFTERNOON = "AFTERNOON"  # 14:00 - 20:59
    NIGHT = "NIGHT"          # 21:00 - 06:59

    @classmethod
    def from_hour(cls, hour: int) -> "TimeOfDay":
        """Classify an hour (0-23) into a time-of-day category.

        Args:
            hour: Hour of the day (0-23).

        Returns:
            The corresponding TimeOfDay category.
        """
        if 7 <= hour <= 13:
            return cls.MORNING
        elif 14 <= hour <= 20:
            return cls.AFTERNOON
        else:
            return cls.NIGHT


@dataclass(frozen=True)
class Message:
    """Represents a single WhatsApp message.

    Attributes:
        date: The date the message was sent.
        time: The time the message was sent.
        user: The name of the user who sent the message.
        text: The content of the message.
    """
    date: date
    time: time
    user: str
    text: str

    def __repr__(self) -> str:
        return (
            f"Message(date={self.date}, time={self.time}, "
            f"user='{self.user}', text='{self.text[:50]}...')"
        )
