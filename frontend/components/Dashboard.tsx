"use client";

import { useEffect, useState } from "react";
import { Activity, Database, Image, Zap } from "lucide-react";

interface DashboardProps {
  onBridgeSelect: (bridgeId: string) => void;
}

interface SystemStatus {
  total_assets: number;
  images_processed: number;
  vision_service_status: string;
  dataset_status: string;
}

export default function Dashboard({ onBridgeSelect }: DashboardProps) {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const response = await fetch("http://localhost:8000/system-status");
        const data = await response.json();
        setStatus(data);
      } catch (error) {
        console.error("Failed to fetch system status:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  const metrics = [
    {
      label: "Infrastructure Assets",
      value: status?.total_assets || 0,
      icon: Database,
      bgColor: "rgba(37, 99, 235, 0.05)",
      iconColor: "var(--primary)",
    },
    {
      label: "Images Processed",
      value: status?.images_processed || 0,
      icon: Image,
      bgColor: "rgba(16, 185, 129, 0.05)",
      iconColor: "var(--success)",
    },
    {
      label: "Vision Service",
      value: status?.vision_service_status || "Unknown",
      icon: Zap,
      bgColor: "rgba(245, 158, 11, 0.05)",
      iconColor: "var(--warning)",
    },
    {
      label: "Dataset Status",
      value: status?.dataset_status || "Unknown",
      icon: Activity,
      bgColor: "rgba(124, 58, 237, 0.05)",
      iconColor: "#7c3aed",
    },
  ];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
      <div>
        <h2 style={{ fontSize: "1.875rem", fontWeight: "bold", color: "var(--gray-900)", marginBottom: "0.5rem" }}>System Overview</h2>
        <p style={{ color: "var(--gray-600)" }}>Monitor infrastructure prediction system health and metrics</p>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))",
        gap: "1.5rem"
      }}>
        {metrics.map((metric, index) => {
          const Icon = metric.icon;
          return (
            <div
              key={index}
              className="card"
              style={{
                display: "flex",
                alignItems: "flex-start",
                justifyContent: "space-between"
              }}
            >
              <div>
                <p style={{ fontSize: "0.875rem", fontWeight: "500", color: "var(--gray-600)", marginBottom: "0.5rem" }}>{metric.label}</p>
                <p style={{ fontSize: "1.5rem", fontWeight: "bold", color: "var(--gray-900)" }}>{metric.value}</p>
              </div>
              <div style={{
                backgroundColor: metric.bgColor,
                padding: "0.75rem",
                borderRadius: "0.5rem",
                display: "flex",
                alignItems: "center",
                justifyContent: "center"
              }}>
                <Icon style={{ color: metric.iconColor, width: "1.5rem", height: "1.5rem" }} />
              </div>
            </div>
          );
        })}
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
        gap: "1.5rem"
      }}>
        <div className="card">
          <h3 style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)", marginBottom: "1rem" }}>Quick Actions</h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
            <button className="btn-primary" style={{ width: "100%", justifyContent: "flex-start" }}>
              Search Infrastructure
            </button>
            <button className="btn-secondary" style={{ width: "100%", justifyContent: "flex-start" }}>
              Upload Inspection Image
            </button>
            <button className="btn-secondary" style={{ width: "100%", justifyContent: "flex-start" }}>
              Find by Location
            </button>
          </div>
        </div>

        <div className="card">
          <h3 style={{ fontSize: "1.125rem", fontWeight: "600", color: "var(--gray-900)", marginBottom: "1rem" }}>System Information</h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "1rem", fontSize: "0.875rem" }}>
            <div style={{ display: "flex", justifyContent: "space-between" }}>
              <span style={{ color: "var(--gray-600)" }}>Platform</span>
              <span style={{ fontWeight: "500", color: "var(--gray-900)" }}>CivicAI v2.0</span>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between" }}>
              <span style={{ color: "var(--gray-600)" }}>Region</span>
              <span style={{ fontWeight: "500", color: "var(--gray-900)" }}>Tamil Nadu</span>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between" }}>
              <span style={{ color: "var(--gray-600)" }}>Last Updated</span>
              <span style={{ fontWeight: "500", color: "var(--gray-900)" }}>
                {new Date().toLocaleDateString()}
              </span>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between" }}>
              <span style={{ color: "var(--gray-600)" }}>Status</span>
              <span style={{ fontWeight: "500", color: "var(--success)" }}>Operational</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
