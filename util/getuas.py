#!/usr/bin/env python3
"""
getuas.py - Scrape user-agent strings from useragentstring.com.

Usage:
    python util/getuas.py <url>

Example:
    python util/getuas.py "http://www.useragentstring.com/pages/useragentstring.php?typ=Browser"

Output is written to stdout (one UA per line) so you can pipe it into lists/useragents.txt:
    python util/getuas.py "<url>" >> lists/useragents.txt
"""

import sys
import urllib.request
from bs4 import BeautifulSoup  # type: ignore[import]


def scrape_user_agents(url: str) -> list[str]:
    """Fetch the page at *url* and return all UA strings found in #liste."""
    with urllib.request.urlopen(url) as response:
        html_doc = response.read()

    soup = BeautifulSoup(html_doc, "html.parser")

    liste = soup.find(id="liste")
    if liste is None:
        return []

    return [li.get_text().strip() for li in liste.find_all("li") if li.get_text().strip()]


def main() -> None:
    if len(sys.argv) <= 1:
        print(
            "No URL specified. Please supply a valid"
            " http://www.useragentstring.com/ UA list URL",
            file=sys.stderr,
        )
        sys.exit(1)

    ua_url = sys.argv[1]
    uas = scrape_user_agents(ua_url)

    if not uas:
        print(
            "No UAs found. Are you pointing at a http://www.useragentstring.com/ list?",
            file=sys.stderr,
        )
        sys.exit(1)

    for ua in uas:
        print(ua)


if __name__ == "__main__":
    main()
