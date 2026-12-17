<div align="center">

<a href="https://chime-frb-open-data.github.io">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/chime-frb-logo-dark.png">
    <img src=".github/assets/chime-frb-logo-light.png" alt="CHIME/FRB" width="260">
  </picture>
</a>

# CHIME/FRB Open Data

Documentation and tutorials for the public data products<br>
of the CHIME/FRB Collaboration.

[![Documentation](https://github.com/chime-frb-open-data/chime-frb-open-data.github.io/actions/workflows/docs.yml/badge.svg)](https://github.com/chime-frb-open-data/chime-frb-open-data.github.io/actions/workflows/docs.yml)
[![Release](https://img.shields.io/github/v/release/chime-frb-open-data/chime-frb-open-data.github.io?label=release&color=3f51b5)](https://github.com/chime-frb-open-data/chime-frb-open-data.github.io/releases)
[![Website](https://img.shields.io/website?url=https%3A%2F%2Fchime-frb-open-data.github.io&label=website)](https://chime-frb-open-data.github.io)
[![License](https://img.shields.io/github/license/chime-frb-open-data/chime-frb-open-data.github.io?color=blue)](LICENSE)

**[Documentation](https://chime-frb-open-data.github.io)** ·
**[Public Database](https://chime-frb.ca)** ·
**[Community](https://github.com/chime-frb-open-data/community)**

</div>

---

## About

This repository contains the source for [chime-frb-open-data.github.io](https://chime-frb-open-data.github.io), the documentation site for public data products released by the [CHIME/FRB Collaboration](https://chime-frb.ca). It provides tutorials, data format descriptions and analysis examples to support the use of these data by the scientific community.

The data products themselves, including the FRB catalogs, the public API and citation information, are hosted on the **[CHIME/FRB Public Database](https://chime-frb.ca)**.

## Building locally

The site is built with [MkDocs](https://www.mkdocs.org). Install [Poetry](https://python-poetry.org) 2, preferably with [pipx](https://pipx.pypa.io/stable/how-to/install-pipx.html), then run:

```bash
conda create -n cfod-env python=3.11
conda activate cfod-env
poetry install
mkdocs serve
```

The development server runs at <http://127.0.0.1:8000> and rebuilds on changes. Without conda, Poetry creates a dedicated virtual environment, and the site is served with `poetry run mkdocs serve`.

## Contributing

Documentation pages are in `docs/`, and the site navigation is defined in `mkdocs.yml`. Pull request titles should follow the [Conventional Commits](https://www.conventionalcommits.org) specification, e.g. `docs: add localization tutorial`. All pull requests are validated with `mkdocs build --strict`, and changes merged into `master` are deployed automatically.

Questions concerning the data should be directed to the [CHIME/FRB community repository](https://github.com/chime-frb-open-data/community/issues). Issues with the documentation itself can be reported in [this repository](https://github.com/chime-frb-open-data/chime-frb-open-data.github.io/issues).

## Releases

Releases are managed with [release-please](https://github.com/googleapis/release-please) and follow calendar versioning (`vYYYY.M.PATCH`). For example, `v2026.12.0` denotes the first release of December 2026. Each release is tagged and recorded in `CHANGELOG.md`.

## Citation

Publications making use of CHIME/FRB data products should cite the corresponding CHIME/FRB Collaboration papers. The references for each catalog are listed on the [CHIME/FRB Public Database](https://chime-frb.ca/about#cite).

## License

This project is distributed under the [GNU General Public License v3.0](LICENSE).
