import pandas as pd
from pyproj import Transformer
import simplekml
from datetime import datetime

# -------------------------------
# Step 1: Load Excel
# -------------------------------
file_path = "UTM_2DD_DMS.xlsx"   # <-- update your file name
df = pd.read_excel(file_path)

# Clean column names
df.columns = df.columns.str.strip()
print("Columns in file:", df.columns)

# -------------------------------
# Step 2: Set column names
# -------------------------------
easting_col = 'UTM_Easting'
northing_col = 'UTM_Northing'
zone_col = 'UTM_Zone'

if not all(col in df.columns for col in [easting_col, northing_col, zone_col]):
    raise Exception(f"❌ Required UTM columns not found. Available: {list(df.columns)}")

# Optional: name column
name_col = df.columns[0] if len(df.columns) > 0 else None

# -------------------------------
# Step 3: Helper function
# -------------------------------
def decimal_to_dms(deg):
    abs_deg = abs(deg)
    d = int(abs_deg)
    m_float = (abs_deg - d) * 60
    m = int(m_float)
    s = (m_float - m) * 60
    return d, m, s

# -------------------------------
# Step 4: Prepare KMZ
# -------------------------------
kml = simplekml.Kml()

lat_list = []
lon_list = []
lat_dms_list = []
lon_dms_list = []

# -------------------------------
# Step 5: Loop through UTM data
# -------------------------------
for i, row in df.iterrows():

    easting = row[easting_col]
    northing = row[northing_col]
    zone = row[zone_col]

    # Skip invalid rows
    if pd.isna(easting) or pd.isna(northing) or pd.isna(zone):
        print(f"⚠️ Skipping row {i} (missing UTM data)")
        lat_list.append(None)
        lon_list.append(None)
        lat_dms_list.append(None)
        lon_dms_list.append(None)
        continue

    zone = int(zone)

    # ---- UTM → Lat/Lon ----
    # Assuming Northern Hemisphere (India/Denmark)
    epsg_code = 32600 + zone

    transformer = Transformer.from_crs(
        f"EPSG:{epsg_code}",
        "EPSG:4326",
        always_xy=True
    )

    lon, lat = transformer.transform(easting, northing)

    lat_list.append(lat)
    lon_list.append(lon)

    # ---- DMS ----
    lat_d, lat_m, lat_s = decimal_to_dms(lat)
    lon_d, lon_m, lon_s = decimal_to_dms(lon)

    lat_dms = f"{lat_d}°{lat_m}'{lat_s:.2f}\" {'N' if lat >= 0 else 'S'}"
    lon_dms = f"{lon_d}°{lon_m}'{lon_s:.2f}\" {'E' if lon >= 0 else 'W'}"

    lat_dms_list.append(lat_dms)
    lon_dms_list.append(lon_dms)

    # ---- KMZ Point ----
    if name_col:
        point_name = str(row[name_col])
    else:
        point_name = f"Point {i+1}"

    pnt = kml.newpoint(name=point_name, coords=[(lon, lat)])
    pnt.style.iconstyle.scale = 0.8

# -------------------------------
# Step 6: Add results
# -------------------------------
df['Latitude'] = lat_list
df['Longitude'] = lon_list
df['Latitude_DMS'] = lat_dms_list
df['Longitude_DMS'] = lon_dms_list

# -------------------------------
# Step 7: Save files
# -------------------------------
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

excel_output = f"UTM_to_DD_{timestamp}.xlsx"
kmz_output = f"UTM_to_DD_{timestamp}.kmz"

df.to_excel(excel_output, index=False)
kml.savekmz(kmz_output)

print(f"\n✅ Excel saved: {excel_output}")
print(f"✅ KMZ saved: {kmz_output}")