import os
import xarray as xr
import matplotlib.pyplot as plt
import geopandas as gpd

# ----------------------------
# CONFIG
# ----------------------------
CLIPPED_FOLDER = "data/clipped/imerg_2022"
POLYGON_PATH = "data/polygons/sindh_polygon.geojson"

# Get a sample file (first one in the directory)
files = sorted([f for f in os.listdir(CLIPPED_FOLDER) if f.endswith('.nc')])
if not files:
    print("No .nc files found in", CLIPPED_FOLDER)
    exit()

sample_file = os.path.join(CLIPPED_FOLDER, files[0])
print(f"Visualizing: {files[0]}")

# ----------------------------
# LOAD DATA
# ----------------------------
# Load the clipped precipitation data
ds = xr.open_dataset(sample_file)
print("\nDataset variables:", list(ds.data_vars))
print("Dataset dimensions:", dict(ds.dims))
print("Dataset coordinates:", list(ds.coords))

# Load the Sindh polygon
sindh_gdf = gpd.read_file(POLYGON_PATH)
if sindh_gdf.crs.to_epsg() != 4326:
    sindh_gdf = sindh_gdf.to_crs("EPSG:4326")

# ----------------------------
# VISUALIZE - RAINFALL WITH BOUNDARY OVERLAY
# ----------------------------
fig, ax = plt.subplots(1, 1, figsize=(12, 10))

# 1. Plot precipitation - Explicitly set x and y to lon/lat
# This ensures the grid matches the geographic degrees of Sindh
precip_plot = ds['precipitation'].plot(
    ax=ax, 
    x='lon',  # <--- CRITICAL: Use longitude for X-axis
    y='lat',  # <--- CRITICAL: Use latitude for Y-axis
    cmap='Blues', 
    add_colorbar=True,
    cbar_kwargs={'label': 'Precipitation (mm/hr)', 'shrink': 0.8}
)

# 2. Overlay Sindh boundary
# 'zorder=10' pushes the red line to the very front
sindh_gdf.boundary.plot(
    ax=ax, 
    color='red', 
    linewidth=2.5, 
    label='Sindh Province Boundary',
    zorder=10 
)

# 3. Force the view to stay within Sindh's coordinates
# This prevents the plot from "zooming out" too far
ax.set_xlim(66.5, 71.5)
ax.set_ylim(23.5, 28.5)

ax.set_title(f'Verification: Rainfall Clipped to Sindh\n{files[0]}', fontsize=14, fontweight='bold')
ax.legend(loc='upper right')
ax.grid(True, alpha=0.2)

plt.show()

# Overlay Sindh boundary in RED with thick line
sindh_gdf.boundary.plot(
    ax=ax, 
    color='red', 
    linewidth=3, 
    label='Sindh Province Boundary',
    zorder=10  # Ensure boundary is on top
)

# Add title and labels
ax.set_title(
    f'Clipped Precipitation Data with Sindh Boundary\n{files[0]}',
    fontsize=14,
    fontweight='bold',
    pad=20
)
ax.set_xlabel('Longitude (°E)', fontsize=12)
ax.set_ylabel('Latitude (°N)', fontsize=12)

# Add legend
ax.legend(loc='upper right', fontsize=11, framealpha=0.9)

# Add grid for better readability
ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)

plt.tight_layout()

# Save the figure
output_path = "data/clipped/imerg_2022/sindh_boundary_check.png"
plt.savefig(output_path, dpi=200, bbox_inches='tight')
print(f"\n✓ Visualization saved to: {output_path}")

# Show the plot
plt.show()

# ----------------------------
# PRINT STATISTICS
# ----------------------------
lon_min, lon_max = float(ds.lon.min()), float(ds.lon.max())
lat_min, lat_max = float(ds.lat.min()), float(ds.lat.max())

print("\n" + "="*70)
print("DATA SUMMARY")
print("="*70)
print(f"File: {files[0]}")
print(f"\nSpatial Coverage:")
print(f"  Longitude range: {lon_min:.4f}° to {lon_max:.4f}°")
print(f"  Latitude range:  {lat_min:.4f}° to {lat_max:.4f}°")
print(f"  Grid shape: {ds['precipitation'].shape}")

print(f"\nPrecipitation Statistics:")
print(f"  Minimum: {float(ds['precipitation'].min()):.4f} mm/hr")
print(f"  Maximum: {float(ds['precipitation'].max()):.4f} mm/hr")
print(f"  Mean:    {float(ds['precipitation'].mean()):.4f} mm/hr")

# Check if data is within polygon bounds
poly_bounds = sindh_gdf.total_bounds  # [minx, miny, maxx, maxy]
print(f"\nBoundary Verification:")
print(f"  Polygon bounds: [{poly_bounds[0]:.4f}, {poly_bounds[1]:.4f}, {poly_bounds[2]:.4f}, {poly_bounds[3]:.4f}]")
print(f"  Data bounds:    [{lon_min:.4f}, {lat_min:.4f}, {lon_max:.4f}, {lat_max:.4f}]")

if (lon_min >= poly_bounds[0] and lon_max <= poly_bounds[2] and 
    lat_min >= poly_bounds[1] and lat_max <= poly_bounds[3]):
    print("\n✓ SUCCESS: Data is properly clipped within Sindh polygon bounds!")
else:
    print("\n⚠ WARNING: Data extent may not match polygon bounds")

print("="*70)

ds.close()
