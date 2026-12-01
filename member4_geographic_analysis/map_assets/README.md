# Map boundary source

`states-albers-10m.json` is the projected state boundary file from **us-atlas 3.0.1**:

- Download: https://cdn.jsdelivr.net/npm/us-atlas@3.0.1/states-albers-10m.json
- Documentation: https://github.com/topojson/us-atlas
- Original geometry: U.S. Census Bureau cartographic state boundaries, 2017 edition.
- Projection: composite Albers USA. Alaska and Hawaii appear as relocated insets; their size and location relative to the mainland are not literal.
- License: see `LICENSE-us-atlas.txt` (included without modification).

The geometry provides only outlines. All statistical values are recomputed from the team's BTS flight-count summary. No airport or state-level rates are estimated: all states in a region share that region's pooled value. The map script validates coverage of the 50 states and DC and preserves polygon interior rings.

The file is bundled so rerunning the analysis does not require a download or a GIS package.
