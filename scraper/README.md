# JKT48 Scraper CLI Application

A robust, modular Python scraper for JKT48 news, members, and schedule data.

## Features

-   **News Scraper**: Fetch news with pagination support (single page, range, or all).
-   **Members Scraper**: Fetch and format member profiles from the JKT48 API.
-   **Schedule Scraper**: Fetch current/upcoming events or historical schedules by year.
-   **MongoDB Sync**: Sync fetched data directly to MongoDB with `--sync`.
-   **Robust Architecture**: Uses `curl_cffi` to mimic real browser TLS fingerprints.
-   **Automated Cloudflare Bypass**: Falls back to **FlareSolverr** (a real browser) to fetch blocked API requests when `curl_cffi` is challenged.

## Prerequisites

-   Python 3.10+
-   MongoDB (required for `--sync`)
-   [Docker](https://www.docker.com/) (Optional, for FlareSolverr Cloudflare bypass)

## Installation

1.  Clone the repository.
2.  Create a virtual environment:
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    ```
3.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4.  Setup configuration:
    ```bash
    cp cookies.example.json data/cookies.json
    ```

## Usage

The main entry point is `jkt48scraper.py`.

### News

```bash
# Fetch latest news (default: page 1)
python jkt48scraper.py --news

# Fetch specific page
python jkt48scraper.py --news 5

# Fetch range of pages
python jkt48scraper.py --news 1-10

# Fetch all available pages
python jkt48scraper.py --news all
```

### Members

```bash
python jkt48scraper.py --members
```

### Schedule

```bash
# Fetch current & upcoming events
python jkt48scraper.py --schedule

# Fetch a specific year
python jkt48scraper.py --schedule 2012

# Fetch a range of years
python jkt48scraper.py --schedule 2011-2023

# Fetch all years (2011 to present)
python jkt48scraper.py --schedule all
```

### Merging Historical Data

Merge scraped historical schedule files into a single consolidated JSON.

```bash
# Scrape AND merge
python jkt48scraper.py --schedule 2011-2023 --merge

# Merge existing files only
python jkt48scraper.py --schedule-merge
```

### Sync to MongoDB

Add `--sync` to any command to upsert fetched data into MongoDB.

```bash
python jkt48scraper.py --news --sync
python jkt48scraper.py --members --sync
python jkt48scraper.py --schedule --sync
```

Data is upserted (insert or update) based on unique IDs, so running `--sync` multiple times will never create duplicates.

## Cloudflare Bypass & Request Flow

_Last updated: 2026-12-12._

Every HTTP call in the scraper goes through one entry point: `src/agent/browser.py::request()`. It uses a two-step **escalation** strategy: a fast path first, then a real browser only when needed.

### Before (old behavior)

_In effect until 2026-12-12; replaced by the current flow below._

```mermaid
flowchart TD
    A["curl_cffi hits the API URL"] --> B{"status 200?"}
    B -->|"yes"| Z["Use data"]
    B -->|"403"| C["FlareSolverr solves the HOMEPAGE jkt48.com"]
    C --> D["Save homepage cookies"]
    D --> E["curl_cffi retries the API with the same cookies"]
    E --> F{"status 200?"}
    F -->|"yes"| Z
    F -->|"no"| G["HTTPError - data lost"]
```

The homepage is usually **not** challenged (`Challenge not detected!`), so FlareSolverr produced no usable `cf_clearance`. Replaying the old cookies through `curl_cffi` still returned 403.

### Now (new behavior)

```mermaid
flowchart TD
    A["curl_cffi hits the API URL"] --> B{"status not in 403, 429, 503?"}
    B -->|"yes"| Z["Use response"]
    B -->|"blocked or network error"| C["FlareSolverr loads the SAME API URL in a real browser"]
    C --> D{"solution.status is 200?"}
    D -->|"yes"| E["Unwrap pre-tag JSON, save cookies and User-Agent"]
    E --> Z
    D -->|"no"| F["Raise error with status and body snippet"]
```

Key differences:

-   **Which URL FlareSolverr opens**: the actual blocked API URL, not the homepage.
-   **What is used**: FlareSolverr's response body is used directly instead of being thrown away for another `curl_cffi` retry.
-   **Why it works**: `cf_clearance` is bound to the browser fingerprint and IP that solved the challenge. Letting a real browser fetch the actual URL keeps that session consistent.

Fresh cookies and the User-Agent from FlareSolverr are written to `data/cookies.json`. Empty values are ignored, so a still-valid `cf_clearance` is never wiped by a partial response.

In production (Docker), FlareSolverr is already included and configured as a service.

### Error handling

-   **Non-2xx** status (for example a Cloudflare block page): `raise_for_status()` raises `HTTPError` with the status and a short body snippet.
-   **2xx but not JSON** (for example an HTML interstitial): `.json()` raises `JSONDecodeError` with the status and a body snippet.
-   No partial data is written; saves happen only after a successful parse.

## Caveats & Limits

### Heavy historical runs (`--schedule 2011-2023`)

```bash
python jkt48scraper.py --schedule 2011-2023
```

This is a large backfill:

| Source | Approx. requests |
| --- | --- |
| Monthly listing | 13 years x 12 months = **156** |
| Per-event detail | roughly **1,000-3,000** |
| **Total** | **~1,200-3,000** |

Requests run **sequentially**, so the run time depends on how many escalate to FlareSolverr. Based on the observed logs (each FlareSolverr solve takes about 8-12 s, plus about 1 s for the failed `curl_cffi` attempt and the inter-request sleep):

| Scenario | Per request | Total time (1,200-3,000 requests) |
| --- | --- | --- |
| Best: all via `curl_cffi` | ~1 s | **~20-55 min** |
| Mixed: ~50% escalate | ~5.5 s | **~2-5 h** |
| Worst: all via FlareSolverr | ~10 s | **~3.5-8.5 h** |

Splitting the backfill per year is far safer. A single year (`--schedule 2011`) is about 210-410 requests:

| Scenario | Total time per year |
| --- | --- |
| Best | **~4-8 min** |
| Worst: all via FlareSolverr | **~35-70 min** |

The daily cron is light: it only runs `--schedule` (current plus next month) and `--news`, about 50-60 requests:

| Scenario | Total time per daily run |
| --- | --- |
| Best | **~1 min** |
| Worst: all via FlareSolverr | **~8-10 min** |

-   Requests are **sequential** (one at a time), so FlareSolverr only runs one browser at a time (about 300-600 MB peak). RAM will not explode from concurrency.
-   A very long run still risks:
    -   Cloudflare rate-limiting or IP tightening (more 403s),
    -   slowly growing FlareSolverr memory over thousands of browser sessions,
    -   `/tmp` filling up with browser profiles.

Recommendations:

-   Backfill **one year at a time** and skip years whose `data/schedule/events.schedule.<year>.json` already exists.
-   Prefer running large backfills during off-peak hours.
-   Add `/tmp` as tmpfs and a memory limit to the FlareSolverr service, and keep `restart: always`.
-   If the server IP is heavily flagged, route FlareSolverr through a residential proxy (the `proxy` field in its payload).

## Project Structure

```
.
├── jkt48scraper.py            # Main CLI entry point (Template Method pattern)
├── requirements.txt           # Python dependencies
├── cookies.example.json       # Cookie template
├── data/                      # Output directory (Persisted in Docker)
│   ├── cookies.json           # Active cookies & UA
│   ├── news.current.json
│   ├── members.current.json
│   ├── events.current.json
│   └── schedule/              # Historical schedule data
├── src/
│   ├── __init__.py
│   ├── active.members.json    # Reference member data
│   ├── db.py                  # MongoDB connection & upsert utility
│   ├── merger.py              # Logic for merging historical data
│   ├── members.py             # Members scraper module
│   ├── news.py                # News scraper module
│   ├── schedule.py            # Schedule & theater scraper module
│   ├── utils.py               # General utilities
│   └── agent/                 # Core networking & agent logic
│       ├── __init__.py
│       ├── browser.py         # Request handler with retry logic
│       ├── cookies.py         # Cookie management
│       └── flaresolverr.py    # FlareSolverr client
└── README.md
```

## Legal Disclaimer

This tool is created for **educational, research, and personal non-commercial fan projects**.

1.  **Public Data**: This scraper only accesses data that is publicly available on the JKT48 website. It does not attempt to bypass authentication for private data or exploit security vulnerabilities.
2.  **Server Load**: The script includes rate limiting (`time.sleep`) to avoid overwhelming the target server. Users are responsible for maintaining reasonable request rates.
3.  **Terms of Service & Robots.txt**: Users should verify the Terms of Service (ToS) of the target website. 
    > **Note**: As of the creation of this project, `https://jkt48.com/robots.txt` contains:
    > ```
    > User-agent: *
    > Sitemap: http://jkt48.com/sitemap/xml
    > ```
    > This implies that the site **allows** automated access (`Disallow` is empty). However, standard web etiquette (politeness, rate limiting) must still be followed to respect server resources. The developers are not responsible for any misuse.
4.  **Copyright**: All data scraped belongs to its respective owners (JKT48 Operation Team). Do not use the data for commercial purposes without permission.

## License

[MIT](../LICENSE)

**Clarification**: The MIT License applies to the **source code** of this tool. The **data** scraped using this tool belongs to JKT48 and is subject to their terms. Users strictly responsible for how they use the data.
