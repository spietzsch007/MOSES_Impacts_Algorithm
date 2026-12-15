'''
Method for Outlining and Separating Existing Surface—Impacts'

version 2.0.0 (adapted workflow)

Adapted Implements the processing workflow of Paper 1, as described in:
    "From High to Low: A Numerical Experiment to 
    Analyse Contour Detection at Resolution Loss in Images of Damaged Glass Plates"
    https://doi.org/10.1145/3773276.3774286 

Note: The paper presents this workflow as a flowchart only. This file is
the reference implementation of that flowchart.

Author:  Sabrina Pietzsch (ORCID: 0009-0006-6219-5642)
License: MIT (see LICENSE)
Repository: https://github.com/spietzsch007/MOSES_Impacts_Algorithm
"""

'''


#%%

import os
import cv2
import numpy as np
import pandas as pd
import imutils

from scipy import ndimage
from skimage.measure import label
from skimage.feature import peak_local_max
from skimage.segmentation import watershed
from skimage.segmentation import felzenszwalb
from skimage.segmentation import mark_boundaries




# Configuration
# =============================================================================
IMAGE_PATH = ''
IMAGE_NAME = ''
IMAGE_TYPE = '.bmp' #.jpg or .png or .tif ....
INPUT_PATH = f'{IMAGE_PATH}{IMAGE_NAME}{IMAGE_TYPE}'

PIXEL_SIZE = None   # meters per pixel, must be set!
SAVE_PATH = ''
OUTPUT_DIR = f'{SAVE_PATH}outputs/'

KERNEL_A = (5, 5)
KERNEL_B = (5, 5)               
MIN_DISTANCE = 30               

# Object brightness: 'bright' (object brighter than background), 
#                    'dark' (object darker than background -> gray image is inverted):
OBJECT_BRIGHTNESS = 'dark'

# Run mode: 'full'   = Sequence  A + Sequence  B + combination
#           'b_only' = only Sequence  B, output = contours from process_Sequence_b
RUN_MODE = 'b_only'
# Show only the largest object (contour) in 'b_only' mode
ONLY_LARGEST_OBJECT = True

# =============================================================================
# Functions:

#Sequenz A:
def process_path_a(binary_mask):
    """Path A: strong morphology for separation."""
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, KERNEL_A)

    dil_1 = cv2.dilate(binary_mask.copy(), kernel, iterations=10)
    ero_1 = cv2.erode(dil_1, kernel, iterations=10)
    ero_1[0, :] = 0
    filled_2 = fillhole(ero_1)

    dil_2 = cv2.dilate(filled_2.copy(), kernel, iterations=4)
    ero_2 = cv2.erode(dil_2, kernel, iterations=1)
    ero_2[0, :] = 0
    filled_3 = fillhole(ero_2)
    return fillhole(filled_3)

#Sequenz B:
def process_path_b(binary_mask):
    """Path B: gentle morphology for tight contours."""
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, KERNEL_B)

    dil_2 = cv2.dilate(binary_mask.copy(), kernel, iterations=3)
    ero_2 = cv2.erode(dil_2, kernel, iterations=3)
    ero_2[0, :] = 0
    filled_3 = fillhole(ero_2)
    return fillhole(filled_3)

def read_color_image(path):
    """Read an image as BGR color image; raise a clear error if it fails."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Image not found: {path}")
    image = cv2.imread(path, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Image could not be read: {path}")
    return image

def findAllContours(imgbinary):

    contoursAll, hierachy = cv2.findContours(imgbinary,cv2.RETR_TREE,cv2.CHAIN_APPROX_NONE)
    #print("Number of contours found={}".format(len(contoursALL)))
    #print("\nHierarchy : \n{}".format(hierarchy))
    return contoursAll, hierachy

def fillhole(imgbinary):

    '''input gray binary image  get the filled image by floodfill method
    Note: only holes surrounded in the connected regions will be filled. '''

    im_flood_fill = imgbinary.copy()
    h, w = imgbinary.shape[:2]
    mask = np.zeros((h + 2, w + 2), np.uint8)
    im_flood_fill = im_flood_fill.astype("uint8")
    cv2.floodFill(im_flood_fill, mask, (0, 0), 255)
    im_flood_fill_inv = cv2.bitwise_not(im_flood_fill)
    img_out = imgbinary | im_flood_fill_inv
    return img_out 

def extract_borders(label_image):
    labels = np.unique(label_image[label_image > 0])
    d = {}
    contourAll=[]
    #contourAll=np.zeros(len(labels))
    i=0	
    for label in labels:
        y = label_image == label
        y = y * 255
        y = y.astype('uint8')
        contours, hierarchy = cv2.findContours(y, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours1 = np.squeeze(contours)
        contourAll.append(contours)
        #contourAll[i,0]=contours[:]
        i=i+1
        d[label] = contours1.tolist()        
    #contourAllArray=np.asarray(contourAll)
    df = pd.DataFrame([d]).T
    df = df.reset_index()
    df.columns = ['label', 'coords']
    return df, contourAll

def draw_boundaries(image):
    #Takes a color image and mark all boundaries of the colored objects.
    segments_fz = felzenszwalb(image, scale=1, sigma=0.000001, min_size=1)
    marked = mark_boundaries(image, segments_fz, color= (255, 255, 255), mode='outer')
    iy , ix, iz = np.where( marked == (255, 255, 255) )
    newcolor = np.zeros((image.shape[:3]))
    newcolor[iy,ix,0] = 0
    newcolor[iy,ix,1] = 0
    newcolor[iy,ix,2] = 255
    #iy , ix,_  = np.where( marked == (255, 255, 255) )
    #newgray = np.zeros((image.shape[:2]))
    #newgray[iy,ix] = 255
    return newcolor, marked, segments_fz


def normalize_to_uint8(arr):
    """Scale array linearly to 0..255 (safe for constant arrays and int64)."""
    arr = np.asarray(arr, dtype=np.float64)
    mn, mx = arr.min(), arr.max()
    if mx == mn:
        return np.zeros(arr.shape, dtype=np.uint8)
    return np.uint8(255 * (arr - mn) / (mx - mn))


def colorize(arr):
    """Normalize and apply JET colormap."""
    return cv2.applyColorMap(normalize_to_uint8(arr), cv2.COLORMAP_JET)


def object_stats(label_img):
    """
    For each label (0 = background) compute contour, minEnclosingCircle,
    area centroid (from contour moments) and area.
    """
    stats = []
    for lid in np.unique(label_img):
        if lid == 0:
            continue
        m = np.uint8(label_img == lid) * 255
        cnts = imutils.grab_contours(
            cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE))
        if not cnts:
            continue
        c = max(cnts, key=cv2.contourArea)
        M = cv2.moments(c)
        if M["m00"] == 0:
            continue
        (x, y), r = cv2.minEnclosingCircle(c)
        stats.append(dict(
            label=int(lid),
            contour=c,
            circle_x=x, circle_y=y,
            radius_px=r,
            radius_um=r * PIXEL_SIZE * 1e6,
            cx=M["m10"] / M["m00"], cy=M["m01"] / M["m00"],
            area_px=cv2.contourArea(c),
            area_um2=cv2.contourArea(c) * (PIXEL_SIZE * 1e6) ** 2,
        ))
    return stats


def draw_stats(image, stats, circles=True, contours=True, centroids=True):
    """Draw contours (red), enclosing circles (green), centroids (green)."""
    out = image.copy()
    for s in stats:
        if contours:
            cv2.drawContours(out, [s["contour"]], -1, (0, 0, 255), 2)
        if circles:
            cv2.circle(out, (int(s["circle_x"]), int(s["circle_y"])), int(s["radius_px"]), (0, 255, 0), 2)
        if centroids:
            cv2.circle(out, (int(s["cx"]), int(s["cy"])), 6, (0, 255, 0), -1)
            #cv2.putText(out, f"#{s['label']}", (int(s["cx"]) + 8, int(s["cy"])),cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 4)
    return out






# Main Pipeline
# =============================================================================
def main():
    print("Starting impact detection pipeline...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    #Read image
    original_image = read_color_image(INPUT_PATH)

    #Convert color to gray image
    gray_image = cv2.cvtColor(original_image, cv2.COLOR_BGR2GRAY)

    if OBJECT_BRIGHTNESS == 'dark':
        gray_image = 255-gray_image

    # 1. OTSU binary
    _, binary_image = cv2.threshold(gray_image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # 2.  Fill holes (1) = Fill black contour holes in white
    binary_image[0, :] = 0
    filled_1_binary = fillhole(binary_image)

    # 3. Find contours
    all_contours, _ = findAllContours(filled_1_binary)

    # 4. Determine areas of contour objects and
    # 5. Delete objects with areas less than or equal to 100px
    MIN_AREA_PX = (0.000006/PIXEL_SIZE)*2 # minimum object area
    filtered_contours = [c for c in all_contours if cv2.contourArea(c) > MIN_AREA_PX]

    # 6. Find ROI of objects larger than 100 px and draw the contours in white in a black image of the original size, and fill objects in white
    large_mask = np.zeros_like(binary_image)
    cv2.drawContours(large_mask, filtered_contours, -1, (255, 255, 255), cv2.FILLED)



    # --- Morphology sequence -----
    filled_a3 = process_path_a(large_mask)    
    filled_b3 = process_path_b(large_mask)

    if RUN_MODE == 'b_only':
        contours_b = imutils.grab_contours(
            cv2.findContours(filled_b3, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE))
        print(f"[INFO] {len(contours_b)} unique contours found")

        if not contours_b:
            print("[WARN] No contour found.")
            return dict(images={}, contours=[])

        if ONLY_LARGEST_OBJECT:
            largest = max(contours_b, key=cv2.contourArea)
            contours_b = [largest]
            area_px = cv2.contourArea(largest)
            print(f"[INFO] largest contour: {area_px:.0f} px "
                  f"= {area_px * (PIXEL_SIZE * 1e6) ** 2:.1f} µm²")

        contours_b_image = original_image.copy()
        cv2.drawContours(contours_b_image, contours_b, -1, (0, 0, 255), 3)
        cv2.imwrite(f'{OUTPUT_DIR}contours_path_b.png', contours_b_image)

        print("Path B finished.")
        return dict(images={'contours_path_b': contours_b_image}, contours=contours_b)



    filled_a3 = process_path_a(large_mask)
    
    # Sequence A: separation
    # =========================================================================
    # 7. Labels before separation
    labels_before = label(filled_a3)
    labels_before_color = colorize(labels_before)

    # 8. Contours before separation
    contours_before, _ = findAllContours(filled_a3)
    contours_before_image = original_image.copy()
    cv2.drawContours(contours_before_image, contours_before, -1, (0, 255, 0), 3)

    # 9. ROI before separation (bounding boxes enlarged by 50 %)
    roi_mask = np.zeros_like(original_image)
    h_img, w_img = original_image.shape[:2]
    for contour in contours_before:
        x, y, w, h = cv2.boundingRect(contour)
        new_x = max(int(x - w / 4), 0)
        new_y = max(int(y - h / 4), 0)
        new_w = min(int(w + w / 2), w_img - new_x)
        new_h = min(int(h + h / 2), h_img - new_y)
        cv2.rectangle(roi_mask, (new_x, new_y),
                      (new_x + new_w, new_y + new_h), (255, 255, 255), -1)
    roi_before_image = cv2.bitwise_and(original_image, roi_mask)

    # 10. Distance transform + watershed
    distance_transform = ndimage.distance_transform_edt(filled_a3)
    coords = peak_local_max(distance_transform, min_distance=MIN_DISTANCE, labels=filled_a3)
    local_maxima = np.zeros(distance_transform.shape, dtype=bool)
    local_maxima[tuple(coords.T)] = True
    markers = ndimage.label(local_maxima, structure=np.ones((3, 3)))[0]
    labels_after = watershed(-distance_transform, markers, mask=filled_a3)
    print(f"[INFO] {len(np.unique(labels_after)) - 1} unique segments found")

    distance_colormap = colorize(distance_transform.astype(int))

    # 12. Labels after separation (color)
    labels_after_color = colorize(labels_after)

    # 13. Contours after separation (A only)
    labels_after_u8 = normalize_to_uint8(labels_after)
    _, contours_after = extract_borders(labels_after_u8.copy())
    contours_after_image = original_image.copy()
    for c in contours_after:
        cv2.drawContours(contours_after_image, c, -1, (0, 255, 0), 3)

    
    # Sequence B: tight contours (no separation)
    # =========================================================================
    contours_path_b_list = imutils.grab_contours(cv2.findContours(filled_b3, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE))
    print(f"[INFO] {len(contours_path_b_list)} unique contours found")

    contours_path_b_image = original_image.copy()
    contours_path_b_binary = np.zeros(original_image.shape, dtype='uint8')
    for contour in contours_path_b_list:
        cv2.drawContours(contours_path_b_image, [contour], -1, (0, 255, 0), 3)
        cv2.drawContours(contours_path_b_binary, [contour], -1, (1, 1, 1), 1)

    
    # 11. Circles + centroids: BEFORE vs AFTER separation
    # =========================================================================
    # Before: only contours (path B), each connected component = one object
    labels_unseparated = label(filled_b3 > 0)
    stats_before = object_stats(labels_unseparated)
    circles_before_image = draw_stats(original_image, stats_before,
                                      circles=True, contours=False, centroids=False)

    # After: watershed-separated objects (path A)
    stats_after = object_stats(labels_after)
    circles_after_image = draw_stats(original_image, stats_after,
                                     circles=True, contours=False, centroids=False)

    print(f"[INFO] before: {len(stats_before)} objects, after: {len(stats_after)} objects")


   


    # Combine Path A and Path B
    # =========================================================================
    # 14. Fill holes per channel of path B result
    b_blue, b_green, b_red = cv2.split(contours_path_b_binary)
    b_result_label = cv2.merge([fillhole(b_blue), fillhole(b_green), fillhole(b_red)])
    b_result_label = (b_result_label / 255).astype(int)

    a_blue, a_green, a_red = cv2.split(labels_after_color)
    b_blue, b_green, b_red = cv2.split(b_result_label)

    combined_label_image = cv2.merge((np.multiply(a_blue, b_blue),
                                      np.multiply(a_green, b_green),
                                      np.multiply(a_red, b_red)))
    combined_label_color_black = combined_label_image.astype(np.uint8)

    _, _, combined_grayscale = draw_boundaries(combined_label_color_black.copy())
    combined_labels_raw = combined_grayscale.copy()      # raw label IDs
    _, combined_contours = extract_borders(combined_grayscale)

    combined_label_color = colorize(combined_labels_raw)

    combined_contours_image = original_image.copy()
    for c in combined_contours:
        cv2.drawContours(combined_contours_image, c, -1, (0, 0, 255), 3)

    # =========================================================================
    # Final image: contours incl. separations + centroids of all objects
    # =========================================================================
    stats_final = object_stats(combined_labels_raw)
    final_image = draw_stats(original_image, stats_final, circles=False, contours=True, centroids=True)
    

    # =========================================================================
    # Save outputs
    # =========================================================================
    output_images = {
        'circles_before_separation': circles_before_image,
        'circles_after_separation': circles_after_image,        
        'combined_contours': combined_contours_image,
        'final_contours_centroids': final_image,
    }
    for name, img in output_images.items():
        cv2.imwrite(f'{OUTPUT_DIR}{name}.png', img)

    print("Impact detection pipeline completed successfully!")
    return dict(images=output_images, stats_before=stats_before, stats_after=stats_after, final=stats_final)


# =============================================================================
if __name__ == "__main__":
    results = main()
    print("Script execution completed.")














































# %%
