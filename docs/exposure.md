---
description: "Draw a CHIME/FRB Catalog 1 exposure map with healpy, look up the exposure at a sky position and change the map resolution."
---

# Make an Exposure Map

*Author: Pragya Chawla*


An exposure map shows how long CHIME/FRB observed each part of the sky. This example uses the Catalog 1 exposure data and healpy to draw the map, look up exposure at a source position and change the map resolution.

Download the [Catalog 1 exposure data](https://www.canfar.net/storage/vault/list/AstroDataCitationDOI/CISTI.CANFAR/21.0007/data/exposure) from CANFAR. A rendering utility is also available in the [CHIME/FRB Open Data Python package](https://github.com/chime-frb-open-data/chime-frb-open-data).

???+ info ":fontawesome-brands-python: cfod"

    ```python
    from cfod.analysis import exposure
    fname = "exposure_int_20180828_20191001_transit_U_beam_FWHM-600_res_4s_0.86_arcmin.npz"
    exposure.render(filepath=fname)
    ```


## Example exposure maps

![High-resolution exposure map](static/exposure/hires.png)

![Lower-resolution exposure map](static/exposure/lowerres.png)

## Generate an exposure map

The script includes the transit filenames, converts the exposure values into hours, displays the map and looks up the exposure at FRB 20121102A. It then produces a lower-resolution version.

???+ example "Creating an exposure map for both upper and lower transits"

    ```python
    import numpy as np
    import matplotlib.pyplot as plt
    import healpy as hp
    from astropy.coordinates import SkyCoord
    import astropy.units as u

    fname_u = "exposure_int_20180828_20190702_transit_L_beam_FWHM-600_res_4s_0.86_arcmin.npz" #Upper Transit
    fname_l = "exposure_int_20180828_20190702_transit_U_beam_FWHM-600_res_4s_0.86_arcmin.npz" #Lower Transit

    with np.load(fname_u) as data:
        exposure = data["exposure"]
    
    #setting parameters for map resolution 

    # spatial
    nside = 4096
    npix = hp.nside2npix(nside)

    # temporal
    t_res = 4 
    
    # Initializing a healpy map
    hpxmap = np.zeros(npix, dtype=np.float) 
    hpxmap[0:len(exposure)] += t_res * exposure/(3600.) #seconds to hours
    hpxmap[hpxmap==0] = hp.UNSEEN #masking pixels with zero exposure
    
    # Plotting
    hp.mollview(hpxmap, coord=['C','G'], norm='log', unit="Hours")
    # Check exposure time in hours for FRB 20121102A
    coord = SkyCoord("05:31:58.70", "+33:08:52.5", frame='icrs', unit = u.deg)
    print("Exposure (in hours): %.2f"%hpxmap[hp.ang2pix(nside, coord.ra.deg, coord.dec.deg,  lonlat=True)])


    ### Obtaining a lower resolution map ###
    nside_out = 1024 
    print("Resolution of new map : %.2f arcmin"%(hp.nside2resol(nside_out, arcmin=True)))
    # Degrade healpix resolution to nside_out
    hpxmap_dg = hp.ud_grade(hpxmap, nside_out) 
    hp.mollview(hpxmap_dg, coord=['C','G'], norm='log', unit="Hours")
    ```

???+ hint

    - `nside_out` controls resolution. The original map uses `nside = 4096`. Keep the resolution at or above 512 to Nyquist-sample the CHIME/FRB beam pattern.
    - `hpxmap` holds the original HEALPix map.
    - `hpxmap_dg` holds the lower-resolution map.
    - `hp.mollview` displays a Mollweide projection of the map.
