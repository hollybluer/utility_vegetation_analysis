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
from whitebox import WhiteboxTools
import os
import folium
from folium.raster_layers import ImageOverlay
import numpy as np
import branca.colormap as bcm

def main():
    paths = setup_paths()
    wbt = WhiteboxTools()
    wbt.set_working_dir(str(paths["output_folder"]))

    # -----------------------------
    # Process each LiDAR tile
    # -----------------------------
    for laz_file in paths["input_folder"].glob("*.laz"):
        dsm = generate_dsm(laz_file, paths["dsm_folder"])
        dem = generate_dem(laz_file, paths["dem_folder"])
        chm = create_continuous_chm(dsm, dem, paths["chm_folder"])
        risk = create_continuous_risk(chm, paths["veg_risk_folder"])
        masked_risk = create_risk_under_powerline(chm, paths["powerline_shp"], paths["veg_risk_folder"])

    # -----------------------------
    # Mosaic rasters
    # -----------------------------
    mosaic_rasters(os.path.join(paths["chm_folder"], "*_CHM.tif"),
                   os.path.join(paths["chm_folder"], "merged_CHM.tif"))

    mosaic_rasters(os.path.join(paths["veg_risk_folder"], "*_risk_heatmap.tif"),
                   os.path.join(paths["veg_risk_folder"], "merged_risk_heatmap.tif"))

    # -----------------------------
    # Optional: create interactive map
    # -----------------------------
    chm_raster = latest_raster(paths["chm_folder"], "merged_CHM.tif")
    risk_raster = latest_raster(paths["veg_risk_folder"], "merged_risk_heatmap.tif")

    chm_img, chm_bounds = read_raster_safe(chm_raster, scale=0.1)
    risk_img, risk_bounds = read_raster_safe(risk_raster, scale=0.1)

    center_lat = (risk_bounds[0][0] + risk_bounds[1][0]) / 2
    center_lon = (risk_bounds[0][1] + risk_bounds[1][1]) / 2
    m = folium.Map(location=[center_lat, center_lon], zoom_start=13, tiles="OpenStreetMap")

    # You can drop your overlay creation code here (create_overlay function, legends, etc.)
    # Add overlays and save map
    html_output = os.path.join(paths["output_folder"], "vegetation_risk_map.html")
    os.makedirs(os.path.dirname(html_output), exist_ok=True)
    m.save(html_output)

if __name__ == "__main__":
    main()