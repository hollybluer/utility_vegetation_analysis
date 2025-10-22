"""
utility_veg_analysis
--------------------
Package for LiDAR-based powerline vegetation analysis.
"""

# Expose main workflow and utility functions for easy import
from .vegetation_analysis import main as run_pipeline
from .utils import (
    setup_paths,
    generate_dem,
    generate_dsm,
    create_continuous_chm,
    create_continuous_risk,
    create_risk_under_powerline,
    mosaic_rasters,
    latest_raster,
    read_raster_safe
)

__all__ = [
    "run_pipeline",
    "setup_paths",
    "generate_dem",
    "generate_dsm",
    "create_continuous_chm",
    "create_continuous_risk",
    "create_risk_under_powerline",
    "mosaic_rasters",
    "latest_raster",
    "read_raster_safe",
]