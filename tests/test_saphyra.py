"""Unit tests for the Saphyra orchestrator class."""

import pytest
from unittest.mock import patch, MagicMock
from saphyra import Saphyra, METHOD_GET, METHOD_POST, METHOD_RAND, DEFAULT_WORKERS, DEFAULT_SOCKETS


class TestSaphyraInit:
    """Tests for Saphyra.__init__."""

    @patch("saphyra.Manager")
    def test_stores_url(self, mock_manager):
        mock_manager.return_value.list.return_value = [0, 0]
        s = Saphyra("http://example.com/")
        assert s.url == "http://example.com/"

    @patch("saphyra.Manager")
    def test_default_workers(self, mock_manager):
        mock_manager.return_value.list.return_value = [0, 0]
        s = Saphyra("http://example.com/")
        assert s.nr_workers == DEFAULT_WORKERS

    @patch("saphyra.Manager")
    def test_default_sockets(self, mock_manager):
        mock_manager.return_value.list.return_value = [0, 0]
        s = Saphyra("http://example.com/")
        assert s.nr_sockets == DEFAULT_SOCKETS

    @patch("saphyra.Manager")
    def test_default_method(self, mock_manager):
        mock_manager.return_value.list.return_value = [0, 0]
        s = Saphyra("http://example.com/")
        assert s.method == METHOD_GET

    @patch("saphyra.Manager")
    def test_workers_queue_starts_empty(self, mock_manager):
        mock_manager.return_value.list.return_value = [0, 0]
        s = Saphyra("http://example.com/")
        assert s.workersQueue == []

    @patch("saphyra.Manager")
    def test_useragents_starts_empty(self, mock_manager):
        mock_manager.return_value.list.return_value = [0, 0]
        s = Saphyra("http://example.com/")
        assert s.useragents == []


class TestSaphyraStats:
    """Tests for the stats() display method."""

    @patch("saphyra.Manager")
    def test_stats_silent_when_no_requests(self, mock_manager, capsys):
        mock_manager.return_value.list.return_value = [0, 0]
        s = Saphyra("http://example.com/")
        s.stats()
        captured = capsys.readouterr()
        assert captured.out == ""

    @patch("saphyra.Manager")
    def test_stats_prints_when_requests_exist(self, mock_manager, capsys):
        counter = [10, 2]
        mock_manager.return_value.list.return_value = counter
        s = Saphyra("http://example.com/")
        s.stats()
        captured = capsys.readouterr()
        assert "10" in captured.out
        assert "2" in captured.out

    @patch("saphyra.Manager")
    def test_stats_warns_server_down(self, mock_manager, capsys):
        """When successes stall and failures grow, warn the user."""
        counter = [5, 10]
        mock_manager.return_value.list.return_value = counter
        s = Saphyra("http://example.com/")
        # Simulate that last read showed the same success count, more failures
        s.last_counter = [5, 3]
        s.stats()
        captured = capsys.readouterr()
        assert "DOWN" in captured.out


class TestConstants:
    """Sanity checks for module-level constants."""

    def test_method_values(self):
        assert METHOD_GET == "get"
        assert METHOD_POST == "post"
        assert METHOD_RAND == "random"

    def test_default_workers_positive(self):
        assert DEFAULT_WORKERS > 0

    def test_default_sockets_positive(self):
        assert DEFAULT_SOCKETS > 0
