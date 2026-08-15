# StitchSense

StitchSense is a full-stack tool built to convert photos of finished crochet panels into color-coded grid charts.

As someone who crochets—especially fillet sweaters and tapestry colorwork—a lot of time goes into manually translating finished designs or rough photos into grid patterns. Instead of opening Google Sheets or graph paper and manually filling in every single cell one by one to document or reproduce a design, this app automates that workflow.

---

## How It Works

The app takes an image of a panel, cleans up yarn texture noise, detects the main yarn colors, and maps the photo onto a customizable grid.

1. **Preprocessing & Noise Reduction:** Resizes the image and applies a slight Gaussian blur so the algorithm doesn't mistake individual thread highlights or fuzzy yarn texture for distinct colors.
2. **Color Extraction (K-Means):** Runs K-means clustering across the image pixels to extract the top dominant yarn colors in the panel.
3. **Grid Mapping:** Divides the image into an $N \times N$ grid, calculates the average color of each grid cell, and assigns it to the closest color from the extracted palette.
4. **Export:** Renders the chart side-by-side in the web UI and generates a color-filled Excel sheet (matching the layout of manual Google Sheets/Excel charts).

---

## Tech Stack

- **Frontend:** React (Vite), JavaScript, HTML/CSS
- **Backend:** Python, Flask, Flask-CORS
- **Computer Vision & Processing:** OpenCV (`cv2`), NumPy, Scikit-learn (K-Means)
- **Data Export:** OpenPyXL / Pandas

---

## Project Structure

```text
StitchSense/
├── backend/
│   ├── app.py           # Flask API endpoints (/process, /download-excel)
│   ├── color_chart.py   # Core CV & K-means processing pipeline
│   └── requirements.txt
└── frontend/
    └── src/
        ├── App.jsx      # React UI, image upload, sliders, chart preview
        └── App.css
```
