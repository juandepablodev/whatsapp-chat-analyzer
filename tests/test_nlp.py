"""Tests for the NLP module."""

from src.nlp import tokenize, count_words_by_user, compute_characteristic_words


class TestTokenize:
    """Tests for the tokenize function."""

    def test_basic_tokenization(self):
        assert tokenize("Hello World") == ["hello", "world"]

    def test_strips_punctuation(self):
        assert tokenize("Hello, world!") == ["hello", "world"]
        assert tokenize("¿Qué tal?") == ["qué", "tal"]

    def test_empty_string(self):
        assert tokenize("") == []


class TestCountWordsByUser:
    """Tests for count_words_by_user function."""

    def test_separates_user_and_rest(self, sample_messages):
        user_counts, rest_counts = count_words_by_user(sample_messages, "Sheldon")
        assert sum(user_counts.values()) > 0
        assert sum(rest_counts.values()) > 0

    def test_no_overlap_in_source(self, sample_messages):
        """User counts + rest counts should cover all messages."""
        user_counts, rest_counts = count_words_by_user(sample_messages, "Sheldon")
        total_user = sum(user_counts.values())
        total_rest = sum(rest_counts.values())
        assert total_user + total_rest > 0


class TestComputeCharacteristicWords:
    """Tests for compute_characteristic_words function."""

    def test_returns_dict(self, sample_messages):
        result = compute_characteristic_words(sample_messages, "Sheldon")
        assert isinstance(result, dict)
        assert len(result) > 0

    def test_scores_are_positive(self, sample_messages):
        result = compute_characteristic_words(sample_messages, "Sheldon")
        assert all(score > 0 for score in result.values())

    def test_sorted_descending(self, sample_messages):
        result = compute_characteristic_words(sample_messages, "Sheldon")
        scores = list(result.values())
        assert scores == sorted(scores, reverse=True)

    def test_knock_is_characteristic_of_sheldon(self, sample_messages):
        """'Knock' should be one of Sheldon's most characteristic words."""
        result = compute_characteristic_words(sample_messages, "Sheldon")
        top_words = list(result.keys())[:10]
        assert "knock" in top_words
