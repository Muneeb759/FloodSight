@echo off
REM Rebuild urban mask and all dependent outputs with new 10% threshold

echo ======================================================================
echo REBUILDING URBAN MASK PIPELINE WITH 10%% THRESHOLD
echo ======================================================================

echo.
echo Step 1/7: Creating urban mask (10%% threshold)...
python scripts\make_urban_mask_imerg.py
if %errorlevel% neq 0 (
    echo ERROR in make_urban_mask_imerg.py
    pause
    exit /b 1
)

echo.
echo Step 2/7: Exporting urban mask table...
python scripts\export_urban_mask_table.py
if %errorlevel% neq 0 (
    echo ERROR in export_urban_mask_table.py
    pause
    exit /b 1
)

echo.
echo Step 3/7: Filtering to Sindh boundary only...
python scripts\recreate_urban_mask_sindh_only.py
if %errorlevel% neq 0 (
    echo ERROR in recreate_urban_mask_sindh_only.py
    pause
    exit /b 1
)

echo.
echo Step 4/7: Building training table...
python scripts\build_final_training_table.py
if %errorlevel% neq 0 (
    echo ERROR in build_final_training_table.py
    pause
    exit /b 1
)

echo.
echo Step 5/7: Adding susceptibility labels...
python scripts\add_dem_susceptibility_labels.py
if %errorlevel% neq 0 (
    echo ERROR in add_dem_susceptibility_labels.py
    pause
    exit /b 1
)

echo.
echo Step 6/7: Exporting susceptibility cells...
python scripts\export_susceptibility_map_cells.py
if %errorlevel% neq 0 (
    echo ERROR in export_susceptibility_map_cells.py
    pause
    exit /b 1
)

echo.
echo Step 7/7: Generating stress layers...
python scripts\make_rainfall_stress_layers.py
if %errorlevel% neq 0 (
    echo ERROR in make_rainfall_stress_layers.py
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo ✅ PIPELINE COMPLETE!
echo ======================================================================
echo.
echo Check outputs in data/outputs/
echo.
pause
