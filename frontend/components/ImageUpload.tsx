"use client";

import { useState, useRef } from "react";
import { Upload, X, CheckCircle, AlertCircle } from "lucide-react";

interface AnalysisResult {
  latitude?: number;
  longitude?: number;
  timestamp?: string;
  crack_score: number;
  corrosion_score: number;
  spalling_score: number;
  anomaly_score: number;
  geo_confidence?: number;
}

export default function ImageUpload() {
  const [preview, setPreview] = useState<string | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [assetId, setAssetId] = useState("");
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = (selectedFile: File) => {
    if (!selectedFile.type.startsWith("image/")) {
      setError("Please select an image file");
      return;
    }
    setFile(selectedFile);
    setError(null);
    const reader = new FileReader();
    reader.onload = (e) => setPreview(e.target?.result as string);
    reader.readAsDataURL(selectedFile);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) handleFileSelect(droppedFile);
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError("Please select an image");
      return;
    }

    setLoading(true);
    setError(null);
    const formData = new FormData();
    formData.append("file", file);
    if (assetId) formData.append("asset_id", assetId);
    if (notes) formData.append("inspection_notes", notes);

    try {
      const response = await fetch("http://localhost:8000/upload-image", {
        method: "POST",
        body: formData,
      });
      const data = await response.json();
      setResult(data);
      setFile(null);
      setPreview(null);
      setAssetId("");
      setNotes("");
    } catch (err) {
      setError("Upload failed. Please try again.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const clearPreview = () => {
    setPreview(null);
    setFile(null);
    setError(null);
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
      <div>
        <h2 style={{ fontSize: "1.875rem", fontWeight: "bold", color: "var(--gray-900)", marginBottom: "0.5rem" }}>Upload Inspection Image</h2>
        <p style={{ color: "var(--gray-600)" }}>Upload infrastructure photos for analysis and condition assessment</p>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
        gap: "1.5rem"
      }}>
        <div style={{ gridColumn: "span 2" }}>
          <form onSubmit={handleUpload} style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
            <div
              onDrop={handleDrop}
              onDragOver={(e) => e.preventDefault()}
              style={{
                border: "2px dashed var(--gray-300)",
                borderRadius: "var(--border-radius)",
                padding: "3rem",
                textAlign: "center",
                backgroundColor: "var(--gray-50)",
                cursor: "pointer",
                transition: "all 0.2s ease"
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.borderColor = "var(--primary)";
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.borderColor = "var(--gray-300)";
              }}
            >
              {preview ? (
                <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                  <img
                    src={preview}
                    alt="Preview"
                    style={{ maxHeight: "16rem", margin: "0 auto", borderRadius: "var(--border-radius)" }}
                  />
                  <button
                    type="button"
                    onClick={clearPreview}
                    style={{
                      fontSize: "0.875rem",
                      color: "var(--danger)",
                      fontWeight: "500",
                      background: "none",
                      border: "none",
                      cursor: "pointer"
                    }}
                  >
                    Remove Image
                  </button>
                </div>
              ) : (
                <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
                  <Upload style={{ margin: "0 auto", color: "var(--gray-400)" }} size={40} />
                  <div>
                    <p style={{ color: "var(--gray-900)", fontWeight: "500" }}>Drag and drop your image here</p>
                    <p style={{ fontSize: "0.875rem", color: "var(--gray-600)" }}>or click to browse</p>
                  </div>
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept="image/*"
                    onChange={(e) => e.target.files?.[0] && handleFileSelect(e.target.files[0])}
                    style={{ display: "none" }}
                  />
                  <button
                    type="button"
                    onClick={() => fileInputRef.current?.click()}
                    className="btn-primary"
                    style={{ margin: "0 auto" }}
                  >
                    Select Image
                  </button>
                </div>
              )}
            </div>

            {preview && (
              <div className="card">
                <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                  <div>
                    <label style={{ display: "block", fontSize: "0.875rem", fontWeight: "500", color: "var(--gray-900)", marginBottom: "0.5rem" }}>
                      Asset ID (Optional)
                    </label>
                    <input
                      type="text"
                      value={assetId}
                      onChange={(e) => setAssetId(e.target.value)}
                      placeholder="Enter asset ID if known"
                      style={{ width: "100%" }}
                    />
                  </div>

                  <div>
                    <label style={{ display: "block", fontSize: "0.875rem", fontWeight: "500", color: "var(--gray-900)", marginBottom: "0.5rem" }}>
                      Inspection Notes (Optional)
                    </label>
                    <textarea
                      value={notes}
                      onChange={(e) => setNotes(e.target.value)}
                      placeholder="Add any inspection notes..."
                      style={{ width: "100%", minHeight: "100px" }}
                    />
                  </div>

                  <button
                    type="submit"
                    disabled={loading}
                    className="btn-primary"
                    style={{ width: "100%", opacity: loading ? 0.5 : 1 }}
                  >
                    {loading ? "Analyzing..." : "Upload & Analyze"}
                  </button>
                </div>
              </div>
            )}

            {error && (
              <div style={{ display: "flex", gap: "0.75rem", padding: "1rem", backgroundColor: "rgba(239, 68, 68, 0.05)", border: "1px solid var(--danger)", borderRadius: "var(--border-radius)" }}>
                <AlertCircle style={{ color: "var(--danger)", flexShrink: 0 }} size={20} />
                <p style={{ color: "var(--danger)", fontSize: "0.875rem" }}>{error}</p>
              </div>
            )}
          </form>
        </div>

        {result && (
          <div className="card" style={{ height: "fit-content" }}>
            <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", marginBottom: "1.5rem" }}>
              <CheckCircle style={{ color: "var(--success)" }} size={24} />
              <h3 style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)" }}>Analysis Complete</h3>
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
              {result.latitude && result.longitude && (
                <div>
                  <p style={{ fontSize: "0.75rem", color: "var(--gray-600)", marginBottom: "0.25rem" }}>Location</p>
                  <p style={{ fontSize: "0.875rem", fontWeight: "500", color: "var(--gray-900)" }}>
                    {result.latitude.toFixed(4)}, {result.longitude.toFixed(4)}
                  </p>
                  {result.geo_confidence && (
                    <p style={{ fontSize: "0.75rem", color: "var(--gray-500)", marginTop: "0.25rem" }}>
                      Confidence: {(result.geo_confidence * 100).toFixed(0)}%
                    </p>
                  )}
                </div>
              )}

              <div style={{ borderTop: "1px solid var(--gray-200)", paddingTop: "1rem" }}>
                <p style={{ fontSize: "0.75rem", color: "var(--gray-600)", fontWeight: "500", marginBottom: "0.75rem" }}>Condition Scores</p>
                <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
                  {[
                    { label: "Crack Score", value: result.crack_score, color: "var(--danger)" },
                    { label: "Corrosion Score", value: result.corrosion_score, color: "var(--warning)" },
                    { label: "Spalling Score", value: result.spalling_score, color: "#eab308" },
                    { label: "Anomaly Score", value: result.anomaly_score, color: "var(--secondary)" }
                  ].map((item, idx) => (
                    <div key={idx}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.25rem" }}>
                        <span style={{ fontSize: "0.75rem", color: "var(--gray-600)" }}>{item.label}</span>
                        <span style={{ fontSize: "0.875rem", fontWeight: "600", color: "var(--gray-900)" }}>
                          {item.value !== undefined ? item.value.toFixed(2) : "N/A"}
                        </span>
                      </div>
                      <div style={{ width: "100%", backgroundColor: "var(--gray-200)", borderRadius: "9999px", height: "0.5rem" }}>
                        <div
                          style={{
                            backgroundColor: item.color,
                            height: "0.5rem",
                            borderRadius: "9999px",
                            width: `${Math.min(item.value * 10, 100)}%`
                          }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
