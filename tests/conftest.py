"""Shared test fixtures for WhatsApp Chat Analyzer."""

import pytest
from pathlib import Path

from src.parser import parse_chat_log
from src.models import Platform


DATA_DIR = Path(__file__).parent.parent / "data"
SAMPLE_LOG = DATA_DIR / "bigbangtheory_es.txt"


@pytest.fixture(scope="session")
def sample_messages():
    """Load the Big Bang Theory sample chat log once for all tests."""
    if not SAMPLE_LOG.exists():
        pytest.skip(f"Sample data not found: {SAMPLE_LOG}")
    return parse_chat_log(SAMPLE_LOG, platform=Platform.ANDROID)
