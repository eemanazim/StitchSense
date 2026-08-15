"""
color_chart.py
--------------
Core StitchSense pipeline:

  photo of crochet panel  ->  K-means color clustering  ->  grid mapping
  ->  color-coded chart (image)  +  color-coded chart (Excel)

This file has NO web framework code in it on purpose. Keep the "brain"
of the project separate from the API/frontend so you can test it from
a plain Python script first (much faster to debug than through a browser).

Run it directly to try it on one photo:

    python color_chart.py path/to/photo.jpg --colors 6 --grid 40

"""

import argparse
import numpy as np
import cv2
from sklearn.cluster import KMeans
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Alignment
from openpyxl.utils import get_column_letter


# ---------------------------------------------------------------------
# STEP 1: Load + clean up the photo
# ---------------------------------------------------------------------
def load_and_preprocess(image_path, max_dim=800):
    """
    Load an image and make it easier to cluster:
      - resize so processing is fast and consistent across photos
      - slight blur to smooth out noise/texture from yarn fibers
        (without this, K-means sees every little thread highlight
        as a "new color", which makes charts noisy)
    """
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Could not read image: {image_path}")

    # cv2 loads as BGR, convert to RGB so colors look right everywhere else
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # Resize keeping aspect ratio, longest side = max_dim
    h, w = img.shape[:2]
    scale = max_dim / max(h, w)
    img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

    # Light blur to reduce yarn-texture noise before clustering
    img = cv2.GaussianBlur(img, (5, 5), 0)

    return img


# ---------------------------------------------------------------------
# STEP 2: K-means clustering to find the N dominant yarn colors
# ---------------------------------------------------------------------
def find_dominant_colors(img, n_colors=6, random_state=42):
    """
    Reshape the image into a big list of pixels (ignore x/y position)
    and run K-means to find n_colors "centers" — these become your
    yarn color palette.

    Returns:
        kmeans: fitted KMeans model (has .predict() for later use)
        palette: (n_colors, 3) array of RGB values, the cluster centers
    """
    pixels = img.reshape(-1, 3).astype(np.float64)

    kmeans = KMeans(n_clusters=n_colors, random_state=random_state, n_init=10)
    kmeans.fit(pixels)

    palette = kmeans.cluster_centers_.astype(np.uint8)
    return kmeans, palette


# ---------------------------------------------------------------------
# STEP 3: Lay a grid over the image, assign each cell a cluster color
# ---------------------------------------------------------------------
def build_grid(img, kmeans, grid_size=40):
    """
    Divide the image into a grid_size x grid_size grid (roughly — the
    exact cell count depends on aspect ratio). For each cell, average
    its pixels and ask the ALREADY-FITTED kmeans model which cluster
    that average color belongs to. This is how a photo becomes a
    "chart" of discrete stitch cells instead of a continuous image.

    Returns:
        grid_labels: 2D numpy array (rows x cols) of cluster indices
    """
    h, w = img.shape[:2]
    # Keep cells roughly square by scaling rows/cols to aspect ratio
    cols = grid_size
    rows = max(1, int(grid_size * h / w))

    cell_h = h / rows
    cell_w = w / cols

    grid_labels = np.zeros((rows, cols), dtype=int)

    for r in range(rows):
        for c in range(cols):
            y0, y1 = int(r * cell_h), int((r + 1) * cell_h)
            x0, x1 = int(c * cell_w), int((c + 1) * cell_w)
            cell = img[y0:y1, x0:x1].reshape(-1, 3)
            if cell.size == 0:
                continue
            avg_color = cell.mean(axis=0).reshape(1, -1)
            label = kmeans.predict(avg_color)[0]
            grid_labels[r, c] = label

    return grid_labels


# ---------------------------------------------------------------------
# STEP 4a: Render the chart back out as an image (for the UI preview)
# ---------------------------------------------------------------------
def render_chart_image(grid_labels, palette, cell_px=20, grid_lines=True):
    """
    Turn the grid of cluster labels back into a picture: a big
    pixelated, color-coded chart. cell_px controls how big each
    square is drawn (bigger = easier to read, bigger file).
    """
    rows, cols = grid_labels.shape
    chart = np.zeros((rows * cell_px, cols * cell_px, 3), dtype=np.uint8)

    for r in range(rows):
        for c in range(cols):
            color = palette[grid_labels[r, c]]
            y0, y1 = r * cell_px, (r + 1) * cell_px
            x0, x1 = c * cell_px, (c + 1) * cell_px
            chart[y0:y1, x0:x1] = color

    if grid_lines:
        line_color = (60, 60, 60)
        for r in range(rows + 1):
            y = min(r * cell_px, chart.shape[0] - 1)
            chart[y:y + 1, :] = line_color
        for c in range(cols + 1):
            x = min(c * cell_px, chart.shape[1] - 1)
            chart[:, x:x + 1] = line_color

    return chart  # RGB numpy array, ready to save with cv2 (convert to BGR first)


# ---------------------------------------------------------------------
# STEP 4b: Export the same chart as a color-coded Excel sheet
# ---------------------------------------------------------------------
def export_chart_excel(grid_labels, palette, out_path="chart.xlsx"):
    """
    Writes an Excel file where each cell is colored to match the
    stitch chart — the same format you've been building by hand.
    """
    rows, cols = grid_labels.shape
    wb = Workbook()
    ws = wb.active
    ws.title = "StitchChart"

    # Make cells roughly square-looking in Excel
    for c in range(cols):
        ws.column_dimensions[get_column_letter(c + 1)].width = 3
    for r in range(rows):
        ws.row_dimensions[r + 1].height = 15

    for r in range(rows):
        for c in range(cols):
            color = palette[grid_labels[r, c]]
            hex_color = "%02X%02X%02X" % tuple(int(v) for v in color)
            cell = ws.cell(row=r + 1, column=c + 1)
            cell.fill = PatternFill(start_color=hex_color, end_color=hex_color, fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")

    # Add a small legend below the chart: color swatch -> RGB value
    legend_row = rows + 3
    ws.cell(row=legend_row, column=1, value="Color legend:")
    for i, color in enumerate(palette):
        hex_color = "%02X%02X%02X" % tuple(int(v) for v in color)
        swatch = ws.cell(row=legend_row + 1 + i, column=1)
        swatch.fill = PatternFill(start_color=hex_color, end_color=hex_color, fill_type="solid")
        ws.cell(row=legend_row + 1 + i, column=2, value=f"RGB{tuple(int(v) for v in color)}")

    wb.save(out_path)
    return out_path


# ---------------------------------------------------------------------
# Convenience: run the whole pipeline in one call
# ---------------------------------------------------------------------
def generate_chart(image_path, n_colors=6, grid_size=40, cell_px=20):
    """
    One function that does everything, useful for the API layer.
    Returns a dict with the chart image (numpy array, RGB) and the
    path to a generated Excel file.
    """
    img = load_and_preprocess(image_path)
    kmeans, palette = find_dominant_colors(img, n_colors=n_colors)
    grid_labels = build_grid(img, kmeans, grid_size=grid_size)
    chart_img = render_chart_image(grid_labels, palette, cell_px=cell_px)
    excel_path = export_chart_excel(grid_labels, palette, out_path="chart_output.xlsx")

    return {
        "original": img,
        "chart_image": chart_img,
        "palette": palette,
        "excel_path": excel_path,
        "grid_shape": grid_labels.shape,
    }


# ---------------------------------------------------------------------
# CLI entry point — lets you test this file standalone, no server needed
# ---------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a stitch color chart from a photo.")
    parser.add_argument("image_path", help="Path to a crochet panel photo")
    parser.add_argument("--colors", type=int, default=6, help="Number of dominant colors to detect")
    parser.add_argument("--grid", type=int, default=40, help="Grid columns (rows auto-scale to aspect ratio)")
    parser.add_argument("--cell-px", type=int, default=20, help="Pixel size per chart cell in the output image")
    args = parser.parse_args()

    result = generate_chart(args.image_path, n_colors=args.colors, grid_size=args.grid, cell_px=args.cell_px)

    # Save outputs next to the script so you can open them immediately
    original_bgr = cv2.cvtColor(result["original"], cv2.COLOR_RGB2BGR)
    chart_bgr = cv2.cvtColor(result["chart_image"], cv2.COLOR_RGB2BGR)
    cv2.imwrite("original_resized.png", original_bgr)
    cv2.imwrite("chart_output.png", chart_bgr)

    print(f"Grid shape (rows x cols): {result['grid_shape']}")
    print("Saved: original_resized.png, chart_output.png, chart_output.xlsx")
