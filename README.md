# StitchSense — AI Stitch Recognition & Color Chart Generator

Upload a photo of a crochet panel → get an auto-generated, color-coded
stitch chart (the part you currently do by hand).

This repo is a working starter — the core pipeline already runs end to
end. Your job over the next two weeks is to run it on **your own
photos**, tune it, and wrap it in the frontend.

---

## 1. What's already built for you

```
StitchSense/
├── README.md                  <- you are here
├── backend/
│   ├── color_chart.py         <- the core pipeline (K-means + grid mapping)
│   ├── app.py                 <- Flask API that wraps color_chart.py
│   └── requirements.txt
└── frontend/
    └── src/
        └── App.jsx            <- upload UI, side-by-side view, sliders
```

The pipeline has 4 steps — read `color_chart.py` top to bottom, it's
commented like a tutorial:

1. **`load_and_preprocess`** — loads your photo, resizes it, blurs it
   slightly (removes yarn-texture noise so K-means doesn't treat every
   thread highlight as its own color).
2. **`find_dominant_colors`** — runs K-means on every pixel to find the
   N most common colors in the photo. This *is* your color palette.
3. **`build_grid`** — lays an NxN grid over the photo, averages the
   color inside each cell, and assigns that cell to its nearest
   palette color. This is what turns a photo into a "chart."
4. **`render_chart_image`** / **`export_chart_excel`** — draws the
   result back out, either as a picture (for the web UI) or a
   color-filled Excel sheet (same format as your manual charts).

---

## 2. Setup (do this first)

```bash
cd StitchSense/backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Test the core pipeline on one photo, no server needed:

```bash
python color_chart.py path/to/your_panel_photo.jpg --colors 6 --grid 40
```

This writes three files next to the script:
- `original_resized.png` — what the pipeline actually saw
- `chart_output.png` — the generated chart
- `chart_output.xlsx` — the same chart as a colored Excel sheet

Open all three. If the chart looks noisy or the colors are wrong,
that's your Day 6-8 tuning work (see below) — it's expected at first.

---

## 3. Two-week plan

### Days 1–2 — Setup + data
- [ ] Collect 15–20 photos of panels you've already made. Aim for
      variety: different lighting, different color counts, close-up
      and full-panel shots.
- [ ] Get `color_chart.py` running on at least one photo (Section 2
      above).
- [ ] Push this repo to GitHub, commit early and often.

### Days 3–5 — Core pipeline (mostly done — your job is to validate it)
- [ ] Run the CLI on 5+ of your own photos.
- [ ] Read through each function in `color_chart.py` and make sure you
      can explain what it does out loud — you'll need this for your
      SOP and any interview questions.
- [ ] Confirm the Excel export looks like your manual charts.

### Days 6–8 — Refinement (this is where most of your real work is)
This is the part that actually makes the project *yours*. Things to try:
- [ ] **Grid size**: too small (`--grid 15`) = blocky/inaccurate; too
      large (`--grid 80`) = noisy, looks like static. Find the sweet
      spot for a typical panel photo.
- [ ] **Number of colors**: if your yarn has 4 real colors but you set
      `--colors 8`, K-means will split single colors into two
      (e.g. "cream" becomes "cream" + "slightly darker cream"). Try to
      auto-estimate this later (stretch goal below) or just let the
      user set it via the slider.
- [ ] **Lighting/shadows**: photograph the same panel in different
      light and see what breaks. Fixes to try, in order of effort:
      - increase the Gaussian blur kernel in `load_and_preprocess`
      - convert to a color space less sensitive to lighting before
        clustering (try HSV or LAB instead of RGB — this is a
        meaningful, explainable improvement to mention in your SOP)
      - normalize contrast/brightness before clustering
        (`cv2.convertScaleAbs` or CLAHE)
- [ ] Keep notes on what broke and what fixed it — this becomes your
      "what I'd improve with more time" README section, and it's good
      material for the SOP paragraph too.

### Days 9–11 — Frontend
- [ ] `cd frontend && npm create vite@latest . -- --template react`
      (or plug `App.jsx` into whatever React setup you're comfortable
      with).
- [ ] Wire it up to the Flask backend (`app.py`) — `App.jsx` already
      expects a `/generate-chart` endpoint and a color/grid slider.
- [ ] Run `python app.py` in one terminal and `npm run dev` in
      another, confirm the whole flow works: drag photo in → see
      original + chart side by side → download Excel.

### Days 12–14 — Polish + packaging
- [ ] Deploy: frontend to Vercel, backend to Render/Railway (both have
      free tiers that work fine for a demo).
- [ ] Record a 2-minute demo: photo in → chart out, show the slider
      changing the result live.
- [ ] Fill out the rest of this README: problem statement, before/after
      example images, what you'd improve with more time.
- [ ] Write your SOP paragraph (see below).

---

## 4. Stretch goal (only if Days 1–11 go smoothly)

A small CNN that classifies stitch type (single vs double vs treble
crochet) from a cropped image of a single stitch. This needs real
labeled data — realistically only attempt this if you have extra time,
since collecting and labeling enough stitch-level crops in a few days
is the hard part, not the model. If you do get here: crop close-up
photos of individual stitches, label them by type, and fine-tune a
small pretrained CNN (e.g. MobileNet via transfer learning) rather than
training from scratch.

---

## 5. SOP paragraph starter

> While making [your craft work], I found myself manually converting
> photos of finished panels into color charts, cell by cell, every
> time I wanted to document or share a pattern. I built StitchSense to
> automate this: it uses K-means clustering to detect the dominant
> yarn colors in a photo, then maps a grid over the image to generate
> a color-coded stitch chart automatically. The project let me apply
> unsupervised learning and classical computer-vision preprocessing
> (noise reduction, color-space conversion) to a real, repetitive
> problem from my own craft practice, and taught me how much of a
> "smart" pipeline's quality comes from preprocessing choices rather
> than the clustering algorithm itself.

Adjust based on what you actually find during Days 6–8 — the more
specific your "what broke and what I learned" details, the stronger
this reads.

---

## 6. Known limitations to mention in your README/demo

Being upfront about these shows judgment, not weakness:
- K-means doesn't know how many colors are "really" in the photo — you
  have to tell it, or estimate it (e.g. with the elbow method).
- Lighting and shadows can shift a single yarn color into two clusters.
- This detects **color regions**, not **stitch types** — a chart shows
  where colors change, not whether a cell is a single or double
  crochet (that's the stretch goal).
