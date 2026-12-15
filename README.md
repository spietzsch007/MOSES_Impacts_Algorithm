# MOSES-Impacts Algorithm 
Method for Outlining and Separating Existing Surface—Impacts on Glass 

Reference implementation of the image-processing workflow described in:

- Paper 1: [S. Pietzsch, S. Wollny, P. Grimm. Separation and Analysis of Connected, Micrometer-
Sized, High-Frequency Damage on Glass Plates due to Laser-Accelerated Material Fragments in Vacuum. Journal of Imaging. 2024], DOI: [https://doi.org/10.3390/jimaging10050101], (Chapter 5, Figure 7)
- Paper 2: [S. Pietzsch, S. Wollny, and P. Grimm. From High to Low: A Numerical Experiment to
Analyse Contour Detection at Resolution Loss in Images of Damaged Glass Plates. In Proceedings of the IEEE/ACM 12th International Conference on Big Data Computing,
Applications and Technologies. 2025.], DOI: [https://doi.org/10.1145/3773276.3774286], (Chapter 4)



## Versions
| Version | File | Description | DOI |
|---|---|---|---|
| v1.0.0 | `src/MOSES_Impacts_Algorithm_original.py` | Workflow of Paper 1 | 10.5281/zenodo.25241992  [Titel anhand dieser DOI in Citavi-Projekt übernehmen]  |
| v2.0.0 | `src/MOSES_Impacts_Algorithm_adapted.py` | Adapted workflow of Paper 2 | see Zenodo record |

All versions: https://doi.org/10.5281/zenodo.25241991 


## Data
The image datasets are available on Zenodo: https://doi.org/10.5281/zenodo.25238615

## Requirements
- Python 3.9.13 (tested on Windows, 64-bit)
- Packages: see `requirements.txt`

## Usage
Before running, set the following placeholders in `src/MOSES_Impacts_Algorithm_original.py`:
- `[IMAGE_PATH]` = ''     #folder with the input images
- `[IMAGE_NAME]` = ''     #image name
- `[IMAGE_TYPE]` = '.jpg' #image type or .png  or .tif ....
- `[SAVE_PATH]` = ''     #folder for the result images
- `[PIXEL_SIZE]` = ''   Image scale in meters per pixel

Before running, set the following placeholders in `src/MOSES_Impacts_Algorithm_adapted.py`:
 Parameter | Description |
|---|---|
| `IMAGE_PATH`, `IMAGE_NAME`, `IMAGE_TYPE` | Folder, name and file type of the input image (default `.jpg`) |
| `PIXEL_SIZE` | Image scale in meters per pixel |
| `SAVE_PATH` | Output folder |
| `OBJECT_BRIGHTNESS` | `'bright'` (object brighter than background) or `'dark'` (object darker, gray image is inverted) |
| `RUN_MODE` | `'full'` = Sequence A + Sequence B + combination; `'b_only'` = only Sequence B, output = contours from `process_Sequence_b` |
| `ONLY_LARGEST_OBJECT` | In `'b_only'` mode, show only the largest contour (`True`/`False`) |  

## Citation
Please cite the software release (see `CITATION.cff`, or the Zenodo record) and the corresponding paper.

## License
MIT, see `LICENSE`.
