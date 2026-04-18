import os
import time # Added for the retry delay
import traceback
import earthaccess
import xarray as xr
import rioxarray
import geopandas as gpd
from shapely.geometry import mapping
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --------------------- 
# 
# -------
# 1) CONFIG
# ----------------------------
START_DATE = "2018-09-26"
END_DATE   = "2018-09-27"

POLYGON_PATH    = "data/polygons/sindh_polygon.geojson"
OUTPUT_FOLDER   = "data/imerg/clipped/imerg_2018"
TEMP_RAW_FOLDER = "data/imerg/raw/imerg_2018"
# Log file to track any issues during the 8-year run
ERROR_LOG_PATH  = os.path.join(OUTPUT_FOLDER, "failed_granules.txt")

os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(TEMP_RAW_FOLDER, exist_ok=True)

# ----------------------------
# 2) LOGIN + LOAD POLYGON
# ----------------------------
# Login with credentials from .env file if available
username = os.getenv("EARTHDATA_USERNAME")
password = os.getenv("EARTHDATA_PASSWORD")

if username and password:
    print("Logging in with credentials from .env file...")
    # Set environment variables for earthaccess
    os.environ["EARTHDATA_USERNAME"] = username
    os.environ["EARTHDATA_PASSWORD"] = password
    earthaccess.login(strategy="environment")
else:
    print("No credentials found in .env file. Using interactive login...")
    earthaccess.login()

sindh_gdf = gpd.read_file(POLYGON_PATH)

if sindh_gdf.crs is None:
    raise ValueError("Sindh polygon has no CRS. Assign EPSG:4326 or re-save with CRS.")
if sindh_gdf.crs.to_epsg() != 4326:
    sindh_gdf = sindh_gdf.to_crs("EPSG:4326")

geoms = [mapping(geom) for geom in sindh_gdf.geometry]

# ----------------------------
# 3) SEARCH
# ----------------------------
print(f"Searching IMERG: {START_DATE} to {END_DATE} ...")
results = earthaccess.search_data(
    short_name="GPM_3IMERGHH",
    version="07",
    temporal=(START_DATE, END_DATE),
    bounding_box=(66.5, 23.5, 71.5, 28.5),
)

print(f"Found {len(results)} granules. Starting download->clip->delete...")

# ----------------------------
# 4) LOOP
# ----------------------------
for i, granule in enumerate(results, start=1):
    raw_path = None
    try:
        # --- NEW RETRY LOGIC ---
        downloaded = None
        for attempt in range(1, 4): # Try up to 3 times
            try:
                downloaded = earthaccess.download(granule, local_path=TEMP_RAW_FOLDER)
                if downloaded:
                    break # Success!
            except Exception as download_err:
                if attempt < 3:
                    print(f"   [Attempt {attempt}] Download failed, retrying in 2s...")
                    time.sleep(2)
                else:
                    raise download_err # Re-raise error if all 3 attempts fail

        if not downloaded:
            raise RuntimeError("earthaccess.download returned empty list after 3 attempts")
        # --- END RETRY LOGIC ---

        raw_path = downloaded[0]

        base = os.path.basename(raw_path)
        out_name = "sindh_" + (base[:-5] + ".nc" if base.lower().endswith(".hdf5") else base + ".nc")
        out_path = os.path.join(OUTPUT_FOLDER, out_name)

        # Skip if already clipped
        if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
            try:
                os.remove(raw_path)
            except Exception:
                pass
            if i % 100 == 0:
                print(f"[{i}/{len(results)}] already exists -> skipped: {out_name}")
            continue

        with xr.open_dataset(raw_path, group="Grid", engine="h5netcdf") as ds:
            if "precipitation" not in ds:
                raise KeyError(f"'precipitation' not found. Vars: {list(ds.data_vars)[:20]}")

            da = ds["precipitation"]

            # IMPORTANT: remove problematic attrs that collide with encoding
            da = da.copy()
            da.attrs.pop("grid_mapping", None)   # <-- FIX
            da.encoding.pop("grid_mapping", None)

            # attach CRS + spatial dims for rioxarray clip
            da = da.rio.set_spatial_dims(x_dim="lon", y_dim="lat", inplace=False)
            da = da.rio.write_crs("EPSG:4326", inplace=False)

            clipped = da.rio.clip(geoms, sindh_gdf.crs, drop=True)

            # lat increasing
            if "lat" in clipped.coords and clipped["lat"][0] > clipped["lat"][-1]:
                clipped = clipped.sortby("lat")

            # Build output dataset (so we can add a CF CRS variable)
            clipped = clipped.rename("precipitation")
            out_ds = clipped.to_dataset()

            # CF-style CRS variable
            out_ds["crs"] = xr.DataArray(
                0,
                attrs={
                    "grid_mapping_name": "latitude_longitude",
                    "epsg_code": "EPSG:4326",
                    "semi_major_axis": 6378137.0,
                    "inverse_flattening": 298.257223563,
                    "longitude_of_prime_meridian": 0.0,
                    "spatial_ref": "EPSG:4326",
                },
            )

            # now safely add grid_mapping to the variable
            out_ds["precipitation"].attrs.pop("grid_mapping", None)  # ensure clean
            out_ds["precipitation"].attrs["grid_mapping"] = "crs"

            # also ensure it isn't in encoding (prevents the same error)
            out_ds["precipitation"].encoding.pop("grid_mapping", None)

            out_ds.to_netcdf(out_path)

        os.remove(raw_path)

        if i % 100 == 0 or i <= 5:
            print(f"[{i}/{len(results)}] saved: {out_name} ({os.path.getsize(out_path)/1024:.1f} KB)")

    except Exception as e:
        # LOG ERROR TO FILE
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(ERROR_LOG_PATH, "a") as log_file:
            log_file.write(f"[{timestamp}] Error on granule {i}: {str(granule)}\n")
            log_file.write(f"Error Message: {repr(e)}\n")
            log_file.write("-" * 50 + "\n")

        print(f"\nError on [{i}/{len(results)}]")
        print("Raw:", raw_path)
        print("Err:", repr(e))

        try:
            if raw_path and os.path.exists(raw_path):
                os.remove(raw_path)
        except Exception:
            pass

        continue

print("Done.")