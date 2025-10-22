import pytest
import numpy as np
import rasterio
from rasterio.transform import from_origin
from pathlib import Path
from utility_veg_analysis import utils
import geopandas as gpd
from shapely.geometry import Polygon

# -----------------------------
# Fixtures
# -----------------------------
@pytest.fixture
def synthetic_tiles(tmp_path):
    """Create tiny synthetic DEM and DSM rasters for testing the full pipeline."""
    dem_files = []
    dsm_files = []

    for i in range(2):  # two tiles
        dem_data = np.zeros((5,5), dtype=np.float32) + i
        dsm_data = np.ones((5,5), dtype=np.float32) * (i+2)
        transform = from_origin(0, 5, 1, 1)

        dem_path = tmp_path / f"tile_{i}_DEM.tif"
        dsm_path = tmp_path / f"tile_{i}_DSM.tif"

        # Write DEM
        with rasterio.open(
            dem_path, "w",
            driver="GTiff",
            height=dem_data.shape[0],
            width=dem_data.shape[1],
            count=1,
            dtype=dem_data.dtype,
            crs="EPSG:32149",
            transform=transform,
            nodata=-9999
        ) as dst:
            dst.write(dem_data, 1)

        # Write DSM
        with rasterio.open(
            dsm_path, "w",
            driver="GTiff",
            height=dsm_data.shape[0],
            width=dsm_data.shape[1],
            count=1,
            dtype=dsm_data.dtype,
            crs="EPSG:32149",
            transform=transform,
            nodata=-9999
        ) as dst:
            dst.write(dsm_data, 1)

        dem_files.append(dem_path)
        dsm_files.append(dsm_path)

    return {"dem_files": dem_files, "dsm_files": dsm_files}

# -----------------------------
# Full Pipeline Test
# -----------------------------
def test_full_synthetic_pipeline(synthetic_tiles, tmp_path):
    """Run the full pipeline on synthetic DEM/DSM tiles and check outputs."""

    # Paths
    dem_folder = tmp_path / "DEM"
    dsm_folder = tmp_path / "DSM"
    chm_folder = tmp_path / "CHM"
    risk_folder = tmp_path / "RISK"
    powerline_shp = tmp_path / "powerline.shp"

    for folder in [dem_folder, dsm_folder, chm_folder, risk_folder]:
        folder.mkdir()

    # Minimal powerline shapefile (single polygon covering entire 5x5 raster)
    poly = Polygon([(0,0),(0,5),(5,5),(5,0)])
    gdf = gpd.GeoDataFrame({"geometry":[poly]}, crs="EPSG:32149")
    gdf.to_file(powerline_shp)

    # Run functions for each tile
    for dem_path, dsm_path in zip(synthetic_tiles["dem_files"], synthetic_tiles["dsm_files"]):
        chm_path = utils.create_continuous_chm(dsm_path, dem_path, chm_folder)
        risk_path = utils.create_continuous_risk(chm_path, risk_folder, max_height=5)
        masked_risk = utils.create_risk_under_powerline(chm_path, powerline_shp, risk_folder, max_height=5)

        # Assert files exist
        assert chm_path.exists()
        assert risk_path.exists()
        assert masked_risk.exists()

        # Assert raster values in expected ranges
        with rasterio.open(risk_path) as src:
            data = src.read(1)
            assert data.min() >= 0
            assert data.max() <= 1