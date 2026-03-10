"""Tests for the parser module."""

from src.models import Message


class TestParser:
    """Tests for parse_chat_log function."""

    def test_load_returns_messages(self, sample_messages):
        """Verify that the parser returns a non-empty list of Message objects."""
        assert len(sample_messages) > 0
        assert all(isinstance(m, Message) for m in sample_messages)

    def test_message_count(self, sample_messages):
        """Verify the expected number of messages in the sample file."""
        assert len(sample_messages) == 3726

    def test_date_range(self, sample_messages):
        """Verify the date range of the parsed messages."""
        min_date = min(m.date for m in sample_messages)
        max_date = max(m.date for m in sample_messages)
        assert min_date.year == 2016
        assert max_date.year == 2017

    def test_users_present(self, sample_messages):
        """Verify that expected users appear in the parsed messages."""
        users = {m.user for m in sample_messages}
        assert "Sheldon" in users
        assert "Leonard" in users
        assert "Penny" in users
