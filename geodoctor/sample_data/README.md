# Sample data (free beta)

`intentional_errors.gpkg` — layer `parcels_bad` with intentional issues:

- polygon overlap
- duplicate `parcel_id`
- null/empty geometry
- Arabic Yeh/Kaf and digit variants / extra whitespace / ZWNJ
- duplicate geometry

Rebuild with QGIS Python:

```bat
python-qgis-ltr.bat scripts\build_sample_data.py
```

Load the GeoPackage into QGIS, open GeoDoctor AI, select `parcels_bad`, apply presets, run checks, preview Persian cleanup, export HTML/CSV.
