# Public API

CHIME/FRB provides a Public API to search catalog entries, retrieve the measurements for an individual burst, or find links to release files and plots. The API is read-only and returns JSON over HTTPS. It requires no account or API key.

You can use the API in your browser, with command-line tools such as `curl`, or in Python with the `requests` library.

If you prefer to work with a local copy of the data, see [Read Catalog 2](https://docs.chime-frb.ca/catalog2/read/index.md).

## Make your first request

All endpoints start with `https://chime-frb.ca/api/v1`. The examples on this page use Python and the `requests` library.

Start by listing the published catalogs and their latest versions.

```python
import requests

API = "https://chime-frb.ca/api/v1"

response = requests.get(f"{API}/catalogs", timeout=30)
response.raise_for_status()

for catalog in response.json()["catalogs"]:
    if catalog["published"]:
        print(catalog["id"], catalog["latest_version"])
```

You'll use the catalog ID (for example, `catalog2`) in subsequent requests. You can also [view the catalog list as JSON](https://chime-frb.ca/api/v1/catalogs) in your browser.

## Search and filter a catalog

The `/bursts` endpoint returns catalog entries a page at a time. Use query parameters to narrow your search or select the measurements you need.

This example finds entries associated with the repeating source FRB 20180916B, sorted by arrival time.

```python
response = requests.get(
    f"{API}/catalogs/catalog2/bursts",
    params={
        "q": "FRB20180916B",
        "sort": "mjd_400",
        "fields": "mjd_400",
        "per_page": 10,
    },
    timeout=30,
)
response.raise_for_status()
page = response.json()

for row in page["rows"]:
    print(row["tns_name"], row["mjd_400"])
```

The `rows` array contains the requested entries. The response also includes the total number of matching rows, the current page and a link to the next page.

**Rows and bursts**

In Catalog 2, a row represents a sub-burst. A burst may appear in several rows with different arrival times or fitted properties. [Read Catalog 2](https://docs.chime-frb.ca/catalog2/read/#what-a-row-is) explains how to select one row per burst. The Repeaters Catalog has rows for repeating sources.

### Query parameters

| Parameter  | Use                                                                                                                                                       |
| ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `q`        | Search by burst name, event ID, repeating source name or previous name.                                                                                   |
| `view`     | Choose `all` (default), `repeat` or `one-off`.                                                                                                            |
| `sort`     | Sort by a column key, with missing values at the end.                                                                                                     |
| `order`    | Use `asc` (default) or `desc` for the sort order.                                                                                                         |
| `page`     | Select a page, starting at 1.                                                                                                                             |
| `per_page` | Set the number of rows per page. Default 100, maximum 1,000.                                                                                              |
| `fields`   | Return selected columns, separated by commas. Available row identifiers, such as `tns_name`, `source_tns_name` and `sub_num`, are included automatically. |
| `version`  | Select a catalog release. The API uses the latest version by default.                                                                                     |

## Look up an individual burst

Append a burst's Transient Name Server (TNS) name to the endpoint. The name is case-insensitive and spaces are optional.

```python
response = requests.get(
    f"{API}/catalogs/catalog2/bursts/FRB20180725A",
    params={"version": "20251231"},
    timeout=30,
)
response.raise_for_status()
burst = response.json()

print(burst["tns_name"])
print(burst["rows"])
```

The response contains all rows for the burst, any available plots under `plots`, and links to neighboring bursts. To download plots or access the data behind them, see [Get Waterfalls and Localizations](https://docs.chime-frb.ca/catalog2/plots/index.md).

## Download a full catalog

Follow `links.next` until it is `None` (JSON `null`). Each next-page URL already includes the query parameters from your request.

For reproducible research, specify the catalog version. Use the same version when you return to an analysis after a new catalog release.

```python
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def fetch_catalog(catalog, version, fields=None):
    url = f"{API}/catalogs/{catalog}/bursts"
    params = {"version": version, "per_page": 1000}
    if fields:
        params["fields"] = ",".join(fields)

    rows = []
    with requests.Session() as session:
        retries = Retry(
            total=5, backoff_factor=1, status_forcelist=[429, 502, 503, 504]
        )
        session.mount("https://", HTTPAdapter(max_retries=retries))

        while url:
            response = session.get(url, params=params, timeout=60)
            response.raise_for_status()
            page = response.json()
            rows.extend(page["rows"])
            url = page["links"]["next"]
            params = None

    if len(rows) != page["total"]:
        raise RuntimeError(f"Expected {page['total']} rows, got {len(rows)}")

    return rows
```

For example, retrieve the complete release as a Pandas DataFrame.

```python
import pandas as pd

bursts = pd.DataFrame(fetch_catalog("catalog2", "20251231"))
print(bursts.shape)
```

Pass `fields=["ra", "dec", "dm_fitb"]` if your analysis only requires those columns. The helper retries transient server errors and checks that all expected rows were received.

**Save a local copy for later analyses**

```python
import json
from pathlib import Path

path = Path("catalog2-20251231.json")
if not path.exists():
    rows = fetch_catalog("catalog2", "20251231")
    path.write_text(json.dumps(rows), encoding="utf-8")

bursts = pd.DataFrame(json.loads(path.read_text(encoding="utf-8")))
```

### Download a release file directly

A catalog's metadata includes links to its published files. If you need the entire CSV, download it directly from that list.

```python
response = requests.get(
    f"{API}/catalogs/catalog2", params={"version": "20251231"}, timeout=30
)
response.raise_for_status()
catalog = response.json()

csv_url = next(file["url"] for file in catalog["downloads"] if file["format"] == "CSV")
bursts = pd.read_csv(csv_url)
```

## API reference

All endpoints use the `GET` method. The table lists their full paths on `https://chime-frb.ca`.

| Endpoint                                   | What it returns                                                       |
| ------------------------------------------ | --------------------------------------------------------------------- |
| `/api/v1`                                  | The available endpoints and their parameters.                         |
| `/api/v1/catalogs`                         | Catalog IDs, publication and version information, and counts.         |
| `/api/v1/catalogs/{catalog}`               | A catalog release, including columns, units, downloads and citations. |
| `/api/v1/catalogs/{catalog}/bursts`        | A page of catalog rows, with pagination information.                  |
| `/api/v1/catalogs/{catalog}/bursts/{name}` | All rows for a burst, its plots and related links.                    |

The catalog metadata endpoint describes every available column under `columns`, including its key, label, unit and description. The [API quick reference](https://chime-frb.ca/tutorials#api) also lists the endpoints on the Public Database.

### Missing values

Missing measurements are represented by `null` in JSON (Python `None`). Text fields such as notes may contain empty strings. Baseband Catalog 1 also uses the value `-9999` for missing measurements.

In Catalog 2, `event_id` is a string in the API. If you are comparing the API with a CSV loaded using Pandas, ensure that identifier columns use the same type.

### If a request fails

The API returns an HTTP status code with a JSON error message. Check the message before changing or repeating your request.

| Status | What to do                                                  |
| ------ | ----------------------------------------------------------- |
| `400`  | Check that the query parameters and column names are valid. |
| `404`  | Check the catalog ID, version, burst name or endpoint.      |
| `503`  | The database is temporarily unavailable. Try again later.   |

Use `response.raise_for_status()` when making requests in Python to catch unsuccessful responses.

When you use catalog data in your research, cite the papers listed under `cite` in the catalog metadata.
