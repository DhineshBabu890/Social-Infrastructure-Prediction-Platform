"use client";

import { useEffect, useState } from "react";
import { AlertCircle, TrendingDown, TrendingUp } from "lucide-react";

interface AnalysisData {
  bridge_id: string;
  bridge_name: string;
  condition_index: number;
  age: number;
  traffic_volume: number;
  last_inspection: string;
  days_until_maintenance: number;
  urgency_level: string;
  confidence_score: number;
  uncertainty_lower: number;
  uncertainty_upper: number;
  crack_severity: number;
  corrosion_level: number;
  anomalies: string[];
  recommendations: string[];
  trend: string;
}

interface BridgeAnalysisProps {
  bridgeId: string;
}

export default function BridgeAnalysis({ bridgeId }: BridgeAnalysisProps) {
  const [data, setData] = useState<AnalysisData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchAnalysis = async () => {
      try {
        const response = await fetch(
          `http://localhost:8000/bridge/${bridgeId}/analysis`
        );
        const result = await response.json();
        setData(result);
      } catch (err) {
        setError("Failed to load analysis");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchAnalysis();
  }, [bridgeId]);

  if (loading) {
    return (
      <div style={{ textAlign: "center", paddingTop: "3rem", paddingBottom: "3rem" }}>
        <div style={{
          display: "inline-block",
          animation: "spin 1s linear infinite",
          width: "2rem",
          height: "2rem",
          borderRadius: "50%",
          borderTop: "2px solid var(--primary)",
          borderRight: "2px solid transparent"
        }}></div>
        <p style={{ color: "var(--gray-600)", marginTop: "1rem" }}>Loading analysis...</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div style={{ display: "flex", gap: "0.75rem", padding: "1.5rem", backgroundColor: "rgba(239, 68, 68, 0.05)", border: "1px solid var(--danger)", borderRadius: "var(--border-radius)" }}>
        <AlertCircle style={{ color: "var(--danger)", flexShrink: 0 }} size={24} />
        <div>
          <h3 style={{ fontWeight: "600", color: "var(--danger)" }}>Error</h3>
          <p style={{ color: "var(--danger)", fontSize: "0.875rem" }}>{error || "Failed to load data"}</p>
        </div>
      </div>
    );
  }

  const getUrgencyColor = (urgency: string) => {
    switch (urgency?.toLowerCase()) {
      case "critical":
        return { bg: "rgba(239, 68, 68, 0.05)", text: "var(--danger)", border: "var(--danger)" };
      case "high":
        return { bg: "rgba(245, 158, 11, 0.05)", text: "var(--warning)", border: "var(--warning)" };
      case "medium":
        return { bg: "rgba(245, 158, 11, 0.05)", text: "#b45309", border: "#b45309" };
      default:
        return { bg: "rgba(16, 185, 129, 0.05)", text: "var(--success)", border: "var(--success)" };
    }
  };

  const urgencyColors = getUrgencyColor(data.urgency_level);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
      <div>
        <h2 style={{ fontSize: "1.875rem", fontWeight: "bold", color: "var(--gray-900)", marginBottom: "0.5rem" }}>{data.bridge_name}</h2>
        <p style={{ color: "var(--gray-600)" }}>ID: {data.bridge_id}</p>
      </div>

      <div style={{
        borderRadius: "var(--border-radius)",
        border: `1px solid ${urgencyColors.border}`,
        padding: "1.5rem",
        backgroundColor: urgencyColors.bg
      }}>
        <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between" }}>
          <div>
            <p style={{
              fontSize: "0.875rem",
              fontWeight: "500",
              color: urgencyColors.text,
              marginBottom: "0.5rem"
            }}>
              Urgency Level
            </p>
            <p style={{
              fontSize: "1.5rem",
              fontWeight: "bold",
              color: urgencyColors.text
            }}>
              {data.urgency_level}
            </p>
          </div>
          <div style={{ textAlign: "right" }}>
            <p style={{ fontSize: "0.875rem", color: "var(--gray-600)", marginBottom: "0.5rem" }}>Maintenance Required In</p>
            <p style={{ fontSize: "1.875rem", fontWeight: "bold", color: "var(--gray-900)" }}>{data.days_until_maintenance}</p>
            <p style={{ fontSize: "0.875rem", color: "var(--gray-600)" }}>days</p>
          </div>
        </div>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
        gap: "1.5rem"
      }}>
        <div className="card">
          <p style={{ fontSize: "0.875rem", color: "var(--gray-600)", marginBottom: "0.5rem" }}>Condition Index</p>
          <p style={{ fontSize: "1.875rem", fontWeight: "bold", color: "var(--gray-900)" }}>{(data.condition_index ?? 0).toFixed(1)}</p>
          <div style={{ marginTop: "0.75rem", width: "100%", backgroundColor: "var(--gray-200)", borderRadius: "9999px", height: "0.5rem" }}>
            <div
              style={{
                backgroundColor: "var(--primary)",
                height: "0.5rem",
                borderRadius: "9999px",
                width: `${Math.min(data.condition_index, 100)}%`
              }}
            />
          </div>
        </div>

        <div className="card">
          <p style={{ fontSize: "0.875rem", color: "var(--gray-600)", marginBottom: "0.5rem" }}>Age (Years)</p>
          <p style={{ fontSize: "1.875rem", fontWeight: "bold", color: "var(--gray-900)" }}>{data.age}</p>
          <p style={{ fontSize: "0.75rem", color: "var(--gray-500)", marginTop: "0.75rem" }}>Constructed {new Date().getFullYear() - data.age}</p>
        </div>

        <div className="card">
          <p style={{ fontSize: "0.875rem", color: "var(--gray-600)", marginBottom: "0.5rem" }}>Traffic Volume</p>
          <p style={{ fontSize: "1.875rem", fontWeight: "bold", color: "var(--gray-900)" }}>
            {((data.traffic_volume ?? 0) / 1000).toFixed(0)}K
          </p>
          <p style={{ fontSize: "0.75rem", color: "var(--gray-500)", marginTop: "0.75rem" }}>vehicles/year</p>
        </div>

        <div className="card">
          <p style={{ fontSize: "0.875rem", color: "var(--gray-600)", marginBottom: "0.5rem" }}>Last Inspection</p>
          <p style={{ fontSize: "1.125rem", fontWeight: "bold", color: "var(--gray-900)" }}>
            {new Date(data.last_inspection).toLocaleDateString()}
          </p>
          <p style={{ fontSize: "0.75rem", color: "var(--gray-500)", marginTop: "0.75rem" }}>
            {Math.floor(
              (new Date().getTime() - new Date(data.last_inspection).getTime()) /
                (1000 * 60 * 60 * 24)
            )}{" "}
            days ago
          </p>
        </div>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
        gap: "1.5rem"
      }}>
        <div className="card">
          <h3 style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)", marginBottom: "1.5rem" }}>Prediction Details</h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.5rem" }}>
                <p style={{ fontSize: "0.875rem", color: "var(--gray-600)" }}>Confidence Score</p>
                <p style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)" }}>
                  {((data.confidence_score ?? 0) * 100).toFixed(0)}%
                </p>
              </div>
              <div style={{ width: "100%", backgroundColor: "var(--gray-200)", borderRadius: "9999px", height: "0.5rem" }}>
                <div
                  style={{
                    backgroundColor: "var(--success)",
                    height: "0.5rem",
                    borderRadius: "9999px",
                    width: `${(data.confidence_score ?? 0) * 100}%`
                  }}
                />
              </div>
            </div>

            <div>
              <p style={{ fontSize: "0.875rem", color: "var(--gray-600)", marginBottom: "0.75rem" }}>Uncertainty Bounds</p>
              <div style={{ backgroundColor: "var(--gray-50)", borderRadius: "var(--border-radius)", padding: "1rem", display: "flex", flexDirection: "column", gap: "0.5rem" }}>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span style={{ fontSize: "0.875rem", color: "var(--gray-600)" }}>Lower Bound</span>
                  <span style={{ fontWeight: "600", color: "var(--gray-900)" }}>
                    {(data.uncertainty_lower ?? 0).toFixed(0)} days
                  </span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span style={{ fontSize: "0.875rem", color: "var(--gray-600)" }}>Upper Bound</span>
                  <span style={{ fontWeight: "600", color: "var(--gray-900)" }}>
                    {(data.uncertainty_upper ?? 0).toFixed(0)} days
                  </span>
                </div>
              </div>
            </div>

            <div>
              <p style={{ fontSize: "0.875rem", color: "var(--gray-600)", marginBottom: "0.5rem" }}>Trend</p>
              <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
                {data.trend === "improving" ? (
                  <TrendingDown style={{ color: "var(--success)" }} size={20} />
                ) : (
                  <TrendingUp style={{ color: "var(--danger)" }} size={20} />
                )}
                <span style={{ fontWeight: "600", color: "var(--gray-900)", textTransform: "capitalize" }}>
                  {data.trend}
                </span>
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <h3 style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)", marginBottom: "1.5rem" }}>Defect Analysis</h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.5rem" }}>
                <p style={{ fontSize: "0.875rem", color: "var(--gray-600)" }}>Crack Severity</p>
                <p style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)" }}>
                  {((data.crack_severity ?? 0) * 100).toFixed(0)}%
                </p>
              </div>
              <div style={{ width: "100%", backgroundColor: "var(--gray-200)", borderRadius: "9999px", height: "0.5rem" }}>
                <div
                  style={{
                    backgroundColor: "var(--danger)",
                    height: "0.5rem",
                    borderRadius: "9999px",
                    width: `${(data.crack_severity ?? 0) * 100}%`
                  }}
                />
              </div>
            </div>

            <div>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.5rem" }}>
                <p style={{ fontSize: "0.875rem", color: "var(--gray-600)" }}>Corrosion Level</p>
                <p style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)" }}>
                  {((data.corrosion_level ?? 0) * 100).toFixed(0)}%
                </p>
              </div>
              <div style={{ width: "100%", backgroundColor: "var(--gray-200)", borderRadius: "9999px", height: "0.5rem" }}>
                <div
                  style={{
                    backgroundColor: "var(--warning)",
                    height: "0.5rem",
                    borderRadius: "9999px",
                    width: `${(data.corrosion_level ?? 0) * 100}%`
                  }}
                />
              </div>
            </div>

            {data.anomalies && data.anomalies.length > 0 && (
              <div>
                <p style={{ fontSize: "0.875rem", color: "var(--gray-600)", marginBottom: "0.75rem" }}>Detected Anomalies</p>
                <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
                  {data.anomalies.map((anomaly, idx) => (
                    <div key={idx} style={{ display: "flex", alignItems: "flex-start", gap: "0.5rem", padding: "0.5rem", backgroundColor: "var(--gray-50)", borderRadius: "var(--border-radius)" }}>
                      <AlertCircle style={{ color: "var(--warning)", flexShrink: 0, marginTop: "0.125rem" }} size={16} />
                      <span style={{ fontSize: "0.875rem", color: "var(--gray-700)" }}>{anomaly}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {data.recommendations && data.recommendations.length > 0 && (
        <div style={{
          backgroundColor: "rgba(37, 99, 235, 0.05)",
          border: "1px solid var(--primary)",
          borderRadius: "var(--border-radius)",
          padding: "1.5rem"
        }}>
          <h3 style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--primary-dark)", marginBottom: "1rem" }}>Recommendations</h3>
          <ul style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
            {data.recommendations.map((rec, idx) => (
              <li key={idx} style={{ display: "flex", gap: "0.75rem" }}>
                <span style={{ color: "var(--primary)", fontWeight: "bold", flexShrink: 0 }}>{idx + 1}.</span>
                <span style={{ color: "var(--primary-dark)" }}>{rec}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
