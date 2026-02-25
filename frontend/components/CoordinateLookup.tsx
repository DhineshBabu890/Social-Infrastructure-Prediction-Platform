"use client";

import { useState } from "react";
import { MapPin, Navigation, AlertCircle } from "lucide-react";

interface Bridge {
  bridge_id: string;
  bridge_name: string;
  distance: number;
  condition_index: number;
  urgency_level: string;
}

interface CoordinateLookupProps {
  onBridgeSelect: (bridgeId: string) => void;
}

export default function CoordinateLookup({ onBridgeSelect }: CoordinateLookupProps) {
  const [latitude, setLatitude] = useState("");
  const [longitude, setLongitude] = useState("");
  const [radius, setRadius] = useState("5");
  const [results, setResults] = useState<Bridge[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!latitude || !longitude) {
      setError("Please enter both latitude and longitude");
      return;
    }

    setLoading(true);
    setError(null);
    setSearched(true);

    try {
      const response = await fetch("http://localhost:8000/lookup-by-coordinates", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          latitude: parseFloat(latitude),
          longitude: parseFloat(longitude),
          radius_km: parseFloat(radius),
        }),
      });
      const data = await response.json();
      setResults(data.nearby_bridges || []);
    } catch (err) {
      setError("Search failed. Please try again.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCurrentLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setLatitude(position.coords.latitude.toString());
          setLongitude(position.coords.longitude.toString());
        },
        () => setError("Unable to get your location")
      );
    } else {
      setError("Geolocation is not supported by your browser");
    }
  };

  const getUrgencyColor = (urgency: string) => {
    switch (urgency?.toLowerCase()) {
      case "critical":
        return "var(--danger)";
      case "high":
        return "var(--warning)";
      case "medium":
        return "#eab308";
      default:
        return "var(--success)";
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
      <div>
        <h2 style={{ fontSize: "1.875rem", fontWeight: "bold", color: "var(--gray-900)", marginBottom: "0.5rem" }}>Find by Location</h2>
        <p style={{ color: "var(--gray-600)" }}>Discover infrastructure near specific coordinates</p>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
        gap: "1.5rem"
      }}>
        <div className="card">
          <form onSubmit={handleSearch} style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
            <div>
              <label style={{ display: "block", fontSize: "0.875rem", fontWeight: "500", color: "var(--gray-900)", marginBottom: "0.5rem" }}>
                Latitude
              </label>
              <input
                type="number"
                step="0.0001"
                value={latitude}
                onChange={(e) => setLatitude(e.target.value)}
                placeholder="e.g., 13.0827"
                style={{ width: "100%" }}
              />
            </div>

            <div>
              <label style={{ display: "block", fontSize: "0.875rem", fontWeight: "500", color: "var(--gray-900)", marginBottom: "0.5rem" }}>
                Longitude
              </label>
              <input
                type="number"
                step="0.0001"
                value={longitude}
                onChange={(e) => setLongitude(e.target.value)}
                placeholder="e.g., 80.2707"
                style={{ width: "100%" }}
              />
            </div>

            <div>
              <label style={{ display: "block", fontSize: "0.875rem", fontWeight: "500", color: "var(--gray-900)", marginBottom: "0.5rem" }}>
                Search Radius (km)
              </label>
              <input
                type="number"
                min="1"
                max="50"
                value={radius}
                onChange={(e) => setRadius(e.target.value)}
                style={{ width: "100%" }}
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="btn-primary"
              style={{ width: "100%", opacity: loading ? 0.5 : 1 }}
            >
              {loading ? "Searching..." : "Search"}
            </button>

            <button
              type="button"
              onClick={handleCurrentLocation}
              className="btn-secondary"
              style={{ width: "100%", display: "flex", alignItems: "center", justifyContent: "center", gap: "0.5rem" }}
            >
              <Navigation size={18} />
              Use Current Location
            </button>

            {error && (
              <div style={{ display: "flex", gap: "0.5rem", padding: "0.75rem", backgroundColor: "rgba(239, 68, 68, 0.05)", border: "1px solid var(--danger)", borderRadius: "var(--border-radius)" }}>
                <AlertCircle style={{ color: "var(--danger)", flexShrink: 0 }} size={18} />
                <p style={{ color: "var(--danger)", fontSize: "0.875rem" }}>{error}</p>
              </div>
            )}
          </form>
        </div>

        <div style={{ gridColumn: "span 2" }}>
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
                  <p style={{ color: "var(--gray-600)", marginTop: "1rem" }}>Searching nearby infrastructure...</p>
                </div>
              ) : results.length > 0 ? (
                <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                  <p style={{ fontSize: "0.875rem", color: "var(--gray-600)" }}>Found {results.length} infrastructure(s)</p>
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
                        <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", marginBottom: "0.75rem" }}>
                          <div>
                            <h3 style={{ fontWeight: "600", color: "var(--gray-900)" }}>{bridge.bridge_name}</h3>
                            <p style={{ fontSize: "0.875rem", color: "var(--gray-500)" }}>ID: {bridge.bridge_id}</p>
                          </div>
                          <span style={{ fontSize: "0.875rem", fontWeight: "500", color: getUrgencyColor(bridge.urgency_level) }}>
                            {bridge.urgency_level}
                          </span>
                        </div>

                        <div style={{
                          display: "grid",
                          gridTemplateColumns: "repeat(3, 1fr)",
                          gap: "1rem"
                        }}>
                          <div>
                            <p style={{ fontSize: "0.75rem", color: "var(--gray-600)", marginBottom: "0.25rem" }}>Distance</p>
                            <p style={{ fontWeight: "600", color: "var(--gray-900)" }}>
                              {bridge.distance.toFixed(2)} km
                            </p>
                          </div>
                          <div>
                            <p style={{ fontSize: "0.75rem", color: "var(--gray-600)", marginBottom: "0.25rem" }}>Condition</p>
                            <p style={{ fontWeight: "600", color: "var(--gray-900)" }}>
                              {bridge.condition_index.toFixed(1)}
                            </p>
                          </div>
                          <div>
                            <p style={{ fontSize: "0.75rem", color: "var(--gray-600)", marginBottom: "0.25rem" }}>Status</p>
                            <p style={{ fontWeight: "600", color: "var(--gray-900)" }}>Active</p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="card" style={{ textAlign: "center", paddingTop: "3rem", paddingBottom: "3rem" }}>
                  <MapPin style={{ margin: "0 auto", color: "var(--gray-400)", marginBottom: "0.75rem" }} size={32} />
                  <p style={{ color: "var(--gray-600)" }}>No infrastructure found within {radius}km</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
