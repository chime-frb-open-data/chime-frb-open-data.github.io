---
description: "Use the CHIME/FRB beam model from the First CHIME/FRB Catalog to compute the telescope's response across sky positions and frequencies."
---

# Using the CHIME/FRB Beam Model

*Authors: Paul Scholz, Marcus Merryfield*

The CHIME/FRB beam model describes how the telescope responds to signals at different positions and frequencies. This tutorial accompanies the beam model used in the First CHIME/FRB Catalog. Installation instructions are available in the [beam model repository](https://github.com/chime-frb-open-data/chime-frb-beam-model).

The composite model combines the synthesized FFT beams and the CHIME primary beam. The primary beam continues to be refined, and the composite model may change with future releases. [Primary beam calibration paper](https://arxiv.org/abs/2201.11822)

## Coordinate Conventions

The beam grid uses the following angular coordinates.

- In the grid we use x and y as coordinates which are angles in degrees from the origin.
- As an origin, (x,y)=(0,0), we use the zenith, which the beam grid is centered on.
- With zenith as the origin, y is degrees north from zenith and x is degrees west from the meridian (i.e. increasing hour angle).

These conventions reflect how the L0 pipeline forms beams.

- The four rows of NS beams will be parallel to meridian
    - The spacings of rows are arbitrary, and we have freedom of where to put them

- Beams will be spaced in each row as a function of zenith angle, ZA
    - Within each row of 256 beams the spacings are fixed based on the FFT (spaced evenly in `sin(ZA)`)

Beams IDs are numbered so that the first digit is the S-N running column (i.e 0-3) and the next three digits are the E-W running column.

- Beam 0001 is the most south-east beam (Beams X000 are used to process the incoherent beam)
- Beam 0255 is the most north-east beam
- Beam 3001 is the most south-west beam
- Beam 3255 is the most north-west beam

![formed beams](static/beam-model/chime_formed_beams.png)
*Diagram of beam labelling. Z denotes the location of zenith in the grid and P denotes the North Celestial Pole. Credit: Mark Halpern*

The following figures show how beam-grid coordinates relate to equatorial coordinates. The first maps arcs of constant beam-grid y onto the sky.

![constant y to equatorial](static/beam-model/beam_arcs_in_ra_dec.png)
*Arcs of constant y in equatorial coordinates. Each plotted arc corresponds to the center of a
beam row that is labelled with its NS index. The horizon is represented by a dashed line. Credit: Paul Scholz*

This view shows how the telescope responds away from the meridian.

- Since the synthesized beams in the EW direction (where CHIME has only 4 elements forming
interferometric baselines) have significant sidelobe structure that is not as suppressed as in the NS
direction (where CHIME has 256 elements), these arcs are a representation of the strip of the sky
a given beam row is sensitive to.
- The arcs of constant *y* arc downwards in declination as one moves away from the meridian. That
means that the sidelobes of beams are always sensitive to sources at lower declination than their
nominal positions.

![constant dec to beam](static/beam-model/source_arcs_in_x_y.png)
*Arcs of constant declination in beam grid coordinates. Each arc corresponds to a declination
shown in the legend. Tick marks on the arcs represent the distance a source travels in an hour. The
location of beam rows are shown on the meridian as their NS indexes. The horizon is represented by a
dashed line. Credit: Paul Scholz*

This view shows how sources move through the beam grid.

- At high declinations, sources spend a lot of time within the beam grid, (and thus the main lobe
of the telescope primary beam) and so we have a large amount of exposure time near the North
Celestial Pole (NCP).
- Near the NCP, RA changes very rapidly for small separations on the sky. For example, at decl. = 85◦
(∼beam row 214), beam columns 0 and 3 are separated by 15◦ (1 hour) in RA.
- Sources on the sky that are detected outside of the beam grid will always appear at y’s higher than
during their transits. This can be seen in Figure 2 where the declination arcs turn upwards. This
means that sidelobe detections will occur at higher beam rows than at transit and their localizations
will assign a higher declination than the actual source.

## Generating beam model sensitivities

The `get_sensitivity` method accepts three arrays.

| Input | Shape | Description |
| --- | --- | --- |
| Beam numbers | `(N,)` | Identifiers for the beams to evaluate. |
| Positions | `(M, 2)` | The (x, y) coordinates in the beam grid. |
| Frequencies | `(K,)` | Frequencies at which to calculate sensitivity. |

The returned array has shape `(M, N, K)`.

The following example calculates the sensitivity of a single beam at one position across the full CHIME/FRB frequency band. Radio frequency interference prevents reliable modelling at some frequencies, which are usually also masked in the detected FRB data. To interpolate through those missing frequencies, use the `interpolate_bad_freq` option.

**Hint:** to get the most accurate CHIME/FRB-specific values, use the `chime-frb-constants` package, installable via `pip install chime-frb-constants`.

???+ Example "Beam coordinates"
    ```python
    import numpy as np
    import chime_frb_constants
    import cfbm

    # First create a beam model object of the CHIME/FRB composite beam model
    bm = cfbm.CompositeBeamModel(interpolate_bad_freq=False)

    # First choose a beam number (here we'll use only one)
    beam_no = [1064]

    # Next choose a position in the beam. We'll use the center of our chosen beam
    # at 600 MHz (note the beam shape & size change as a function of frequency)
    pos = bm.get_beam_positions(beam_no, freqs=[600])

    # In this example, squeeze the unused array dimensions, as get_beam_positions 
    # returns an NxMx2 array where N is the length of the beam number array and M 
    # is the length of the frequencies array
    pos = np.squeeze(pos)

    # The last ingredient is a list of frequencies: we'll get beam sensitivities
    # for all 16k frequencies in chime_frb_constants
    freqs = chime_frb_constants.FREQ

    # Finally, calculate the sensitivities
    sensitivities = bm.get_sensitivity(beam_no, pos, freqs)

    # Once again, in this example we'll squeeze unused array dimensions
    sensitivities = np.squeeze(sensitivities)
    
    # Now we have our array of sensitivities representing the beam sensitivity in
    # beam 1064, at 16384 frequencies from 400 to 800 MHz, and at the position of the
    # 600 MHz beam center!
    ```

### Calculate sensitivity in celestial coordinates

You can also specify a source by its right ascension (RA), declination and observation time. The `cfbm.get_position_from_equatorial` function converts sky coordinates to the beam grid, and `cfbm.get_equatorial_from_position` performs the reverse conversion.

???+ Example "Sky coordinates"
    ```python
    from datetime import datetime
    import numpy as np
    import chime_frb_constants
    import cfbm

    # Create a beam model, choose a beam number, and generate the frequencies as before
    bm = cfbm.CompositeBeamModel(interpolate_bad_freq=False)
    beam_no = [1064]
    freqs = chime_frb_constants.FREQ

    # Setting the RA and Dec coordinates, choosing a time, and getting the corresponding
    # x and y coordinates
    ra = 370.7
    dec = 24.0
    t = datetime(year=2022, month=1, day=1)
    x, y = cfbm.get_position_from_equatorial(ra, dec, t)
    pos = np.array([x,y])

    # Finally, get the beam sensitivities with the (x,y) position and squeeze
    # unused dimensions
    sensitivities = bm.get_sensitivity(beam_no, pos, freqs)
    sensitivities = np.squeeze(sensitivities)
    ```

![example sensitivities](static/beam-model/example_beam_spectrum.png)
*A plot of the sensitivities generated in the first example. Credit: Marcus Merryfield*

The sensitivity values range from zero to slightly above one, relative to the center of the CHIME primary beam.