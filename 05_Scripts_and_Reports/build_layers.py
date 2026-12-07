"""Convert raw Overpass JSON into cleaned GeoJSON layers for the Kibera map.
Run with: python3 -I build_layers.py
"""
import json, sys, os, collections
from shapely.geometry import LineString, Polygon, Point, MultiPolygon, mapping, shape
from shapely.ops import linemerge, unary_union, polygonize
import geopandas as gpd

RAW = os.path.join(os.path.dirname(__file__), '..', 'raw')
OUT = os.path.join(os.path.dirname(__file__), '..', 'data')
os.makedirs(OUT, exist_ok=True)

def load(name):
    with open(os.path.join(RAW, name)) as f:
        return json.load(f)

def way_coords(e):
    return [(p['lon'], p['lat']) for p in e.get('geometry', []) if p]

def write(gdf, name):
    gdf = gdf.set_crs(4326, allow_override=True)
    path = os.path.join(OUT, name + '.geojson')
    gdf.to_file(path, driver='GeoJSON')
    print(f'{name:22s} {len(gdf):6d} features')
    return gdf

stats = {}

# ---------------------------------------------------------------- lines
lines = load('kibera_lines.json')['elements']
MAJOR = {'trunk','trunk_link','primary','primary_link','secondary','secondary_link'}
MINOR = {'tertiary','tertiary_link','unclassified','residential','living_street','service','raceway','construction'}
PATHS = {'footway','path','pedestrian','steps','track','cycleway'}
roads, rails, water = [], [], []
for e in lines:
    if e['type'] != 'way' or len(way_coords(e)) < 2:
        continue
    t = e.get('tags', {})
    geom = LineString(way_coords(e))
    base = dict(osm_id=f"way/{e['id']}", name=t.get('name'))
    if 'highway' in t:
        h = t['highway']
        cls = 'major' if h in MAJOR else 'minor' if h in MINOR else 'path' if h in PATHS else 'other'
        roads.append(dict(base, highway=h, road_class=cls, surface=t.get('surface'),
                          bridge=t.get('bridge'), ref=t.get('ref'), geometry=geom))
    elif 'railway' in t and t['railway'] in ('rail','narrow_gauge','light_rail','subway','platform','station'):
        rails.append(dict(base, railway=t['railway'], geometry=geom))
    elif 'waterway' in t:
        water.append(dict(base, waterway=t['waterway'], geometry=geom))
roads = write(gpd.GeoDataFrame(roads), 'roads')
write(gpd.GeoDataFrame(rails), 'railway')
write(gpd.GeoDataFrame(water), 'waterways')
stats['roads_by_class'] = roads.road_class.value_counts().to_dict()

# ---------------------------------------------------------------- areas
areas = load('kibera_areas.json')['elements']
villages, places, landuse, wards = [], [], [], []
LU_CLASS = {
    'wood':'green','forest':'green','grass':'green','meadow':'green','grassland':'green','scrub':'green',
    'park':'green','garden':'green','recreation_ground':'green','nature_reserve':'green','pitch':'pitch',
    'playground':'pitch','sports_centre':'pitch','stadium':'pitch','water':'water','residential':'residential',
    'commercial':'commercial','retail':'commercial','military':'institutional','cemetery':'green',
    'construction':'other','brownfield':'other','sand':'other','farmland':'green','religious':'institutional',
    'industrial':'commercial','education':'institutional','railway':'other',
}
def rel_polygons(e):
    """Assemble polygons from a relation's member way geometries (out geom)."""
    outers, inners = [], []
    for m in e.get('members', []):
        if m.get('type') != 'way' or not m.get('geometry'):
            continue
        ls = LineString([(p['lon'], p['lat']) for p in m['geometry'] if p])
        (inners if m.get('role') == 'inner' else outers).append(ls)
    if not outers:
        return None
    polys = list(polygonize(unary_union(outers)))
    if not polys:
        return None
    geom = unary_union(polys)
    if inners:
        ip = list(polygonize(unary_union(inners)))
        if ip:
            geom = geom.difference(unary_union(ip))
    return geom

for e in areas:
    t = e.get('tags', {})
    if e['type'] == 'node':
        if 'place' in t:
            places.append(dict(osm_id=f"node/{e['id']}", name=t.get('name'), place=t['place'],
                               geometry=Point(e['lon'], e['lat'])))
        continue
    if e['type'] == 'way':
        c = way_coords(e)
        if len(c) < 4 or c[0] != c[-1]:
            continue
        poly = Polygon(c)
        if not poly.is_valid:
            poly = poly.buffer(0)
        if t.get('boundary') == 'administrative' and t.get('admin_level') == '10':
            villages.append(dict(osm_id=f"way/{e['id']}", name=t.get('name'), place=t.get('place'),
                                 source='OpenStreetMap / Map Kibera (admin_level=10)', geometry=poly))
        elif t.get('place') in ('neighbourhood','village','quarter') and t.get('name'):
            villages.append(dict(osm_id=f"way/{e['id']}", name=t.get('name'), place=t.get('place'),
                                 source='OpenStreetMap place area (neighbourhood)', geometry=poly))
        key = t.get('landuse') or t.get('natural') or t.get('leisure')
        if key and key in LU_CLASS:
            landuse.append(dict(osm_id=f"way/{e['id']}", name=t.get('name'), tag=key, lu_class=LU_CLASS[key], geometry=poly))
    elif e['type'] == 'relation':
        geom = rel_polygons(e)
        if geom is None:
            continue
        if t.get('boundary') == 'administrative' and t.get('admin_level') in ('6','8'):
            wards.append(dict(osm_id=f"relation/{e['id']}", name=t.get('name'), admin_level=t['admin_level'], geometry=geom))
        key = t.get('landuse') or t.get('natural') or t.get('leisure')
        if key and key in LU_CLASS:
            landuse.append(dict(osm_id=f"relation/{e['id']}", name=t.get('name'), tag=key, lu_class=LU_CLASS[key], geometry=geom))

villages = gpd.GeoDataFrame(villages)
# Dedupe: keep admin_level=10 version when the same name also exists as a place area
adm = villages[villages.source.str.contains('admin_level')]
other = villages[~villages.source.str.contains('admin_level')]
other = other[~other.name.str.lower().isin(adm.name.str.lower())]
villages = gpd.GeoDataFrame(__import__('pandas').concat([adm, other]))
villages = write(villages, 'villages')
write(gpd.GeoDataFrame(wards), 'wards')
write(gpd.GeoDataFrame(landuse), 'landuse')
write(gpd.GeoDataFrame(places), 'places')

# Kibera settlement extent = union of the Map Kibera admin_level=10 village polygons
extent_geom = unary_union(adm.geometry.values)
extent = gpd.GeoDataFrame([dict(name='Kibera (mapped extent)',
    note='Union of the 15 admin_level=10 village boundaries mapped by Map Kibera on OpenStreetMap. Approximate; village boundaries are not universally agreed.',
    geometry=extent_geom)], crs=4326)
write(extent, 'kibera_extent')
stats['villages'] = sorted(adm.name.dropna().tolist())

# ---------------------------------------------------------------- POIs
pois = load('kibera_pois.json')['elements']

def classify(t):
    a, s, h, o, l, m, pt, r, hw, sf, tr = (t.get(k) for k in
        ('amenity','shop','healthcare','office','leisure','man_made','public_transport','railway','highway','social_facility','tourism'))
    if a == 'school' or a == 'kindergarten' or a == 'college' or a == 'university' or o == 'educational_institution':
        if a == 'kindergarten' or 'ecd' in (t.get('name') or '').lower() or 'nursery' in (t.get('name') or '').lower():
            return 'education', 'ECD / nursery'
        if a in ('college','university'):
            return 'education', 'College / vocational'
        return 'education', 'School'
    if a == 'training' or a == 'library':
        return 'education', 'College / vocational' if a == 'training' else 'Library'
    if a == 'hospital' or h == 'hospital':
        return 'health', 'Hospital'
    if a in ('clinic','doctors','dentist') or h in ('clinic','doctor','dentist','laboratory','counselling','hospice','yes','centre'):
        return 'health', 'Clinic / health centre'
    if a == 'pharmacy' or h == 'pharmacy' or s == 'chemist':
        return 'health', 'Pharmacy / chemist'
    if a == 'community_centre' or sf or a == 'social_facility' or a == 'social_centre' or a == 'youth_centre':
        return 'community', 'Community / youth centre'
    if o == 'ngo' or o == 'association' or o == 'CSO' or a == 'ngo':
        return 'community', 'NGO / CBO'
    if a == 'place_of_worship':
        return 'worship', 'Place of worship'
    if o == 'government' or a in ('townhall','courthouse','police','post_office','public_building') or a == 'police':
        return 'admin', 'Police' if a == 'police' else 'Government / admin office'
    if a == 'bus_station' or hw == 'bus_stop' or pt in ('platform','station','stop_position') or r in ('station','halt','stop'):
        if r in ('station','halt','stop') or t.get('train') == 'yes':
            return 'transport', 'Railway station'
        return 'transport', 'Matatu / bus stage'
    if a == 'taxi' or 'boda' in (t.get('name') or '').lower():
        return 'transport', 'Boda boda stage'
    if r in ('crossing','level_crossing'):
        return 'transport', 'Railway crossing'
    if a in ('water_point','drinking_water') or m in ('water_tap','water_well','water_tower','water_works') or a == 'water_well':
        return 'water', 'Water point / kiosk'
    if a == 'toilets' or a == 'shower':
        return 'sanitation', 'Public toilet / sanitation'
    if a in ('waste_disposal','recycling','waste_basket','waste_transfer_station'):
        return 'sanitation', 'Waste collection point'
    if a == 'marketplace' or s in ('mall','supermarket','wholesale','department_store'):
        return 'commerce', 'Market / shopping centre'
    if a in ('bank','atm'):
        return 'commerce', 'Bank / ATM'
    if a == 'fuel':
        return 'commerce', 'Fuel station'
    if l in ('pitch','playground','park','sports_centre','stadium','garden','track'):
        return 'community', 'Public space / sports ground'
    if a in ('restaurant','cafe','fast_food','bar','pub','cinema'):
        return 'commerce', 'Eating / entertainment'
    if s:
        return 'commerce', 'Shop / kiosk'
    if tr in ('hotel','guest_house','hostel','motel','apartment'):
        return 'commerce', 'Hotel / guest house'
    return None, None

feat = []
for e in pois:
    t = e.get('tags', {})
    if e['type'] == 'node':
        lon, lat = e['lon'], e['lat']
    elif 'center' in e:
        lon, lat = e['center']['lon'], e['center']['lat']
    else:
        continue
    cat, sub = classify(t)
    if not cat:
        continue
    feat.append(dict(osm_id=f"{e['type']}/{e['id']}", name=t.get('name'), category=cat, subtype=sub,
                     amenity=t.get('amenity'), operator=t.get('operator'), opening_hours=t.get('opening_hours'),
                     source_tag=t.get('source'), geometry=Point(lon, lat)))
pois_gdf = gpd.GeoDataFrame(feat, crs=4326)

# Deduplicate: same (normalised name, subtype) within 40 m -> keep first
p_m = pois_gdf.to_crs(32737)
p_m['nname'] = p_m.name.fillna('').str.lower().str.strip()
keep = []
dropped = 0
grp = collections.defaultdict(list)
for idx, row in p_m.iterrows():
    key = (row.nname, row.subtype)
    dup = False
    if row.nname:
        for g in grp[key]:
            if row.geometry.distance(g) < 80:
                dup = True; break
    if dup:
        dropped += 1
    else:
        grp[key].append(row.geometry); keep.append(idx)
pois_gdf = pois_gdf.loc[keep].drop(columns=[], errors='ignore')
stats['pois_dropped_duplicates'] = dropped
pois_gdf = write(pois_gdf, 'pois')
stats['pois_by_subtype'] = pois_gdf.subtype.value_counts().to_dict()
stats['pois_named_share'] = round(float(pois_gdf.name.notna().mean()), 3)

# Inside-Kibera subset counts
inside = pois_gdf[pois_gdf.within(extent_geom.buffer(0.0005))]
stats['pois_inside_kibera_by_subtype'] = inside.subtype.value_counts().to_dict()

with open(os.path.join(OUT, 'build_stats.json'), 'w') as f:
    json.dump(stats, f, indent=1)
print(json.dumps(stats, indent=1))
