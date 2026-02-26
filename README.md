# Saphyra

A Python 3 HTTP stress-testing tool.

> ⚠️ **For authorised testing only.** Only run against systems you own or have explicit written permission to test.

---

## Requirements

- Python ≥ 3.8
- No runtime dependencies (standard library only)

Optional — scraping new UA lists:
```
pip install beautifulsoup4
```

---

## Usage

```bash
python saphyra.py <url> [options]
```

| Option | Default | Description |
|---|---|---|
| `-h` / `--help` | — | Show help |
| `-d` / `--debug` | off | Enable debug output |
| `-w` / `--workers` | 50 | Concurrent workers |
| `-s` / `--sockets` | 4000 | Sockets per worker |
| `-m` / `--method` | `get` | HTTP method: `get`, `post`, `random` |
| `-u` / `--useragents` | bundled | Path to a custom UA list (one per line) |

**Examples:**

```bash
# Basic GET flood
python saphyra.py http://example.com/

# POST flood, 100 workers, 2000 sockets each
python saphyra.py http://example.com/ -m post -w 100 -s 2000

# Custom user-agent list
python saphyra.py http://example.com/ -u my_uas.txt
```

---

## Update the bundled user-agent list

```bash
python util/getuas.py "http://www.useragentstring.com/pages/useragentstring.php?typ=Browser" \
  >> lists/useragents.txt
```

---

## Development

```bash
# Install dev tools
pip install pytest pytest-cov ruff

# Run tests
pytest

# Lint
ruff check .

# Format
ruff format .
```

CI runs automatically on every push via GitHub Actions (see `.github/workflows/ci.yml`).
