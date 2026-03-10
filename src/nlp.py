"""Natural Language Processing module for WhatsApp message analysis.

Provides word frequency analysis and TF-IDF-inspired characteristic word
scoring to identify words that are distinctive to a specific user compared
to the rest of the chat participants.
"""

import math
from collections import Counter

from src.models import Message

# Punctuation characters to strip from words
_PUNCTUATION = ".,:();¿?¡!\"'«»—-"


def tokenize(text: str) -> list[str]:
    """Split text into cleaned, lowercase tokens.

    Strips punctuation from both ends of each word and converts
    to lowercase. Empty tokens are discarded.

    Args:
        text: Raw message text.

    Returns:
        List of cleaned word tokens.
    """
    return [
        word
        for raw in text.split()
        if (word := raw.strip(_PUNCTUATION).lower())
    ]


def count_words_by_user(
    messages: list[Message], target_user: str
) -> tuple[Counter[str], Counter[str]]:
    """Count word frequencies for a target user and for all other users.

    Args:
        messages: List of parsed messages.
        target_user: The user whose words to count separately.

    Returns:
        A tuple of (user_word_counts, rest_word_counts).
    """
    user_counts: Counter[str] = Counter()
    rest_counts: Counter[str] = Counter()

    for msg in messages:
        tokens = tokenize(msg.text)
        if msg.user == target_user:
            user_counts.update(tokens)
        else:
            rest_counts.update(tokens)

    return user_counts, rest_counts


def compute_characteristic_words(
    messages: list[Message],
    target_user: str,
    min_frequency: int = 2,
) -> dict[str, float]:
    """Compute a TF-IDF-inspired importance score for each word used by a user.

    The importance formula is:

        importance(word) = sqrt(
            (count_user(word) / total_words_user) *
            (total_words_rest / count_rest(word))
        )

    Words used exclusively by the target user receive a very high score
    (count_rest is set to 1e-8 to avoid division by zero).

    Args:
        messages: List of parsed messages.
        target_user: The user to analyze.
        min_frequency: Minimum word frequency to include. Defaults to 2.

    Returns:
        Dictionary mapping words to their importance scores, sorted
        by importance in descending order.
    """
    user_counts, rest_counts = count_words_by_user(messages, target_user)

    total_user = sum(user_counts.values())
    total_rest = sum(rest_counts.values())

    if total_user == 0:
        return {}

    importance: dict[str, float] = {}
    for word, count in user_counts.items():
        if count < min_frequency:
            continue

        rest_count = rest_counts.get(word, 0)
        # Avoid division by zero for words unique to the target user
        if rest_count == 0:
            rest_count = 1e-8

        score = math.sqrt(
            (count / total_user) * (total_rest / rest_count)
        )
        importance[word] = score

    # Sort by score descending
    return dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))
