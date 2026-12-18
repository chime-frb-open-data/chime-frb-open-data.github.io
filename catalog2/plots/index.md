# Get Waterfalls and Localizations

For many bursts in [Catalog 2](https://chime-frb.ca/catalogs/catalog2), the Public Database provides a waterfall (dynamic spectrum) plot and a localization plot. You can retrieve the images through the API or download the underlying scientific data for analysis.

This guide uses FRB 20180725A as an example. The underlying data are available from the Canadian Astronomy Data Centre (CADC) under [DOI 10.11570/25.0066](https://doi.org/10.11570/25.0066).

## Find the plots for a burst

Use the burst lookup endpoint from the [public API](https://docs.chime-frb.ca/api/index.md). The response includes the plots available for that burst.

```python
import requests

API = "https://chime-frb.ca/api/v1"

response = requests.get(
    f"{API}/catalogs/catalog2/bursts/FRB20180725A",
    params={"version": "20251231"},
    timeout=30,
)
response.raise_for_status()
burst = response.json()

for plot in burst["plots"]:
    print(plot["key"], plot["url"])
```

The URL points to an image. The `key` identifies the type of plot. For this burst, the available types are `waterfall` and `localization`.

**Plot types by catalog**

| Catalog ID             | Plot keys                                 |
| ---------------------- | ----------------------------------------- |
| `catalog2`, `catalog1` | `waterfall`, `localization`               |
| `outriggers1`          | `waterfall`, `hostGalaxy`, `localization` |
| `basecat1`             | `polarizationFdf`, `polarizationSummary`  |
| `repeaters`            | No plots                                  |

Availability varies by burst, so use the plot's `key` to identify the image you need. A burst can have a localization plot even when a waterfall image is unavailable. In Catalog 2, the plots are shared across its sub-bursts.

### Display a plot in Jupyter

If you are using a notebook, you can display the images directly from their URLs.

```python
from IPython.display import Image, display

for plot in burst["plots"]:
    display(Image(url=plot["url"], width=400))
```

### Save the images locally

The following helper downloads every available image for a named burst, preserving its file extension.

```python
from pathlib import Path
from urllib.parse import urlsplit


def save_plots(session, catalog, name, version=None, folder="plots"):
    response = session.get(
        f"{API}/catalogs/{catalog}/bursts/{name}",
        params={"version": version},
        timeout=30,
    )
    response.raise_for_status()
    burst = response.json()

    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)

    for plot in burst["plots"]:
        suffix = Path(urlsplit(plot["url"]).path).suffix
        path = folder / f"{burst['tns_name']}_{plot['key']}{suffix}"

        if not path.exists():
            image = session.get(plot["url"], timeout=60)
            image.raise_for_status()
            path.write_bytes(image.content)
```

Run it for a single burst.

```python
with requests.Session() as session:
    save_plots(session, "catalog2", "FRB20180725A", version="20251231")
```

The plots are saved in the `plots/` directory as PNG or JPEG files, depending on their original format.

### Download plots for a group of bursts

For example, select all bursts associated with FRB 20181017A from your local [catalog table](https://docs.chime-frb.ca/catalog2/read/index.md).

```python
import pandas as pd

bursts = pd.read_csv("chimefrbcat2.csv")
names = bursts.loc[
    bursts["repeater_name"] == "FRB20181017A", "tns_name"
].unique()

with requests.Session() as session:
    for name in names:
        save_plots(session, "catalog2", name, version="20251231", folder="FRB20181017A")
```

Using one session allows the requests to reuse a connection. Each burst requires an API request and an additional request for each image. For bulk downloads, the archive also contains the images in `dynamic_spectra/plots/` and `localizations/plots/`.

## Download the scientific data

If you want to change the plot or analyze the original measurements, download the corresponding HDF5 file from the Catalog 2 archive. These data are archived separately from the public API.

| Data             | Archive folder          | File name                                |
| ---------------- | ----------------------- | ---------------------------------------- |
| Dynamic spectrum | `dynamic_spectra/data/` | `{tns_name}_stokesi_dynamic_spectrum.h5` |
| Localization     | `localizations/data/`   | `{tns_name}_localization.h5`             |

You can [browse the full archive on CANFAR](https://www.canfar.net/storage/list/AstroDataCitationDOI/CISTI.CANFAR/25.0066/data) or use Python to download the files.

```python
ARCHIVE = (
    "https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/files/vault/"
    "AstroDataCitationDOI/CISTI.CANFAR/25.0066/data"
)


def download(url, path):
    with requests.get(url, stream=True, timeout=120) as response:
        response.raise_for_status()
        with open(path, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                file.write(chunk)


name = "FRB20180725A"
spectrum_file = f"{name}_stokesi_dynamic_spectrum.h5"
localization_file = f"{name}_localization.h5"

download(f"{ARCHIVE}/dynamic_spectra/data/{spectrum_file}", spectrum_file)
download(f"{ARCHIVE}/localizations/data/{localization_file}", localization_file)
```

### Read a dynamic spectrum

The spectrum files store dedispersed Stokes I data and the best-fit model, with frequency along the first array dimension and time along the second. The HDF5 attributes describe the units and how the data were prepared.

For example, inspect the available datasets and read the dispersion measure used to dedisperse the data.

```python
import h5py

with h5py.File(spectrum_file, "r") as file:
    print(list(file.keys()))
    print(file.attrs["dm_incoherent"])
    print(file["data"].attrs["description"])
```

The following datasets are especially useful for plotting and analysis.

| Dataset                              | Description                                                  |
| ------------------------------------ | ------------------------------------------------------------ |
| `data`, `model`                      | Observed, mean-normalized dynamic spectrum and fitted model. |
| `good_freq`                          | Identifies usable frequency channels.                        |
| `flag`                               | Flags for individual frequency and time samples.             |
| `index_map/freqs`                    | Channel frequencies in MHz.                                  |
| `index_map/times`                    | Time samples in seconds.                                     |
| `calibration/flux_conversion_factor` | Channel-dependent conversion factor to Jy.                   |
| `calibration/good_freq`              | Channels with valid flux calibration.                        |

**Additional metadata**

The `statistics/` group contains per-channel sample counts, means and higher central moments. `times` contains the per-channel time information, and `index_map/times_unix` gives Unix time samples. The `calibration/spectrum` dataset contains the calibration spectrum in beamformer units per Jy.

File attributes include `ref_freq` (the dedispersion reference frequency), `center_time` (the mean sub-burst arrival time) and `burst_parameters_json` (the fitburst parameters). Dataset attributes provide their definitions, units and, where relevant, equations.

### Plot the dynamic spectrum and its model

The files already contain dedispersed data. Mask unusable channels and average adjacent frequency channels to make the burst easier to see.

```python
import warnings

import matplotlib.pyplot as plt
import numpy as np

with h5py.File(spectrum_file, "r") as file:
    data = file["data"][:]
    model = file["model"][:]
    good = file["good_freq"][:]
    freqs = file["index_map/freqs"][:]
    times = file["index_map/times"][:]
    center = file.attrs["center_time"]


def downsample(array, nchan=256):
    masked = np.where(good[:, None], array, np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # Fully masked groups.
        return np.nanmean(masked.reshape(nchan, -1, array.shape[1]), axis=1)


t_ms = (times - center) * 1000
extent = [t_ms[0], t_ms[-1], freqs[0], freqs[-1]]

fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
for ax, array, title in zip(axes, [data, model], ["Data", "Model"]):
    image = downsample(array)
    lo, hi = np.nanpercentile(image, [1, 99])
    ax.imshow(image, origin="lower", aspect="auto", extent=extent, clim=(lo, hi))
    ax.set_xlim(-30, 30)
    ax.set_title(title)
    ax.set_xlabel("Time (ms)")

axes[0].set_ylabel("Frequency (MHz)")
plt.show()
```

The observed and fitted dynamic spectra have dimensionless, mean-normalized values. For flux measurements, multiply each frequency channel by its `calibration/flux_conversion_factor` and use `calibration/good_freq` to identify channels with valid calibration.

### Read a localization

The localization files contain confidence contours, a sparse HEALPix map and a gnomonic projection around the best position. The [localization tutorial](https://docs.chime-frb.ca/localization/index.md) explains how to use these representations.

To read the reported position and the coordinates of the 90% localization contours, use the following code.

```python
with h5py.File(localization_file, "r") as file:
    print("RA, Dec:", file.attrs["ra"], file.attrs["dec"], file.attrs["units"])

    for island, contour in file["contours/90"].items():
        ra, dec = contour[:]
        print(island, ra.size, "points")
```

The file includes contours at 50%, 68%, 90% and 95% confidence, with a HEALPix resolution of `nside = 4096`. Read the file and group `comments` attributes for the coordinate conventions, confidence levels and how separate beam islands are labelled.
