"""Shared pytest fixtures for Saphyra test suite."""

import pytest
from unittest.mock import MagicMock


@pytest.fixture
def sample_url():
    return "http://example.com/path"


@pytest.fixture
def https_url():
    return "https://example.com/secure"


@pytest.fixture
def url_with_query():
    return "http://example.com/path?existing=1"


@pytest.fixture
def mock_counter():
    """A simple list acting as a shared counter (mimics Manager().list)."""
    return [0, 0]


@pytest.fixture
def striker(sample_url, mock_counter):
    """A Striker instance with a mocked counter (no multiprocessing Manager)."""
    from saphyra import Striker

    s = Striker(sample_url, nr_sockets=5, counter=mock_counter)
    return s
