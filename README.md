# Kibera Building Density Analysis — GIS Project

**Location:** Kibera, Nairobi County, Kenya  
**Project type:** Geographic Information Systems (GIS) and Spatial Analysis  
**Primary focus:** Building Density Analysis  
**Data sources:** OpenStreetMap (OSM) and Map Kibera  
**Coordinate Reference Systems:** EPSG:4326 and EPSG:32737

## 1. Project Overview

This project focuses on analysing and visualising building density across Kibera, Nairobi County, Kenya.

The main objective was to examine the spatial distribution and concentration of buildings across Kibera's villages using geospatial data. The project involved collecting, processing, managing and visualising building footprints alongside administrative village boundaries using QGIS and other geospatial tools.

The analysis also incorporates health facility locations to provide additional spatial context and explore how healthcare facilities are distributed in relation to building density.

The project demonstrates the use of GIS techniques in understanding settlement patterns, urban development and the spatial distribution of community infrastructure.

### Project Map Preview

The following map illustrates the spatial distribution of health facilities and building density across the selected Kibera study area.

![Kibera Building Density Analysis](06_Map_Previews/Kibera_Final_Map.png)

## 2. Project Objectives

- Map and analyse the distribution of building footprints across Kibera.
- Examine building concentration across different villages.
- Visualise building density using graduated map symbology.
- Explore the spatial relationship between health facility locations and building concentration.
- Apply coordinate reference systems and spatial data processing techniques.
- Produce clear and informative maps for spatial interpretation.

## 3. Project Structure

The project is organised into six main folders to support efficient data management, accessibility and reproducibility.

| Folder | Description |
|---|---|
| `01_Main_Analysis/` | Main building density analysis, QGIS project files and processed spatial datasets. |
| `02_Health_Facilities/` | Health facility datasets and supporting spatial files. |
| `03_Community_Mapping/` | Community mapping datasets, QGIS project files and OpenStreetMap data. |
| `04_Supporting_Data/` | Supporting GeoJSON datasets and Overpass QL queries. |
| `05_Scripts_and_Reports/` | Python processing scripts, statistical outputs and quality-control reports. |
| `06_Map_Previews/` | Final map exports and visual project outputs. |

Additional supporting directories include:

- `Health_Facilities_Data/` — supporting health facility source data.
- `Kibera_GIS_Package/` — consolidated GIS project package containing datasets, scripts, queries and documentation.

## 4. Project Contents and Key Files

The repository contains the following datasets, QGIS projects and processing scripts:

| File | Description |
|---|---|
| `Kibera_Health_and_Building_Density_Map.qgz` | QGIS project showing health facility locations in relation to building density. |
| `Kibera_Community_Map.qgs` | Supplementary map showing community facilities and public services. |
| `kibera_osm_2026.gpkg` | Main GeoPackage containing extracted OpenStreetMap layers (EPSG:4326). |
| `Buildings_UTM32737.gpkg` | Building footprints reprojected to EPSG:32737. |
| `Villages_UTM32737.gpkg` | Village boundaries in EPSG:32737. |
| `Kibera_15_Admin_Villages.gpkg` | Administrative village boundary dataset. |
| `Village_Building_Counts.gpkg` | Village-level building count results. |
| `Kibera_Health_Facilities` | Health facility spatial dataset. |
| `*.geojson` | Individual spatial datasets, including buildings, roads and points of interest. |
| `*.overpassql` | Overpass QL queries used to retrieve OpenStreetMap data. |
| `build_layers.py` | Python script for processing and preparing spatial layers. |
| `print_map.py` | Python script for rendering maps. |
| `QC_report.csv` | Quality-control checks and documented data limitations. |
| `build_stats.json` | Feature counts and statistics by class. |

## 5. Spatial Datasets

The main GeoPackage contains the following spatial layers:

| Layer | Features | Description |
|---|---:|---|
| `kibera_extent` | 1 | Approximate boundary of the Kibera study area. |
| `villages` | 28 | Village boundaries and neighbourhood areas. |
| `wards` | 15 | Administrative wards and sub-counties. |
| `landuse` | 556 | Land-use, natural and leisure polygons. |
| `buildings` | 22,212 | Building footprint geometries used in the density analysis. |
| `waterways` | 124 | Rivers, streams, drains and ditches. |
| `roads` | 3,668 | Road networks classified by road type. |
| `railway` | 5 | Railway lines. |
| `places` | 41 | Neighbourhoods, localities and other place features. |
| `pois` | 5,245 | Points of interest and community facilities. |
| `nairobi_county` | 1 | Nairobi County boundary. |
| `nairobi_major_roads` | 1,054 | Major roads across Nairobi County. |
| `nairobi_places` | 103 | City and suburb place locations. |

## 6. Building Density Analysis

Building footprints form the primary dataset for this project.

The building layer was used to examine the spatial distribution and concentration of buildings within Kibera. Village boundaries provided the administrative framework for comparing building counts across different areas.

The analysis included:

- Preparing and managing building footprint data.
- Working with village boundary datasets.
- Reprojecting spatial datasets to WGS 84 / UTM Zone 37S (EPSG:32737) for metric spatial operations.
- Counting building footprints within individual villages.
- Visualising building concentration and spatial variation across the study area.

The resulting village building counts provide an indication of the concentration of mapped buildings in different parts of Kibera.

**Methodological note:** Village-level building counts represent the number of mapped building footprints within each village. They indicate building concentration but should not automatically be interpreted as area-normalised density (such as buildings per square kilometre) unless a separate area-based calculation has been performed.

## 7. Health and Building Density Analysis

An additional map explores the distribution of health facilities in relation to building density.

The analysis combines health facility point locations, building footprints and village boundaries to provide a spatial overview of healthcare infrastructure within the study area.

Additional datasets used include:

- `Kibera_Health_Facilities` — health facility point locations.
- `Buildings_UTM32737.gpkg` — building footprints reprojected to EPSG:32737.
- `Villages_UTM32737.gpkg` — village boundaries in EPSG:32737.
- `Kibera_15_Admin_Villages.gpkg` — administrative village boundaries.
- `Village_Building_Counts.gpkg` — building counts calculated for individual villages.

## 8. Supporting Community and Public Services Data

The project also includes supporting OpenStreetMap points of interest classified into the following categories:

- **Education:** Schools, early childhood centres, colleges and libraries.
- **Health:** Hospitals, clinics, health centres and pharmacies.
- **Community:** Youth centres, NGOs, CBOs and public spaces.
- **Worship:** Places of worship.
- **Administration:** Government offices and police facilities.
- **Transport:** Matatu stages, boda boda stages and railway facilities.
- **Water:** Water points and kiosks.
- **Sanitation:** Public toilets and waste collection points.
- **Commerce:** Markets, shops, banks, fuel stations and other commercial facilities.

These datasets provide additional context about the distribution of community services and infrastructure.

## 9. Tools and Technologies

The project involved the use of:

- **QGIS 3:** Spatial data management, processing, analysis and cartographic visualisation.
- **OpenStreetMap:** Source of building footprints, roads, village boundaries and points of interest.
- **Overpass API:** Retrieval of OpenStreetMap geospatial data.
- **Python:** Geospatial data processing and map rendering.
- **GeoPackage:** Storage and management of spatial datasets.
- **GeoJSON:** Exchange and representation of geographic data.

## 10. Coordinate Reference Systems

Two coordinate reference systems were used:

- **EPSG:4326 — WGS 84:** Used for the original geographic datasets.
- **EPSG:32737 — WGS 84 / UTM Zone 37S:** Used for projected spatial analysis and metric measurements.

The projected CRS supports spatial operations involving distances and areas in metres.

## 11. Data Sources and Acknowledgements

The primary geospatial data was obtained from OpenStreetMap, including data contributed through Map Kibera community mapping initiatives.

- OpenStreetMap: https://www.openstreetmap.org/
- OpenStreetMap Copyright and Licence: https://www.openstreetmap.org/copyright
- Map Kibera: https://mapkibera.org/

OpenStreetMap data is available under the Open Database Licence (ODbL).

**OSM extract timestamp:** 31 May 2026  
**Package compilation date:** 27 October 2026

## 12. Data Limitations

The project has the following known limitations:

- All mapped features originate from OpenStreetMap; unmapped features are not represented.
- Village boundaries overlap in some locations and are not universally agreed upon.
- Approximately 38% of points of interest have no recorded name.
- Some small clinics may be classified under broader healthcare tags.
- Matatu stops and boda boda stages are not comprehensively mapped.
- Additional datasets from Open Schools Kenya and the Kenya Master Health Facility List (KMHFL) are recommended for further validation.

Building counts represent mapped building footprints and should not be interpreted as exact population figures or complete building inventories.

## 13. Project Outputs

The project includes:

1. A building density analysis of Kibera's villages.
2. A health facility and building density map.
3. A supplementary community and public services map.
4. Processed geospatial datasets and supporting analysis files.
5. Python scripts and quality-control reports supporting the spatial data workflow.

## 14. Conclusion

This project demonstrates the application of Geographic Information Systems techniques in analysing building distribution, settlement patterns and community infrastructure in Kibera, Nairobi County.

Through spatial data collection, processing, coordinate reference system management, spatial analysis and cartographic visualisation, the project provides insights into the distribution of mapped buildings and health facilities across the study area.

The project also demonstrates practical experience with QGIS, OpenStreetMap, Python, GeoPackage, GeoJSON and spatial data management.

## 15. Licence and Attribution

Geospatial data sourced from OpenStreetMap is subject to the Open Database Licence (ODbL).

© OpenStreetMap contributors. Data attribution: https://www.openstreetmap.org/copyright

Please refer to the applicable licences and attribution requirements for any additional datasets incorporated into the project.
