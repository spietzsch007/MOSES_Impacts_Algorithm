# MOSES_Impacts_Algorithm
Method for Outlining and Separating Existing Surface—Impacts on Glass 

Reference implementation of the image-processing workflow described in:

- Paper 1: [S. Pietzsch, S. Wollny, P. Grimm. Separation and Analysis of Connected, Micrometer-
Sized, High-Frequency Damage on Glass Plates due to Laser-Accelerated Material Frag-
ments in Vacuum. Journal of Imaging. 2024], DOI: [https://doi.org/10.3390/jimaging10050101], (Chapter 5, Figure 7)
- Paper 2: [S. Pietzsch, S. Wollny, and P. Grimm. From High to Low: A Numerical Experiment to
Analyse Contour Detection at Resolution Loss in Images of Damaged Glass Plates. In
Proceedings of the IEEE/ACM 12th International Conference on Big Data Computing,
Applications and Technologies. 2025.], DOI: [https://doi.org/10.1145/3773276.3774286], (Chapter 4)

## Versions
| Version | Corresponds to | Zenodo DOI |
|---|---|---|
| v1.0.0 | Workflow as published in Paper 1 (Chapter 5, Figure 7) | [added after release] |
| v2.0.0 | Revised workflow as described in Paper 2 (Chapter 4)| [added after release] |

## Data
The image datasets are available on Zenodo: https://doi.org/10.5281/zenodo.25238615

## Requirements
- Python 3.9.13 (tested on Windows, 64-bit)
- Packages: see `requirements.txt`

## Usage
Before running, set the following placeholders in `src/MOSES_Impacts_Algorithm_original.py`:

- `[IMAGE_PATH]` = ''     #folder folder with the input images
- `[IMAGE_NAME]` = ''     #image name
- `[IMAGE_TYPE]` = '.jpg' #image type or .png  or .tif ....

- `[INPUT_DIR]`: folder with the input images
- `[OUTPUT_DIR]`: folder for the results


## Citation
Please cite the software release (see `CITATION.cff`, or the Zenodo record) and the corresponding paper.

## License
MIT, see `LICENSE`.
