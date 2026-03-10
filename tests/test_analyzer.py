"""Tests for the analyzer module."""

from src.analyzer import (
    get_users,
    count_messages_by_user,
    count_messages_by_month,
    count_messages_by_weekday,
    count_messages_by_time_of_day,
    average_hours_between_messages,
)


class TestGetUsers:
    """Tests for get_users function."""

    def test_returns_sorted_unique_users(self, sample_messages):
        users = get_users(sample_messages)
        assert users == sorted(users)
        assert len(users) == len(set(users))

    def test_expected_users(self, sample_messages):
        users = get_users(sample_messages)
        assert "Howard" in users
        assert "Leonard" in users
        assert "Penny" in users
        assert "Raj" in users
        assert "Sheldon" in users


class TestCountMessagesByUser:
    """Tests for count_messages_by_user function."""

    def test_total_matches_message_count(self, sample_messages):
        counts = count_messages_by_user(sample_messages)
        assert sum(counts.values()) == len(sample_messages)

    def test_known_user_counts(self, sample_messages):
        counts = count_messages_by_user(sample_messages)
        assert counts["Sheldon"] == 1125
        assert counts["Leonard"] == 1210
        assert counts["Penny"] == 712


class TestCountMessagesByMonth:
    """Tests for count_messages_by_month function."""

    def test_returns_nonempty_dict(self, sample_messages):
        result = count_messages_by_month(sample_messages)
        assert len(result) > 0

    def test_total_matches(self, sample_messages):
        result = count_messages_by_month(sample_messages)
        assert sum(result.values()) == len(sample_messages)


class TestCountMessagesByWeekday:
    """Tests for count_messages_by_weekday function."""

    def test_all_days_present(self, sample_messages):
        result = count_messages_by_weekday(sample_messages)
        expected_days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        assert list(result.keys()) == expected_days

    def test_total_matches(self, sample_messages):
        result = count_messages_by_weekday(sample_messages)
        assert sum(result.values()) == len(sample_messages)


class TestCountMessagesByTimeOfDay:
    """Tests for count_messages_by_time_of_day function."""

    def test_all_periods_present(self, sample_messages):
        result = count_messages_by_time_of_day(sample_messages)
        assert len(result) == 3

    def test_total_matches(self, sample_messages):
        result = count_messages_by_time_of_day(sample_messages)
        assert sum(result.values()) == len(sample_messages)


class TestAverageHoursBetweenMessages:
    """Tests for average_hours_between_messages function."""

    def test_returns_positive_float(self, sample_messages):
        result = average_hours_between_messages(sample_messages)
        assert isinstance(result, float)
        assert result > 0
