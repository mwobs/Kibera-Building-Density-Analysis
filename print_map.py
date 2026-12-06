"""Render the print edition of the Kibera community map (A2 landscape, 300 DPI, PNG + PDF)."""
import os, json, math, datetime
import geopandas as gpd, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon as MplPolygon, FancyBboxPatch
from matplotlib.lines import Line2D
from matplotlib import font_manager
from shapely.geometry import box, Point
from shapely.ops import unary_union

D = os.path.join(os.path.dirname(__file__), '..', 'data')
O = os.path.join(os.path.dirname(__file__), '..', 'out')
CRS = 32737  # WGS 84 / UTM zone 37S (metres)

# ------------------------------------------------------------------ fonts
import glob
for fp in glob.glob(os.path.join(os.path.dirname(__file__), '..', 'fonts', '*.ttf')):
    font_manager.fontManager.addfont(fp)
FONT = 'Source Sans 3' if any('Source Sans' in f.name for f in font_manager.fontManager.ttflist) else 'DejaVu Sans'
SERIF = 'Source Serif 4' if any('Source Serif 4' in f.name for f in font_manager.fontManager.ttflist) else 'DejaVu Serif'
plt.rcParams['font.family'] = FONT
plt.rcParams['pdf.fonttype'] = 42

# ------------------------------------------------------------------ palette
C = dict(bg='#f6f4ee', green='#d3e3c4', pitch='#c4d9ab', water_a='#bcd7ea', res='#ece9e1', com='#eee3d6', inst='#e5e1ea',
         bld='#d9d4c8', bld_e='#c8c2b4', major='#4a4a4a', major_case='#ffffff', minor='#8a8a8a', path='#a8a49c', rail='#6a4c93',
         water='#5f9ed1', extent='#f2c14e', extent_line='#a56e12', village='#7a5f1a', fg='#1e2229', muted='#5d6570', grid='#9aa3ad',
         edu='#e07b00', health='#c8102e', comm='#6a4c93', worship='#9c6b98', admin='#2f4858', transport='#0b7a75',
         water_pt='#1f77b4', san='#7b5e3b', waste='#a0522d', commerce='#4c8c2b')

# ------------------------------------------------------------------ data
def rd(n): return gpd.read_file(os.path.join(D, n + '.geojson')).to_crs(CRS)
roads, rail, water, villages, extent, landuse, pois, places, bld = (rd(n) for n in
    ['roads','railway','waterways','villages','kibera_extent','landuse','pois','places','buildings'])
nai_roads, nai_places, nai_county = rd('nairobi_major_roads'), rd('nairobi_places'), rd('nairobi_county')

# Map frame (metres, UTM 37S) chosen to show Kibera with Ngong Rd / Langata Rd / Mbagathi Way context
ext_b = extent.total_bounds
cx, cy = (ext_b[0]+ext_b[2])/2, (ext_b[1]+ext_b[3])/2
W_M, H_M = 5200, 3400     # metres covered by the main frame
x0, x1, y0, y1 = cx-W_M/2, cx+W_M/2, cy-H_M/2+120, cy+H_M/2+120
frame = box(x0, y0, x1, y1)

# ------------------------------------------------------------------ page
PAGE_W, PAGE_H = 594/25.4, 420/25.4   # A2 landscape in inches
DPI = 300
fig = plt.figure(figsize=(PAGE_W, PAGE_H), dpi=DPI)
fig.patch.set_facecolor('white')
# main map axes: left margin 12mm, bottom 12mm, width 420mm, height 396mm
mm = lambda v: v/25.4
MAP_L, MAP_B, MAP_W = mm(12)/PAGE_W, mm(12)/PAGE_H, mm(420)/PAGE_W
MAP_H = MAP_W*PAGE_W/PAGE_H * (H_M/W_M)
# fit H_M so the frame fills 396mm height
MAP_H = mm(396)/PAGE_H
H_M = W_M * (MAP_H*PAGE_H)/(MAP_W*PAGE_W)
y0, y1 = cy-H_M/2+120, cy+H_M/2+120
frame = box(x0, y0, x1, y1)
ax = fig.add_axes([MAP_L, MAP_B, MAP_W, MAP_H])
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal'); ax.set_facecolor(C['bg'])
ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(''); ax.set_ylabel('')
for s in ax.spines.values(): s.set_edgecolor(C['fg']); s.set_linewidth(1.2)

scale_denom = W_M / (MAP_W*PAGE_W*0.0254)   # map scale 1:N
print('scale 1:%d' % round(scale_denom, -2))

clip = lambda g: g[g.intersects(frame)]

# land use
lu_col = {'green':C['green'],'pitch':C['pitch'],'water':C['water_a'],'residential':C['res'],'commercial':C['com'],'institutional':C['inst'],'other':C['res']}
lu = clip(landuse)
for cls, col in lu_col.items():
    sub = lu[lu.lu_class==cls]
    if len(sub): sub.plot(ax=ax, color=col, edgecolor='none', zorder=1)
# Kibera extent highlight
extent.plot(ax=ax, color=C['extent'], alpha=0.16, edgecolor='none', zorder=2)
extent.boundary.plot(ax=ax, color=C['extent_line'], linewidth=1.6, zorder=8)
# buildings
clip(bld).plot(ax=ax, color=C['bld'], edgecolor=C['bld_e'], linewidth=0.15, zorder=3)
# water
w = clip(water)
for kind, lw, col, ls in [('river',1.6,C['water'],'-'),('stream',1.0,C['water'],'-'),('drain',0.5,C['water'],(0,(2,1.5))),('ditch',0.4,C['water'],(0,(2,1.5)))]:
    sub = w[w.waterway==kind]
    if len(sub): sub.plot(ax=ax, color=col, linewidth=lw, linestyle=ls, zorder=4, alpha=0.9)
# roads
r = clip(roads)
r[r.road_class=='path'].plot(ax=ax, color=C['path'], linewidth=0.45, linestyle=(0,(3,1.5)), zorder=5)
r[(r.road_class=='minor') & (r.highway=='service')].plot(ax=ax, color=C['minor'], linewidth=0.45, zorder=5)
r[(r.road_class=='minor') & (r.highway!='service')].plot(ax=ax, color=C['minor'], linewidth=0.9, zorder=5)
maj = r[r.road_class=='major']
maj.plot(ax=ax, color=C['major_case'], linewidth=3.2, zorder=6, capstyle='round')
maj.plot(ax=ax, color=C['major'], linewidth=2.0, zorder=7, capstyle='round')
r[r.highway.isin(['trunk','trunk_link'])].plot(ax=ax, color=C['major'], linewidth=2.6, zorder=7)
# railway
rl = clip(rail)
rl.plot(ax=ax, color='white', linewidth=2.2, zorder=7.5)
rl.plot(ax=ax, color=C['rail'], linewidth=1.4, linestyle=(0,(5,3)), zorder=7.6)
# village boundaries
isadm = villages.source.str.contains('admin_level')
villages[isadm].boundary.plot(ax=ax, color=C['village'], linewidth=0.9, linestyle=(0,(4,2)), zorder=9)
villages[~isadm].boundary.plot(ax=ax, color=C['village'], linewidth=0.5, linestyle=(0,(1.5,1.5)), zorder=9, alpha=0.8)

# ------------------------------------------------------------------ POIs
inside = pois[pois.within(extent.geometry.iloc[0].buffer(60))]
P = clip(pois)
SYM = [  # (subtypes, color, marker, size, label?, legend text)
    (['Public toilet / sanitation'], C['san'], '.', 7, False, 'Public toilet / sanitation block'),
    (['Waste collection point'], C['waste'], '.', 7, False, 'Waste collection point'),
    (['Water point / kiosk'], C['water_pt'], '.', 7, False, 'Water point / kiosk / tank'),
    (['Place of worship'], C['worship'], 'd', 16, False, 'Place of worship'),
    (['School','ECD / nursery'], C['edu'], 's', 16, False, 'School / ECD centre'),
    (['College / vocational','Library'], C['edu'], 'D', 20, True, 'College / vocational / library'),
    (['Pharmacy / chemist'], C['health'], '.', 10, False, 'Pharmacy / chemist'),
    (['Clinic / health centre'], C['health'], 'o', 18, False, 'Clinic / health centre'),
    (['Hospital'], C['health'], 'P', 34, True, 'Hospital (as tagged in OSM)'),
    (['Community / youth centre','NGO / CBO'], C['comm'], 'o', 22, True, 'Community centre / NGO / CBO'),
    (['Public space / sports ground'], C['pitch'], 'o', 0, False, None),
    (['Government / admin office','Police'], C['admin'], 'h', 26, True, 'Government office / police'),
    (['Matatu / bus stage','Boda boda stage'], C['transport'], '^', 28, True, 'Matatu / boda boda stage'),
    (['Railway station'], C['rail'], 's', 30, True, 'Railway station'),
    (['Railway crossing'], C['rail'], 'x', 14, False, 'Railway crossing'),
    (['Market / shopping centre'], C['commerce'], 'p', 30, True, 'Market / shopping centre'),
    (['Bank / ATM','Fuel station'], C['commerce'], 'v', 16, False, 'Bank / fuel station'),
]
label_candidates = []
for subs, col, mk, sz, lab, _ in SYM:
    sub = P[P.subtype.isin(subs)]
    if sz == 0 or not len(sub): continue
    ax.scatter(sub.geometry.x, sub.geometry.y, s=sz, c=col, marker=mk, linewidths=0.35 if mk!='.' else 0,
               edgecolors='white' if mk not in ('.','x') else col, zorder=12 if mk!='.' else 10)
    if lab:
        for _, row in sub[sub.name.notna()].iterrows():
            label_candidates.append((row.geometry.x, row.geometry.y, row['name'], 5.2 if sub.subtype.iloc[0]!='Hospital' else 5.6, col))

# ------------------------------------------------------------------ labels with collision avoidance
fig.canvas.draw()
renderer = fig.canvas.get_renderer()
placed = []   # display-space bboxes
def overlaps(bb):
    return any(bb.overlaps(o) for o in placed)
def try_label(x, y, text, size, color, offsets, **kw):
    for dx, dy, ha, va in offsets:
        t = ax.text(x+dx, y+dy, text, fontsize=size, color=color, ha=ha, va=va, zorder=20,
                    path_effects=[matplotlib.patheffects.withStroke(linewidth=1.6, foreground='white')], **kw)
        bb = t.get_window_extent(renderer).expanded(1.08, 1.25)
        axbb = ax.get_window_extent(renderer)
        if overlaps(bb) or not (axbb.x0 <= bb.x0 and bb.x1 <= axbb.x1 and axbb.y0 <= bb.y0 and bb.y1 <= axbb.y1):
            t.remove(); continue
        placed.append(bb); return True
    return False
import matplotlib.patheffects

# village names first (highest priority)
for _, row in villages[isadm].iterrows():
    if not row['name']: continue
    p = row.geometry.representative_point()
    try_label(p.x, p.y, row['name'].upper(), 9.5, C['fg'], [(0,0,'center','center'),(0,60,'center','center'),(0,-60,'center','center')], fontweight='bold')
for _, row in villages[~isadm].iterrows():
    if not row['name']: continue
    p = row.geometry.representative_point()
    try_label(p.x, p.y, row['name'], 6.2, C['village'], [(0,0,'center','center'),(0,40,'center','center'),(0,-40,'center','center')], fontstyle='italic')
# context place names (suburbs/quarters outside Kibera)
vnames = set(villages.name.dropna().str.lower())
for _, row in clip(places[places.place.isin(['suburb','quarter','neighbourhood'])]).iterrows():
    if not row['name'] or row['name'].lower() in vnames or row['name'].lower()=='kibera': continue
    if row.geometry.within(extent.geometry.iloc[0]): continue
    try_label(row.geometry.x, row.geometry.y, row['name'].upper(), 7.5, C['muted'], [(0,0,'center','center')], fontweight='semibold')
# road names: one label per major/tertiary named road at the centre of its longest segment in frame
rn = r[r.name.notna() & r.highway.isin(['trunk','primary','secondary','tertiary','residential','unclassified'])].copy()
rn['len'] = rn.geometry.length
for name, grp in rn.sort_values('len', ascending=False).groupby('name', sort=False):
    seg = grp.iloc[0].geometry
    if seg.length < 250: continue
    pt = seg.interpolate(0.5, normalized=True); pt2 = seg.interpolate(0.52, normalized=True)
    ang = math.degrees(math.atan2(pt2.y-pt.y, pt2.x-pt.x))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    big = grp.iloc[0].highway in ('trunk','primary','secondary')
    try_label(pt.x, pt.y, name, 6.5 if big else 5.2, C['fg'] if big else C['muted'], [(0,0,'center','center')], rotation=ang, rotation_mode='anchor', fontweight='semibold' if big else 'normal')
# facility labels (inside Kibera first, then outside), greedy
label_candidates.sort(key=lambda c: (0 if Point(c[0], c[1]).within(extent.geometry.iloc[0]) else 1, -c[3]))
n_lab = 0
for x, y, text, size, col in label_candidates:
    if len(text) > 38: text = text[:36] + '…'
    if try_label(x, y, text, size, C['fg'], [(22,14,'left','bottom'),(22,-14,'left','top'),(-22,14,'right','bottom'),(-22,-14,'right','top')]):
        n_lab += 1
print('facility labels placed', n_lab, 'of', len(label_candidates))

# ------------------------------------------------------------------ graticule (WGS 84, every 0.01°)
import pyproj
to_ll = pyproj.Transformer.from_crs(CRS, 4326, always_xy=True); to_m = pyproj.Transformer.from_crs(4326, CRS, always_xy=True)
lon0, lat0 = to_ll.transform(x0, y0); lon1, lat1 = to_ll.transform(x1, y1)
step = 0.01
for lon in [round(v, 2) for v in __import__('numpy').arange(math.ceil(lon0/step)*step, lon1, step)]:
    xs, ys = to_m.transform([lon]*50, list(__import__('numpy').linspace(lat0, lat1, 50)))
    ax.plot(xs, ys, color=C['grid'], linewidth=0.35, alpha=0.6, zorder=15)
    ax.text(xs[0], y0+25, f'{lon:.2f}°E', fontsize=5.5, color=C['muted'], ha='center', va='bottom', zorder=21, path_effects=[matplotlib.patheffects.withStroke(linewidth=1.5, foreground='white')])
for lat in [round(v, 2) for v in __import__('numpy').arange(math.ceil(lat0/step)*step, lat1, step)]:
    xs, ys = to_m.transform(list(__import__('numpy').linspace(lon0, lon1, 50)), [lat]*50)
    ax.plot(xs, ys, color=C['grid'], linewidth=0.35, alpha=0.6, zorder=15)
    ax.text(x0+25, ys[0], f'{abs(lat):.2f}°S', fontsize=5.5, color=C['muted'], ha='left', va='bottom', rotation=90, zorder=21, path_effects=[matplotlib.patheffects.withStroke(linewidth=1.5, foreground='white')])

# ------------------------------------------------------------------ scale bar (true to projection) + north arrow
sb_x, sb_y = x0 + 150, y0 + 120
for i, (a, b, col) in enumerate([(0,250,C['fg']),(250,500,'white'),(500,750,C['fg']),(750,1000,'white')]):
    ax.add_patch(Rectangle((sb_x+a, sb_y), b-a, 28, facecolor=col, edgecolor=C['fg'], linewidth=0.6, zorder=30))
for v in [0, 250, 500, 1000]:
    ax.text(sb_x+v, sb_y+40, f'{v} m' if v in (0,1000) else str(v), fontsize=6, ha='center', va='bottom', zorder=31, color=C['fg'])
ax.text(sb_x, sb_y-18, f'Scale 1:{int(round(scale_denom,-2)):,} at A2 · UTM zone 37S (EPSG:32737)', fontsize=5.5, ha='left', va='top', color=C['muted'], zorder=31)
ax.add_patch(Rectangle((sb_x-40, sb_y-70), 1120, 150, facecolor='white', alpha=0.75, edgecolor='none', zorder=29))
# north arrow (top-left)
nx, ny = x0+140, y1-120
ax.add_patch(MplPolygon([[nx, ny], [nx+28, ny-110], [nx, ny-85], [nx-28, ny-110]], closed=True, facecolor=C['fg'], edgecolor='white', linewidth=0.5, zorder=31))
ax.text(nx, ny-160, 'N', fontsize=9, fontweight='bold', ha='center', va='top', zorder=31, color=C['fg'])
ax.add_patch(Rectangle((nx-60, ny-290), 120, 320, facecolor='white', alpha=0.75, edgecolor='none', zorder=30))

# ------------------------------------------------------------------ right column: title, legend, inset, notes
RX = MAP_L + MAP_W + mm(10)/PAGE_W
RW = 1 - RX - mm(12)/PAGE_W
def fx(y_mm): return 1 - mm(y_mm)/PAGE_H
fig.text(RX, fx(16), 'KIBERA, NAIROBI', fontsize=34, fontweight='bold', family=SERIF, color=C['fg'], va='top')
fig.text(RX, fx(32), 'Detailed Community and Public Services Map', fontsize=14, color=C['fg'], va='top')
fig.text(RX, fx(39), 'Nairobi County, Kenya', fontsize=11, color=C['muted'], va='top')
fig.add_artist(Line2D([RX, RX+RW], [fx(44), fx(44)], color=C['extent_line'], linewidth=1.5))

# Inset: Kibera within Nairobi
iax = fig.add_axes([RX, fx(44+78), RW, mm(74)/PAGE_H])
nb = nai_county.total_bounds
iax.set_xlim(nb[0]-500, nb[2]+500); iax.set_ylim(nb[1]-500, nb[3]+500); iax.set_aspect('equal')
iax.set_xticks([]); iax.set_yticks([]); iax.set_facecolor('#eef0ea')
for s in iax.spines.values(): s.set_edgecolor(C['muted']); s.set_linewidth(0.6)
nai_county.plot(ax=iax, color='white', edgecolor=C['fg'], linewidth=0.7)
nr = nai_roads[nai_roads.intersects(box(*nb))]
nr[nr.highway.isin(['motorway','trunk'])].plot(ax=iax, color=C['major'], linewidth=1.1)
nr[nr.highway=='primary'].plot(ax=iax, color=C['minor'], linewidth=0.7)
iax.set_xlabel(''); iax.set_ylabel('')
extent.plot(ax=iax, color=C['extent'], edgecolor=C['extent_line'], linewidth=0.8)
iax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fill=False, edgecolor=C['health'], linewidth=0.9))
for _, row in nai_places[nai_places.place=='city'].iterrows():
    iax.scatter(row.geometry.x, row.geometry.y, s=14, c=C['fg'], zorder=5)
    iax.text(row.geometry.x+700, row.geometry.y, row['name'] + ' CBD', fontsize=6.5, va='center', fontweight='bold', color=C['fg'])
for nm in ['Karen','Westlands','Embakasi','Kasarani','Ruaraka','Dagoretti']:
    s = nai_places[nai_places.name==nm]
    if len(s): iax.text(s.geometry.x.iloc[0], s.geometry.y.iloc[0], nm, fontsize=5.5, ha='center', color=C['muted'])
ex = extent.geometry.iloc[0].centroid
iax.annotate('KIBERA', (ex.x, ex.y), xytext=(ex.x-9000, ex.y-9000), fontsize=7, fontweight='bold', color=C['extent_line'], arrowprops=dict(arrowstyle='-', color=C['extent_line'], lw=0.6))
iax.text(0.02, 0.03, 'Nairobi County · red box = main map frame', transform=iax.transAxes, fontsize=5.5, color=C['muted'])
fig.text(RX, fx(44+78+3), 'Location within Nairobi', fontsize=8, fontweight='bold', color=C['fg'], va='top')

# Legend
LY = 44+78+12
fig.text(RX, fx(LY), 'LEGEND', fontsize=10, fontweight='bold', color=C['fg'], va='top')
items = []
items.append(('hdr', 'Boundaries and base'))
items.append(('patch', C['extent'], 'Kibera mapped extent (union of Map Kibera village boundaries; approximate)', dict(alpha=0.5, edgecolor=C['extent_line'])))
items.append(('line', C['village'], 'Village boundary (OSM admin_level 10, approximate)', dict(linestyle=(0,(4,2)), lw=1.2)))
items.append(('line', C['village'], 'Sub-neighbourhood / zone (OSM place area)', dict(linestyle=(0,(1.5,1.5)), lw=0.8)))
items.append(('patch', C['bld'], 'Building footprint', dict(edgecolor=C['bld_e'])))
items.append(('patch', C['green'], 'Park, wood, grass, cemetery', {}))
items.append(('patch', C['pitch'], 'Sports pitch / playground', {}))
items.append(('patch', C['water_a'], 'Dam / open water', {}))
items.append(('hdr', 'Transport and water'))
items.append(('line', C['major'], 'Major road (trunk, primary, secondary)', dict(lw=2.4)))
items.append(('line', C['minor'], 'Minor road / street', dict(lw=1.2)))
items.append(('line', C['minor'], 'Service road / lane', dict(lw=0.6)))
items.append(('line', C['path'], 'Footpath / alley / steps', dict(lw=0.8, linestyle=(0,(3,1.5)))))
items.append(('line', C['rail'], 'Railway (Nairobi–Kisumu line)', dict(lw=1.6, linestyle=(0,(5,3)))))
items.append(('line', C['water'], 'River / stream', dict(lw=1.3)))
items.append(('line', C['water'], 'Drainage channel / ditch', dict(lw=0.7, linestyle=(0,(2,1.5)))))
items.append(('hdr', 'Facilities and services'))
for subs, col, mk, sz, lab, txt in SYM:
    if txt: items.append(('pt', col, txt, dict(marker=mk, s=max(sz,12))))
yy = LY + 7
for it in items:
    kind = it[0]
    if kind == 'hdr':
        yy += 1.5
        fig.text(RX, fx(yy), it[1], fontsize=7.5, fontweight='bold', color=C['muted'], va='top'); yy += 5
        continue
    _, col, txt, kw = it
    ly = fx(yy+1.6)
    if kind == 'patch':
        fig.add_artist(Rectangle((RX, fx(yy+3.3)), mm(7)/PAGE_W, mm(3.4)/PAGE_H, transform=fig.transFigure, facecolor=col, linewidth=0.5, **{k:v for k,v in kw.items() if k!='alpha'}, alpha=kw.get('alpha',1)))
    elif kind == 'line':
        fig.add_artist(Line2D([RX, RX+mm(7)/PAGE_W], [ly, ly], transform=fig.transFigure, color=col, **kw))
    elif kind == 'pt':
        mk = kw['marker']
        fig.add_artist(Line2D([RX+mm(3.5)/PAGE_W], [ly], transform=fig.transFigure, marker=mk, markersize=math.sqrt(kw['s'])*1.1 if mk!='.' else 5, markerfacecolor=col, markeredgecolor='white' if mk not in ('.','x') else col, markeredgewidth=0.5, linestyle='none'))
    fig.text(RX+mm(9.5)/PAGE_W, fx(yy), txt, fontsize=7, color=C['fg'], va='top')
    yy += 4.6

# Notes block
NY = yy + 4
notes = [
 ('About this map', 'bold'),
 ('Every feature shown comes from OpenStreetMap, including the village boundaries and the toilets, water points, schools, clinics and '
  'organisations surveyed on the ground by Map Kibera. Nothing on this map was drawn by hand or estimated.', 'n'),
 ('Coverage and accuracy depend on the available datasets. Village boundaries are not universally agreed and are shown as approximate. '
  'Facilities may have closed, moved or been renamed since they were surveyed; about 38% of mapped points carry no name. Many small '
  'clinics are tagged "hospital" in the source data and are shown as tagged. Shops, eating places and hotels are in the data package and '
  'the interactive map but are omitted here to keep the print legible.', 'n'),
 ('Facility labels are shown where space allows (hospitals, community centres, NGOs, offices, stages, markets, colleges); all other points '
  'are symbolised without a name. Use the interactive edition to search every mapped feature by name.', 'n'),
 ('Data and attribution', 'bold'),
 ('Map data © OpenStreetMap contributors, Open Database Licence (ODbL) — openstreetmap.org/copyright. Field mapping by Map Kibera '
  '(mapkibera.org). Extract: Overpass API, OSM data as of 31 May 2026. Projection: WGS 84 / UTM zone 37S (EPSG:32737); graticule in WGS 84. '
  f'Compiled {datetime.date.today():%d %B %Y}. Private household information is not shown.', 'n'),
]
import textwrap
for txt, st in notes:
    if st == 'bold':
        NY += 1.5; fig.text(RX, fx(NY), txt, fontsize=8, fontweight='bold', color=C['fg'], va='top'); NY += 4.4
    else:
        lines = textwrap.wrap(txt, 112)
        tx = fig.text(RX, fx(NY), '\n'.join(lines), fontsize=6.3, color=C['fg'], va='top', linespacing=1.35)
        hpx = tx.get_window_extent(renderer).height
        NY += hpx / DPI * 25.4 + 2.5
print('notes end at mm', NY)

# Counts strip at top of map frame? -> small stats line under legend header instead
stats = json.load(open(os.path.join(D, 'build_stats.json')))
ins = stats['pois_inside_kibera_by_subtype']
summary = (f"Inside the mapped extent: {ins.get('School',0)+ins.get('ECD / nursery',0)} schools & ECD centres · "
           f"{ins.get('Hospital',0)+ins.get('Clinic / health centre',0)} hospitals & clinics · {ins.get('Pharmacy / chemist',0)} pharmacies · "
           f"{ins.get('Water point / kiosk',0):,} water points · {ins.get('Public toilet / sanitation',0):,} toilet blocks · "
           f"{ins.get('Place of worship',0)} places of worship · {ins.get('Community / youth centre',0)+ins.get('NGO / CBO',0)} community centres & NGOs")
fig.text(MAP_L, MAP_B - mm(4)/PAGE_H, summary, fontsize=6.5, color=C['muted'], va='top')

ax.set_xlabel(''); ax.set_ylabel(''); iax.set_xlabel(''); iax.set_ylabel('')
fig.savefig(os.path.join(O, 'Kibera_Community_Map_A2.png'), dpi=DPI, facecolor='white')
fig.savefig(os.path.join(O, 'Kibera_Community_Map_A2.pdf'), dpi=DPI, facecolor='white')
print('done')
