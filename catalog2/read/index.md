# Read Catalog 2

The [Second CHIME/FRB Catalog](https://chime-frb.ca/catalogs/catalog2) is available in several file formats. This guide shows you how to load the catalog into Python, work with its burst measurements and identify repeating sources.

The examples use release `20251231`. Download the file in your preferred format from the catalog page. The [column glossary](https://chime-frb.ca/catalogs/catalog2#columns) describes the quantities in the catalog.

## Load the table

Choose the format you downloaded. All examples produce a Pandas DataFrame called `bursts`.

**CSV**

```python
import pandas as pd

bursts = pd.read_csv("chimefrbcat2.csv", dtype={"event_id": str})
```

**JSON**

```python
import json

import numpy as np
import pandas as pd

with open("chimefrbcat2.json", encoding="utf-8") as file:
    bursts = pd.DataFrame(json.load(file)).replace("", np.nan)
```

The release file uses `NaN` to represent missing numbers. Python accepts this syntax. Strict JSON parsers require standard JSON, which is available through the [public API](https://docs.chime-frb.ca/api/index.md).

**FITS**

```python
import numpy as np
from astropy.table import Table

table = Table.read("chimefrbcat2.fits")
table.convert_bytestring_to_unicode()
bursts = table.to_pandas().replace("", np.nan)
```

The Astropy table retains the original column units. You can access a column's unit with `table["dm_fitb"].unit`.

**NumPy**

```python
import numpy as np
import pandas as pd

bursts = pd.DataFrame(np.load("chimefrbcat2.npy")).replace("", np.nan)
```

After loading the table, inspect the first few rows or list the column names.

```python
print(bursts.head())
print(bursts.columns)
```

The examples normalize empty text fields to `NaN` where needed. If you combine different formats or join the catalog with external data, ensure that `event_id` is treated as a string.

**Working with data from the API**

You can retrieve the same catalog entries programmatically using the [public API](https://docs.chime-frb.ca/api/#fetch-a-full-catalog). Missing measurements are represented by JSON `null`, and empty text fields may remain empty strings.

## Bursts and sub-bursts

Each row describes a sub-burst. A burst containing several sub-bursts appears in several rows with the same `tns_name`. The `sub_num` column numbers the sub-bursts from zero in arrival order. On the Public Database, the displayed numbering starts at one.

The release used here contains 4,539 distinct bursts in 5,045 rows.

To work with one row per burst, select the first sub-burst.

```python
per_burst = bursts[bursts["sub_num"] == 0]

print(len(per_burst), "bursts")
```

If you are analyzing arrival times or fitted burst shapes, use the full table. You can see the difference by selecting a burst with multiple sub-bursts.

```python
columns = ["tns_name", "sub_num", "dm_fitb", "width_fitb"]
print(bursts.loc[bursts["tns_name"] == "FRB20180814B", columns])
```

You will see two rows with the same dispersion measure (DM) and different fitted widths. Burst-level properties such as position, fluence and exposure repeat on each row.

**Which measurements vary by sub-burst?**

The sub-burst measurements are the arrival times (`mjd_400`, `mjd_inf`), fitted width (`width_fitb`), spectral index and running (`sp_idx`, `sp_run`), and frequency measurements (`peak_freq`, `low_freq`, `high_freq`), along with their uncertainties.

Catalog names in Python have no space, for example `FRB20180814B`. The Public Database displays the name as FRB 20180814B.

## Identify repeating sources

The `repeater_name` column identifies the repeating source associated with a burst. Use the burst-level table from the previous section when counting bursts.

```python
from_repeaters = per_burst[per_burst["repeater_name"].notna()]

# Count the bursts from each repeating source.
counts = from_repeaters["repeater_name"].value_counts()
print(counts.head())
```

To select bursts from one source, filter by its repeater name.

```python
source = from_repeaters[from_repeaters["repeater_name"] == "FRB20180916B"]
```

## Understand the measurements

### Units and definitions

Use the [column glossary](https://chime-frb.ca/catalogs/catalog2#columns) to check a column's definition and unit before analyzing it. The same metadata is available through the API.

```python
import requests

response = requests.get(
    "https://chime-frb.ca/api/v1/catalogs/catalog2",
    params={"version": "20251231"},
    timeout=30,
)
response.raise_for_status()

glossary = {column["key"]: column for column in response.json()["columns"]}
print(glossary["mjd_400"]["description"])
```

### Missing values

Some measurements are missing. Check the associated notes columns for information that may help explain why.

| Notes column    | Describes                                                           |
| --------------- | ------------------------------------------------------------------- |
| `ra_dec_notes`  | Position measurements, including cases such as sidelobe detections. |
| `exp_notes`     | Exposure measurements.                                              |
| `fluence_notes` | Flux and fluence measurements.                                      |
| `notes_fitb`    | Burst fitting.                                                      |

To see how many bursts are missing measurements you need, use `isna()` on the burst-level table.

```python
print(per_burst[["ra", "dm_fitb", "fluence", "scat_time"]].isna().sum())
```

### Flags

The catalog includes flags that provide additional information about an event or its measurements. Each flag contains `1` when the condition applies and `0` otherwise.

| Flag                   | Meaning when set to 1                                                              |
| ---------------------- | ---------------------------------------------------------------------------------- |
| `excluded_flag`        | Exclude from parameter inference because of non-nominal telescope operation.       |
| `sidelobe_flag`        | Detected in a sidelobe of the primary beam.                                        |
| `citizen_science_flag` | Low signal-to-noise event first identified by citizen scientists on Zooniverse.    |
| `intrachan_flag`       | Intrachannel dispersion was not modelled in the fit.                               |
| `fluence_win_extended` | The burst window was extended for the flux and fluence estimate.                   |
| `catalog1_flag`        | The burst also appears in [Catalog 1](https://docs.chime-frb.ca/catalog/index.md). |
| `catalog1_param_flag`  | Fitburst results, flux and fluence estimates, or both were taken from Catalog 1.   |

For a sample that excludes bursts flagged for parameter inference, use the following filter.

```python
sample = per_burst[per_burst["excluded_flag"] == 0]
```

### Arrival times

Arrival times are expressed as Modified Julian Dates (MJD) in the UTC time scale, at the CHIME observatory. `mjd_400` is referenced to 400.1953125 MHz, and `mjd_inf` is referenced to infinite frequency.

Convert the times to readable UTC dates with Astropy.

```python
from astropy.time import Time

arrival = Time(per_burst["mjd_400"].to_numpy(), format="mjd", scale="utc")
print(arrival[:2].isot)
```

## Related guides

- [Get Waterfalls and Localizations](https://docs.chime-frb.ca/catalog2/plots/index.md) for downloading and working with individual burst plots and science data.
- [Public API](https://docs.chime-frb.ca/api/index.md) for accessing a release or selected measurements without downloading the catalog manually.
