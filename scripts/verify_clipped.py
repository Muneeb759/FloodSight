# scripts/verify_clipped.py
import os, glob
import xarray as xr

CLIPPED_DIR = r"data\clipped\imerg_2010_2011"
N = 10  # how many files to check

files = sorted(glob.glob(os.path.join(CLIPPED_DIR, "*.nc")))
if not files:
    raise SystemExit(f"No .nc files found in: {CLIPPED_DIR}")

print(f"Found {len(files)} clipped files. Verifying first {min(N,len(files))}...\n")

for idx, f in enumerate(files[:N], start=1):
    try:
        ds = xr.open_dataset(f)

        if "precipitation" not in ds:
            raise KeyError(f"'precipitation' not found. Vars: {list(ds.data_vars)}")

        da = ds["precipitation"]

        shape = tuple(da.shape)
        minv = float(da.min(skipna=True)) if da.count() > 0 else float("nan")
        maxv = float(da.max(skipna=True)) if da.count() > 0 else float("nan")
        finite = int(da.count())  # non-NaN count

        # CRS check (either CF grid_mapping or rioxarray)
        gm = da.attrs.get("grid_mapping", None)
        has_crs_var = ("crs" in ds.variables)
        rio_crs = None
        try:
            import rioxarray  # optional
            rio_crs = da.rio.crs
        except Exception:
            pass

        # quick coord sanity
        lon_min = float(ds["lon"].min()) if "lon" in ds.coords else None
        lon_max = float(ds["lon"].max()) if "lon" in ds.coords else None
        lat_min = float(ds["lat"].min()) if "lat" in ds.coords else None
        lat_max = float(ds["lat"].max()) if "lat" in ds.coords else None

        # flag suspicious files (all NaNs or tiny)
        status = "✅ OK"
        if finite == 0:
            status = "⚠️ ALL NaN (likely CRS/clip mismatch or outside polygon)"
        elif os.path.getsize(f) < 5000:
            status = "⚠️ very small file"

        print(f"[{idx}] {os.path.basename(f)}")
        print(f"  size: {os.path.getsize(f)/1024:.1f} KB")
        print(f"  shape: {shape}")
        print(f"  finite cells: {finite}")
        print(f"  min/max: {minv} {maxv}")
        print(f"  lon range: {lon_min} .. {lon_max}")
        print(f"  lat range: {lat_min} .. {lat_max}")
        print(f"  grid_mapping attr: {gm}")
        print(f"  has 'crs' var: {has_crs_var}")
        print(f"  CRS (rio): {rio_crs}")
        print(f"  {status}\n")

        ds.close()

    except Exception as e:
        print(f"[{idx}] {os.path.basename(f)}")
        print(f"  ❌ BROKEN: {repr(e)}\n")

print("Done.")
