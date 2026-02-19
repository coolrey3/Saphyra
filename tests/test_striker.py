"""Unit tests for the Striker worker class."""

import random
import pytest
from saphyra import Striker, METHOD_GET, METHOD_POST, METHOD_RAND, DEFAULT_SOCKETS


class TestStrikerInit:
    """Tests for Striker URL parsing on initialisation."""

    def test_parses_http_url(self, sample_url, mock_counter):
        s = Striker(sample_url, 5, mock_counter)
        assert s.host == "example.com"
        assert s.url == "/path"
        assert s.port == 80
        assert s.ssl is False

    def test_parses_https_url(self, https_url, mock_counter):
        s = Striker(https_url, 5, mock_counter)
        assert s.host == "example.com"
        assert s.url == "/secure"
        assert s.port == 443
        assert s.ssl is True

    def test_parses_custom_port(self, mock_counter):
        s = Striker("http://example.com:8080/test", 5, mock_counter)
        assert s.host == "example.com"
        assert s.port == 8080

    def test_empty_path_defaults_to_slash(self, mock_counter):
        s = Striker("http://example.com", 5, mock_counter)
        assert s.url == "/"

    def test_nr_socks_set(self, mock_counter):
        s = Striker("http://example.com/", 42, mock_counter)
        assert s.nr_socks == 42

    def test_referers_include_host(self, striker):
        assert any("example.com" in ref for ref in striker.referers)


class TestBuildBlock:
    """Tests for the random-string helper."""

    def test_returns_correct_length(self, striker):
        for size in (1, 5, 10, 50):
            assert len(striker.buildblock(size)) == size

    def test_returns_alphanumeric_only(self, striker):
        block = striker.buildblock(200)
        assert block.isalnum(), f"Non-alphanumeric characters found in: {block}"

    def test_returns_string(self, striker):
        assert isinstance(striker.buildblock(8), str)

    def test_zero_length(self, striker):
        assert striker.buildblock(0) == ""


class TestGenerateQueryString:
    """Tests for query-string generation."""

    def test_returns_string(self, striker):
        result = striker.generateQueryString(3)
        assert isinstance(result, str)

    def test_correct_number_of_pairs(self, striker):
        for amount in (1, 3, 5):
            qs = striker.generateQueryString(amount)
            pairs = qs.split("&")
            assert len(pairs) == amount

    def test_pairs_have_key_value_format(self, striker):
        qs = striker.generateQueryString(4)
        for pair in qs.split("&"):
            assert "=" in pair, f"Pair missing '=': {pair}"

    def test_key_and_value_are_non_empty(self, striker):
        qs = striker.generateQueryString(3)
        for pair in qs.split("&"):
            key, value = pair.split("=", 1)
            assert len(key) >= 3
            assert len(value) >= 3


class TestGetUserAgent:
    """Tests for user-agent selection."""

    def test_returns_string(self, striker):
        ua = striker.getUserAgent()
        assert isinstance(ua, str)
        assert len(ua) > 0

    def test_custom_useragents_take_priority(self, striker):
        custom_uas = ["TestAgent/1.0", "TestAgent/2.0"]
        striker.useragents = custom_uas
        for _ in range(20):
            assert striker.getUserAgent() in custom_uas

    def test_falls_back_to_bundled_list(self, striker):
        striker.useragents = []
        ua = striker.getUserAgent()
        # Should be a plausible UA string
        assert "Mozilla" in ua or len(ua) > 10


class TestGenerateRandomHeaders:
    """Tests for HTTP header generation."""

    REQUIRED_HEADERS = {"User-Agent", "Cache-Control", "Accept-Encoding", "Connection", "Host"}

    def test_required_headers_present(self, striker):
        headers = striker.generateRandomHeaders()
        for key in self.REQUIRED_HEADERS:
            assert key in headers, f"Missing required header: {key}"

    def test_host_matches_target(self, striker):
        headers = striker.generateRandomHeaders()
        assert headers["Host"] == "example.com"

    def test_cache_control_valid(self, striker):
        for _ in range(20):
            headers = striker.generateRandomHeaders()
            cc = headers["Cache-Control"]
            assert "no-cache" in cc or "max-age" in cc

    def test_returns_dict(self, striker):
        assert isinstance(striker.generateRandomHeaders(), dict)

    def test_headers_are_strings(self, striker):
        headers = striker.generateRandomHeaders()
        for k, v in headers.items():
            assert isinstance(k, str), f"Key {k!r} is not a string"
            assert isinstance(v, str), f"Value for {k!r} is not a string"


class TestGenerateRequestUrl:
    """Tests for request URL construction."""

    def test_starts_with_path(self, striker):
        url = striker.generateRequestUrl("?")
        assert url.startswith("/path")

    def test_appends_query_string(self, striker):
        url = striker.generateRequestUrl("?")
        assert "?" in url

    def test_uses_ampersand_joiner(self, striker):
        url = striker.generateRequestUrl("&")
        assert "&" in url

    def test_url_with_existing_query(self, url_with_query, mock_counter):
        s = Striker(url_with_query, 5, mock_counter)
        # generateData picks the right joiner
        req_url, _ = s.generateData()
        assert req_url.count("?") == 1  # only one '?' in the full URL


class TestCreatePayload:
    """Tests for full payload creation."""

    def test_returns_two_element_tuple(self, striker):
        result = striker.createPayload()
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_url_is_string(self, striker):
        req_url, _ = striker.createPayload()
        assert isinstance(req_url, str)

    def test_headers_is_dict(self, striker):
        _, headers = striker.createPayload()
        assert isinstance(headers, dict)


class TestCounters:
    """Tests for success/failure counter helpers."""

    def test_inc_counter(self, striker):
        before = striker.counter[0]
        striker.incCounter()
        assert striker.counter[0] == before + 1

    def test_inc_failed(self, striker):
        before = striker.counter[1]
        striker.incFailed()
        assert striker.counter[1] == before + 1

    def test_inc_counter_multiple(self, striker):
        for _ in range(5):
            striker.incCounter()
        assert striker.counter[0] == 5
