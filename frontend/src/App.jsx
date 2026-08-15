import React, { useState } from "react";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [colors, setColors] = useState(6);
  const [gridSize, setGridSize] = useState(40);
  const [loading, setLoading] = useState(false);
  const [chartImage, setChartImage] = useState(null);
  const [excelUrl, setExcelUrl] = useState(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setPreviewUrl(URL.createObjectURL(selectedFile));
      setChartImage(null);
      setExcelUrl(null);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    const formData = new FormData();
    formData.append("image", file);
    formData.append("num_colors", colors);
    formData.append("grid_size", gridSize);

    try {
      const response = await fetch("http://127.0.0.1:5000/process", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Failed to process image");
      }

      const data = await response.json();

      // Matched keys to Flask app.py response
      setChartImage(`data:image/png;base64,${data.chart_base64}`);
      setExcelUrl(`http://127.0.0.1:5000${data.excel_url}`);
    } catch (error) {
      console.error("Error generating chart:", error);
      alert(
        "Error generating chart. Make sure your Python backend (app.py) is running on port 5000!",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="app-container"
      style={{
        padding: "2rem",
        fontFamily: "sans-serif",
        maxWidth: "1200px",
        margin: "0 auto",
      }}
    >
      <header style={{ textAlign: "center", marginBottom: "2rem" }}>
        <h1 style={{ color: "#2c3e50" }}>🧶 StitchSense</h1>
        <p style={{ color: "#7f8c8d" }}>
          AI Stitch Recognition & Color Chart Generator
        </p>
      </header>

      <main
        style={{ display: "grid", gridTemplateColumns: "1fr 2fr", gap: "2rem" }}
      >
        {/* Controls Section */}
        <section
          style={{
            background: "#f8f9fa",
            padding: "1.5rem",
            borderRadius: "8px",
            height: "fit-content",
          }}
        >
          <h3>Settings</h3>
          <form
            onSubmit={handleSubmit}
            style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}
          >
            <div>
              <label
                style={{
                  display: "block",
                  fontWeight: "bold",
                  marginBottom: "0.5rem",
                }}
              >
                Upload Photo:
              </label>
              <input
                type="file"
                accept="image/*"
                onChange={handleFileChange}
                required
              />
            </div>

            <div>
              <label
                style={{
                  display: "block",
                  fontWeight: "bold",
                  marginBottom: "0.5rem",
                }}
              >
                Color Palette Count: {colors}
              </label>
              <input
                type="range"
                min="2"
                max="12"
                value={colors}
                onChange={(e) => setColors(e.target.value)}
                style={{ width: "100%" }}
              />
            </div>

            <div>
              <label
                style={{
                  display: "block",
                  fontWeight: "bold",
                  marginBottom: "0.5rem",
                }}
              >
                Grid Detail Size: {gridSize}
              </label>
              <input
                type="range"
                min="10"
                max="80"
                value={gridSize}
                onChange={(e) => setGridSize(e.target.value)}
                style={{ width: "100%" }}
              />
            </div>

            <button
              type="submit"
              disabled={loading || !file}
              style={{
                padding: "0.75rem",
                backgroundColor: loading ? "#bdc3c7" : "#3498db",
                color: "white",
                border: "none",
                borderRadius: "4px",
                cursor: loading ? "not-allowed" : "pointer",
                fontWeight: "bold",
                fontSize: "1rem",
              }}
            >
              {loading ? "Processing Image..." : "Generate Chart"}
            </button>
          </form>
        </section>

        {/* Display Section */}
        <section
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: "1rem",
          }}
        >
          {/* Original Preview */}
          <div
            style={{
              border: "1px solid #ddd",
              padding: "1rem",
              borderRadius: "8px",
              textAlign: "center",
            }}
          >
            <h4>Original Image</h4>
            {previewUrl ? (
              <img
                src={previewUrl}
                alt="Original"
                style={{
                  maxWidth: "100%",
                  maxHeight: "400px",
                  objectFit: "contain",
                }}
              />
            ) : (
              <p style={{ color: "#aaa", marginTop: "4rem" }}>
                Upload an image to see preview
              </p>
            )}
          </div>

          {/* Generated Output */}
          <div
            style={{
              border: "1px solid #ddd",
              padding: "1rem",
              borderRadius: "8px",
              textAlign: "center",
            }}
          >
            <h4>Generated Stitch Chart</h4>
            {chartImage ? (
              <div>
                <img
                  src={chartImage}
                  alt="Color Chart"
                  style={{
                    maxWidth: "100%",
                    maxHeight: "400px",
                    objectFit: "contain",
                  }}
                />
                {excelUrl && (
                  <div style={{ marginTop: "1rem" }}>
                    <a
                      href={excelUrl}
                      download
                      style={{
                        display: "inline-block",
                        padding: "0.5rem 1rem",
                        backgroundColor: "#27ae60",
                        color: "white",
                        textDecoration: "none",
                        borderRadius: "4px",
                        fontWeight: "bold",
                      }}
                    >
                      📊 Download Excel Pattern
                    </a>
                  </div>
                )}
              </div>
            ) : (
              <p style={{ color: "#aaa", marginTop: "4rem" }}>
                Generated chart will appear here
              </p>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
