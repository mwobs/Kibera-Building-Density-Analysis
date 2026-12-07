# Kibera Community and Public Services Map — GIS package
Compiled 27 October 2026. Data © OpenStreetMap contributors, ODbL (openstreetmap.org/copyright), including Map Kibera field mapping (mapkibera.org). OSM base timestamp of the extract: 31 May 2026 (Overpass API).

## Contents
- kibera_osm_2026.gpkg — all layers in one GeoPackage (EPSG:4326). Open directly in QGIS.
- Kibera_Community_Map.qgs — QGIS 3 project with styling and labels, pointing at the GeoPackage (project CRS EPSG:32737, UTM 37S). Open from inside this folder so the relative path resolves.
- `*.geojson` files (buildings, roads, pois, etc.) — the same layers as GeoJSON.
- `*.overpassql` files — the exact Overpass QL queries used, for re-downloading fresh data.
- build_layers.py / print_map.py — the processing and print-rendering scripts (Python, geopandas, matplotlib).
- QC_report.csv — quality-control checks and known limitations.
- build_stats.json — feature counts by class.

## Layers
| layer | features | what it is |
|---|---|---|
| kibera_extent | 1 | Union of the 15 admin_level=10 village polygons mapped by Map Kibera. Approximate. |
| villages | 28 | Village boundaries (admin_level=10) plus OSM place=neighbourhood areas (sub-villages, zones). Field `source` says which. |
| wards | 15 | Administrative wards / sub-counties (OSM relations, admin_level 6 and 8). |
| landuse | 556 | Land use, natural and leisure polygons, classed in `lu_class`. |
| buildings | 22212 | Building footprints (geometry only). |
| waterways | 124 | Rivers, streams, drains, ditches. |
| roads | 3668 | All highway ways; `road_class` = major / minor / path. |
| railway | 5 | Railway lines. |
| places | 41 | Place nodes (suburbs, quarters, neighbourhoods, localities). |
| pois | 5245 | Facilities and services; `category` and `subtype` are the classification used on the maps; `osm_id` links back to OSM. |
| nairobi_county | 1 | Nairobi County boundary (inset). |
| nairobi_major_roads | 1054 | Motorway / trunk / primary roads across Nairobi (inset). |
| nairobi_places | 103 | City and suburb place nodes across Nairobi (inset). |

## POI categories
education (School, ECD / nursery, College / vocational, Library) · health (Hospital, Clinic / health centre, Pharmacy / chemist) · community (Community / youth centre, NGO / CBO, Public space / sports ground) · worship · admin (Government / admin office, Police) · transport (Matatu / bus stage, Boda boda stage, Railway station, Railway crossing) · water (Water point / kiosk) · sanitation (Public toilet / sanitation, Waste collection point) · commerce (Market / shopping centre, Bank / ATM, Fuel station, Shop / kiosk, Eating / entertainment, Hotel / guest house).

## Known limitations (see QC_report.csv)
- Everything comes from OSM; nothing was digitised by hand. Where OSM has no feature, the map has none.
- Village boundaries overlap in places and are not universally agreed.
- ~38% of points have no name. Many small clinics are tagged amenity=hospital.
- Boda boda stages and matatu stops are thinly mapped in OSM for Kibera.
- Open Schools Kenya and KMHFL were not reachable from the build environment and are recommended cross-checks.
