"use client";

import { useState } from "react";
import { Search, AlertCircle, AlertTriangle, AlertOctagon, CheckCircle } from "lucide-react";

interface Bridge {
  bridge_id: string;
  bridge_name: string;
  condition_index: number;
  days_until_maintenance: number;
  age: number;
  traffic_volume: number;
  urgency_level: string;
}

interface BridgeSearchProps {
  onBridgeSelect: (bridgeId: string) => void;
}

export default function BridgeSearch({ onBridgeSelect }: BridgeSearchProps) {
  const [searchQuery, setSearchQuery] = useState("");
  const [results, setResults] = useState<Bridge[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    setLoading(true);
    setSearched(true);
    try {
      const url = new URL("http://localhost:8000/search");
      url.searchParams.append("query", searchQuery);
      
      console.log("Searching with URL:", url.toString());
      
      const response = await fetch(url.toString());
      
      console.log("Response status:", response.status);
      
      if (!response.ok) {
        const errorText = await response.text();
        console.error("Error response:", errorText);
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      console.log("Search results:", data);
      
      setResults(Array.isArray(data.results) ? data.results : []);
    } catch (error) {
      console.error("Search failed:", error);
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const getUrgencyBadge = (urgency: string) => {
    const baseStyle = {
      display: "inline-flex",
      alignItems: "center",
      gap: "0.25rem",
      padding: "0.375rem 0.75rem",
      borderRadius: "9999px",
      fontSize: "0.75rem",
      fontWeight: "600"
    };
    
    switch (urgency?.toLowerCase()) {
      case "critical":
        return (
          <span style={{ ...baseStyle, backgroundColor: "rgba(239, 68, 68, 0.1)", color: "var(--danger)" }}>
            <AlertOctagon size={14} /> Critical
          </span>
        );
      case "high":
        return (
          <span style={{ ...baseStyle, backgroundColor: "rgba(245, 158, 11, 0.1)", color: "var(--warning)" }}>
            <AlertTriangle size={14} /> High
          </span>
        );
      case "medium":
        return (
          <span style={{ ...baseStyle, backgroundColor: "rgba(245, 158, 11, 0.1)", color: "#b45309" }}>
            <AlertCircle size={14} /> Medium
          </span>
        );
      default:
        return (
          <span style={{ ...baseStyle, backgroundColor: "rgba(16, 185, 129, 0.1)", color: "var(--success)" }}>
            <CheckCircle size={14} /> Low
          </span>
        );
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
      <div>
        <h2 style={{ fontSize: "1.875rem", fontWeight: "bold", color: "var(--gray-900)", marginBottom: "0.5rem" }}>Search Infrastructure</h2>
        <p style={{ color: "var(--gray-600)" }}>Find bridges and roads by name or ID</p>
      </div>

      <form onSubmit={handleSearch} className="card">
        <div style={{ display: "flex", gap: "0.75rem" }}>
          <div style={{ flex: 1, position: "relative" }}>
            <Search style={{ position: "absolute", left: "0.75rem", top: "0.75rem", color: "var(--gray-400)" }} size={20} />
            <input
              type="text"
              placeholder="Search by name or ID..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              style={{
                width: "100%",
                paddingLeft: "2.5rem",
                paddingRight: "1rem",
                paddingTop: "0.5rem",
                paddingBottom: "0.5rem",
                border: "1px solid var(--gray-300)",
                borderRadius: "var(--border-radius)",
                fontSize: "0.95rem"
              }}
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="btn-primary"
            style={{ opacity: loading ? 0.5 : 1 }}
          >
            {loading ? "Searching..." : "Search"}
          </button>
        </div>
      </form>

      {searched && (
        <div>
          {loading ? (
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
              <p style={{ color: "var(--gray-600)", marginTop: "1rem" }}>Searching...</p>
            </div>
          ) : results.length > 0 ? (
            <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
              <p style={{ fontSize: "0.875rem", color: "var(--gray-600)" }}>Found {results.length} result(s)</p>
              <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                {results.map((bridge) => (
                  <div
                    key={bridge.bridge_id}
                    onClick={() => onBridgeSelect(bridge.bridge_id)}
                    className="card"
                    style={{
                      cursor: "pointer",
                      transition: "all 0.2s ease"
                    }}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.boxShadow = "var(--shadow-md)";
                      e.currentTarget.style.borderColor = "var(--primary)";
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.boxShadow = "var(--shadow-sm)";
                      e.currentTarget.style.borderColor = "var(--gray-200)";
                    }}
                  >
                    <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", marginBottom: "1rem" }}>
                      <div>
                        <h3 style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)" }}>
                          {bridge.bridge_name}
                        </h3>
                        <p style={{ fontSize: "0.875rem", color: "var(--gray-500)" }}>ID: {bridge.bridge_id}</p>
                      </div>
                      {getUrgencyBadge(bridge.urgency_level)}
                    </div>

                    <div style={{
                      display: "grid",
                      gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
                      gap: "1rem"
                    }}>
                      <div>
                        <p style={{ fontSize: "0.75rem", color: "var(--gray-600)", marginBottom: "0.25rem" }}>Condition Index</p>
                        <p style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)" }}>
                          {bridge.condition_index.toFixed(1)}
                        </p>
                      </div>
                      <div>
                        <p style={{ fontSize: "0.75rem", color: "var(--gray-600)", marginBottom: "0.25rem" }}>Days Until Maintenance</p>
                        <p style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)" }}>
                          {bridge.days_until_maintenance}
                        </p>
                      </div>
                      <div>
                        <p style={{ fontSize: "0.75rem", color: "var(--gray-600)", marginBottom: "0.25rem" }}>Age (Years)</p>
                        <p style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)" }}>{bridge.age}</p>
                      </div>
                      <div>
                        <p style={{ fontSize: "0.75rem", color: "var(--gray-600)", marginBottom: "0.25rem" }}>Traffic Volume</p>
                        <p style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)" }}>
                          {(bridge.traffic_volume / 1000).toFixed(0)}K
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="card" style={{ textAlign: "center", paddingTop: "3rem", paddingBottom: "3rem" }}>
              <p style={{ color: "var(--gray-600)" }}>No results found for "{searchQuery}"</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
