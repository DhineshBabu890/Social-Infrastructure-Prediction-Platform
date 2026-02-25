"use client";

import { BarChart3, Search, Upload, MapPin, FileText } from "lucide-react";

interface NavigationProps {
  activeTab: "dashboard" | "search" | "upload" | "coordinates" | "analysis";
  onTabChange: (tab: "dashboard" | "search" | "upload" | "coordinates" | "analysis") => void;
}

export default function Navigation({ activeTab, onTabChange }: NavigationProps) {
  const tabs = [
    { id: "dashboard", label: "Dashboard", icon: BarChart3 },
    { id: "search", label: "Search", icon: Search },
    { id: "upload", label: "Upload", icon: Upload },
    { id: "coordinates", label: "Location", icon: MapPin },
    { id: "analysis", label: "Analysis", icon: FileText },
  ];

  return (
    <nav style={{
      borderBottom: "1px solid var(--gray-200)",
      backgroundColor: "white",
      position: "sticky",
      top: 0,
      zIndex: 50
    }}>
      <div style={{ maxWidth: "80rem", margin: "0 auto", padding: "0 1.5rem" }}>
        <div style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          height: "4rem"
        }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
            <div style={{
              width: "2rem",
              height: "2rem",
              backgroundColor: "var(--primary)",
              borderRadius: "0.5rem",
              display: "flex",
              alignItems: "center",
              justifyContent: "center"
            }}>
              <span style={{ color: "white", fontWeight: "bold", fontSize: "0.875rem" }}>CI</span>
            </div>
            <h1 style={{ fontSize: "1.25rem", fontWeight: "600", color: "var(--gray-900)" }}>CivicAI</h1>
          </div>

          <div style={{ display: "flex", gap: "0.25rem" }}>
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => onTabChange(tab.id as any)}
                  style={{
                    padding: "0.5rem 1rem",
                    borderRadius: "0.5rem",
                    fontWeight: "500",
                    fontSize: "0.875rem",
                    transition: "all 0.2s ease",
                    display: "flex",
                    alignItems: "center",
                    gap: "0.5rem",
                    border: "none",
                    backgroundColor: isActive ? "rgba(37, 99, 235, 0.1)" : "transparent",
                    color: isActive ? "var(--primary)" : "var(--gray-600)",
                    cursor: "pointer"
                  }}
                  onMouseEnter={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.color = "var(--gray-900)";
                      e.currentTarget.style.backgroundColor = "var(--gray-50)";
                    }
                  }}
                  onMouseLeave={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.color = "var(--gray-600)";
                      e.currentTarget.style.backgroundColor = "transparent";
                    }
                  }}
                >
                  <Icon size={18} />
                  <span style={{ display: "none" }} className="sm:inline">{tab.label}</span>
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </nav>
  );
}
