---
title: Read Catalog 1
description: "Read the First CHIME/FRB Catalog into Python from its CSV or FITS file."
---

# Read Catalog 1

*Authors: Alice Curtin, Sabrina Berger*

!!! tip "Looking for Catalog 2?"

    This tutorial covers Catalog 1. For the newer Catalog 2, see [Read Catalog 2](catalog2/read.md).

Download the First CHIME/FRB Catalog from the [CHIME/FRB Public Database](https://chime-frb.ca/catalogs/catalog1). The examples below show how to read it in Python from a CSV or FITS file. Use the downloaded filename in place of `catalog1.csv` or `catalog1.fits` if they differ.

## Load the catalog

???+ example "Read the CHIME/FRB Catalog"

    === "Pandas Dataframe"

        ```python
        import numpy as np
        import pandas as pd
        # csv file columns (extracted directly from the list that is presented in the Catalog 1 paper)
        col_list = ['tns_name', 'previous_name','repeater_name','ra','ra_err','ra_notes','dec','dec_err','dec_notes',
            'gl','gb','exp_up','exp_up_err','exp_up_notes','exp_low','exp_low_err', 'exp_low_notes', 'bonsai_snr',
            'bonsai_dm','low_ft_68','up_ft_68','low_ft_95','up_ft_95','snr_fitb','dm_fitb','dm_fitb_err',
            'dm_exc_ne2001','dm_exc_ymw16','bc_width','scat_time','scat_time_err','flux','flux_err','flux_notes',
            'fluence','fluence_err','fluence_notes','sub_num','mjd_400','mjd_400_err','mjd_inf','mjd_inf_err',
            'width_fitb','width_fitb_err','sp_idx','sp_idx_err','sp_run','sp_run_err',
            'high_freq','low_freq','peak_freq', 'excluded_flag']  
        # reading in the csv file
        df = pd.read_csv("catalog1.csv",usecols=col_list)
        # The Catalog 1 Data now lives in df. You can view they keys for examples with: 
        print(df.keys())
        ```

    === "FITS"

        ```python
        # use the fits file reader in astropy
        from astropy.io import fits
        fits_catalog = "catalog1.fits"
        # open the fits file with a context manager, i.e., using with
        with fits.open(fits_catalog) as hdul:
        # The Catalog 1 Data now lives in hdul. You can view more information about the file with: 
            hdul.info()        
        ```

## Read the catalog with cfod

The [CHIME/FRB Open Data Python package](https://github.com/chime-frb-open-data/chime-frb-open-data) also provides access to the catalog.

???+ info ":fontawesome-brands-python: cfod"

    
    === "Dictionary"

        ```python
        from cfod import catalog
        data = catalog.as_dict()
        ```
    
    === "JSON"

        ```python
        from cfod import catalog
        data = catalog.as_json()
        ```
    
    === "List"

        ```python
        from cfod import catalog
        data = catalog.as_list()
        ```
    
    === "Dataframe"

        ```python
        from cfod import catalog
        data = catalog.as_dataframe()
        ```

    === "FITS"

        ```python
        from cfod import catalog
        data = catalog.as_dataframe()
        ```

    
