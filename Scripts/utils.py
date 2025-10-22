from pathlib import Path
from utils import (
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
import folium
from folium.raster_layers import ImageOverlay
from matplotlib import colormaps
import numpy as np
import branca.colormap as bcm
import os

# -----------------------------
# Main workflow
# -----------------------------
def main():
    # Initialize paths and WhiteboxTools
    paths = setup_paths()
    wbt = WhiteboxTools()
    wbt.set_working_dir(str(paths["output_folder"]))
    print("Powerline Vegetation Analysis setup initialized.\n")

    print(f"Base directory: {paths['base_dir']}")
    print(f"Found {len(paths['laz_files'])} LAZ files in: {paths['input_folder']}")
    print(f"Powerline shapefile: {paths['powerline_shp']}")
    print(f"Outputs will be written to: {paths['output_folder']}\n")

    # -----------------------------
    # Parameters
    # -----------------------------
    max_height = 10

    # -----------------------------
    # Processing loop
    # -----------------------------
    if not paths["laz_files"]:
        print("No LAZ files found. Exiting.")
        return

    for laz_file in paths["laz_files"]:
        basename = laz_file.stem
        print(f"Processing {basename} ...")

        dsm_path = generate_dsm(wbt, laz_file, paths["dsm_folder"])
        dem_path = generate_dem(wbt, laz_file, paths["dem_folder"])
        chm_path = create_continuous_chm(dsm_path, dem_path, paths["chm_folder"])
        create_continuous_risk(chm_path, paths["veg_risk_folder"], max_height=max_height)
        create_risk_under_powerline(chm_path, paths["powerline_shp"], paths["veg_risk_folder"], max_height=max_height)

    # -----------------------------
    # Mosaic outputs
    # -----------------------------
    mosaic_rasters(wbt, str(paths["chm_folder"] / "*_CHM.tif"), paths["chm_folder"] / "merged_CHM.tif")
    mosaic_rasters(wbt, str(paths["veg_risk_folder"] / "*_risk_heatmap.tif"), paths["veg_risk_folder"] / "merged_risk_heatmap.tif")

    print("\nAll processing complete. Generating interactive map...")

    # -----------------------------
    # Create interactive map
    # -----------------------------
    chm_raster = latest_raster(paths["chm_folder"], "merged_CHM.tif")
    risk_raster = latest_raster(paths["veg_risk_folder"], "merged_risk_heatmap.tif")

    chm_img, chm_bounds = read_raster_safe(chm_raster, scale=0.1)
    risk_img, risk_bounds = read_raster_safe(risk_raster, scale=0.1)

    # Center map
    center_lat = (risk_bounds[0][0] + risk_bounds[1][0]) / 2
    center_lon = (risk_bounds[0][1] + risk_bounds[1][1]) / 2
    m = folium.Map(location=[center_lat, center_lon], zoom_start=13, tiles="OpenStreetMap")

    # Overlay function
    def create_overlay(img, bounds, name, cmap_name="RdYlBu"):
        cmap = colormaps[cmap_name]
        vmin, vmax = np.nanmin(img), np.nanmax(img)
        norm = lambda val: (val - vmin) / (vmax - vmin) if vmax > vmin else 0
        overlay = ImageOverlay(
            image=img,
            bounds=bounds,
            colormap=lambda x: cmap(norm(x)),
            opacity=0.7,
            name=name
        )
        return overlay, vmin, vmax, cmap

    risk_overlay, risk_vmin, risk_vmax, risk_cmap = create_overlay(risk_img, risk_bounds, "Vegetation Risk")
    risk_overlay.add_to(m)
    chm_overlay, chm_vmin, chm_vmax, chm_cmap = create_overlay(chm_img, chm_bounds, "CHM")
    chm_overlay.add_to(m)

    # Legends
    risk_legend = bcm.LinearColormap(
        colors=[risk_cmap(i) for i in np.linspace(0, 1, 256)],
        vmin=risk_vmin,
        vmax=risk_vmax,
        caption="Vegetation Height Risk (m)"
    )
    risk_legend.add_to(m)

    chm_legend = bcm.LinearColormap(
        colors=[chm_cmap(i) for i in np.linspace(0, 1, 256)],
        vmin=chm_vmin,
        vmax=chm_vmax,
        caption="Canopy Height (m)"
    )
    chm_legend.add_to(m)

    # Layer control
    folium.LayerControl().add_to(m)

    # Save interactive map
    html_output = paths["output_folder"] / "vegetation_risk_map.html"
    os.makedirs(html_output.parent, exist_ok=True)
    m.save(html_output)
    print(f"Interactive map saved to: {html_output}")
    print(f"Risk range: {risk_vmin:.1f} – {risk_vmax:.1f} m")
    print(f"CHM range: {chm_vmin:.1f} – {chm_vmax:.1f} m")


# -----------------------------
# Allow running as script
# -----------------------------
if __name__ == "__main__":
    main()