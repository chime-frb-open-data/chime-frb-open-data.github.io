---
description: "The file formats of CHIME/FRB and CHIME/Pulsar data: msgpack intensity data, filterbank, and NumPy archives for processed intensity and baseband data."
---

# Data Formats

CHIME/FRB uses MessagePack for raw channelized intensity data and NumPy archives for processed intensity and baseband data. CHIME/Pulsar uses the filterbank format.

For details about the instrument, see the [CHIME/FRB system overview](https://arxiv.org/pdf/1803.11235.pdf).

## msgpack
`msgpack` data is the beamformed and channelized intensity data which consists of `16384` frequency channels at `1ms` cadence. This data is scaled, offset, and packed into 8-bit integer files, each consisting of `1.00663296s` worth of data.

To read and uncompress the msgpack data into NumPy arrays, see the [`cfod`](https://github.com/chime-frb-open-data/chime-frb-open-data) Python package.

## filterbank
Filterbank data for the fast radio bursts presented in the data release were analyzed using the publicly available packages [`presto`](https://www.cv.nrao.edu/~sransom/presto/) and [`sigproc`](http://sigproc.sourceforge.net).

## npz
An NPZ file is a ZIP archive of named NumPy arrays. The arrays are loaded when accessed by name. See [Archived Release Code](code.md) for publication-specific examples and the [NumPy documentation](https://numpy.org/doc/stable/reference/generated/numpy.load.html) for details.

## h5
The Hierarchical Data Format version 5 (HDF5) supports large and complex data products. It organizes arrays into datasets and groups, similar to files and folders. The waterfall and localization tutorials use this format.
