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
def tmp_raster(tmp_path):
    """Creates a small synthetic raster for testing."""
    path = tmp_path / "test.tif"
    data = np.array([[1, 2], [3, 4]], dtype=np.float32)
    transform = from_origin(0, 2, 1, 1)
    with rasterio.open(
        path, "w",
        driver="GTiff",
        height=data.shape[0],
        width=data.shape[1],
        count=1,
        dtype=data.dtype,
        crs="EPSG:32149",
        transform=transform,
        nodata=-9999
    ) as dst:
        dst.write(data, 1)
    return path

@pytest.fixture
def tmp_powerline_shp(tmp_path):
    """Creates a simple polygon shapefile for masking."""
    poly = Polygon([(0, 0), (0, 1), (1, 1), (1, 0)])
    gdf = gpd.GeoDataFrame({"geometry": [poly]}, crs="EPSG:32149")
    shp_path = tmp_path / "powerline.shp"
    gdf.to_file(shp_path)
    return shp_path

# -----------------------------
# Tests
# -----------------------------
def test_create_continuous_chm(tmp_raster, tmp_path):
    """Test CHM creation subtracting DEM from DSM."""
    chm_path = tmp_path / "chm.tif"
    # Use same raster for DSM and DEM (CHM should be zero)
    result = utils.create_continuous_chm(tmp_raster, tmp_raster, tmp_path)
    assert Path(result).exists()
    with rasterio.open(result) as src:
        data = src.read(1)
        assert np.all(data == 0)

def test_create_continuous_risk(tmp_raster, tmp_path):
    """Test continuous risk calculation."""
    risk_path = utils.create_continuous_risk(tmp_raster, tmp_path, max_height=4)
    assert Path(risk_path).exists()
    with rasterio.open(risk_path) as src:
        data = src.read(1)
        assert data.max() <= 1
        assert data.min() >= 0

def test_create_risk_under_powerline(tmp_raster, tmp_powerline_shp, tmp_path):
    """Test masking CHM under powerline polygons."""
    risk_path = utils.create_risk_under_powerline(tmp_raster, tmp_powerline_shp, tmp_path, max_height=4)
    assert Path(risk_path).exists()
    with rasterio.open(risk_path) as src:
        data = src.read(1)
        # Values should be in 0-1
        assert data.max() <= 1
        assert data.min() >= 0

def test_mosaic_rasters_no_files(tmp_path):
    """Test mosaicking with no rasters returns None."""
    result = utils.mosaic_rasters(str(tmp_path / "*.tif"), tmp_path / "output.tif")
    assert result is None