#**Utility Vegetation Analysis**

Tools for analyzing vegetation encroachment near powerlines using LiDAR data.
This Python package processes LiDAR point clouds to generate Digital Elevation Models (DEM), Canopy Height Models (CHM), and vegetation risk outputs.

This project provides Python tools to process LiDAR data (.laz files) and analyze vegetation risk near powerlines.
It produces structured outputs that can be visualized in GIS software like QGIS.

##📂 Folder Structure
utility_veg_analysis/
├── __init__.py
├── utils.py                  # Modular processing functions
├── vegetation_analysis.py    # Main workflow
├── Input_Data/               # LiDAR .laz files
├── Input_Shapefile/          # Powerline shapefile(s)
├── Outputs/                  # Output results
├── Sample_Results/
│   ├── CHM/
│   ├── DEM/
│   ├── DSM/
│   └── veg_risk/
├── README.md
└── requirements.txt


##Installation

###Clone the repository:

```python
git clone https://github.com/yourusername/utility-veg-analysis.git
cd utility-veg-analysis


###Install required dependencies:

```python
pip install -r requirements.txt


Optional: Install as a local package (editable):

```python
pip install -e .

##Running the Analysis
1. Command line

```python
python -m utility_veg_analysis


This will:

Detect all .laz files in Input_Data/

Use the shapefile in Input_Shapefile/

Create outputs in Outputs/ and Sample_Results/

2. From Python (importable)

```python
from utility_veg_analysis.vegetation_analysis import main
main()

3. After local installation

```python
utility-veg


## Getting Started

1. Prepare your data

.laz files → Input_Data/

Powerline shapefile (.shp + .dbf, .shx) → Input_Shapefile/

2. Run the analysis

Use one of the commands above.

3. Check outputs
Folder	Example Content
Outputs/	Temporary or final raster outputs, logs
Sample_Results/DEM/	Digital Elevation Models (dem_example.tif)
Sample_Results/CHM/	Canopy Height Models
Sample_Results/DSM/	Digital Surface Models
Sample_Results/veg_risk/	Vegetation risk maps
4. Example Workflow

Place .laz and .shp in their respective folders.

## Run the analysis.

Inspect DEM in Sample_Results/DEM/.

Inspect CHM in Sample_Results/CHM/.

Inspect vegetation risk maps in Sample_Results/veg_risk/.

Repeat with additional LiDAR tiles if needed — the script will process all .laz files found.

5. Optional Visualization

```python
import rasterio
from rasterio.plot import show
import matplotlib.pyplot as plt

with rasterio.open("Sample_Results/DEM/dem_example.tif") as src:
    plt.figure(figsize=(8,6))
    show(src)
    plt.title("Example DEM")
    plt.show()

## Inputs

-LiDAR files: Place .laz files in Input_Data/.
-Powerline shapefile: Place your shapefile (.shp + associated files) in Input_Shapefile/.

## Outputs

-DEM → Sample_Results/DEM/
-DSM → Sample_Results/DSM/
-CHM → Sample_Results/CHM/
-Vegetation risk → Sample_Results/veg_risk/
-Interactive map → Outputs/vegetation_risk_map.html
-Merged rasters are saved as merged_CHM.tif and merged_risk_heatmap.tif.

## Functions

-setup_paths() – Sets up directories and input/output paths.

-generate_dem() – Interpolates DEM from ground points.

-generate_dsm() – Interpolates DSM from first returns.

-create_continuous_chm() – Creates CHM by subtracting DEM from DSM.

-create_continuous_risk() – Generates continuous vegetation risk heatmap.

-create_risk_under_powerline() – Masks CHM under powerlines and calculates risk.

-mosaic_rasters() – Merges multiple raster tiles.

-latest_raster() – Finds the most recent merged raster.

-read_raster_safe() – Reads raster at reduced resolution for display.

## Notes

Output directories are created automatically.

Make sure your shapefile’s coordinate system matches your LiDAR data.

Workflow is modular: extend vegetation_analysis.py for additional steps.

## Dependencies

Python 3.9+

whitebox

rasterio

folium

numpy

matplotlib

## License

This project is licensed under the MIT License. See LICENSE for details.