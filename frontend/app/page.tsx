"use client";

import { useState } from "react";
import Navigation from "@/components/Navigation";
import Dashboard from "@/components/Dashboard";
import BridgeSearch from "@/components/BridgeSearch";
import ImageUpload from "@/components/ImageUpload";
import CoordinateLookup from "@/components/CoordinateLookup";
import BridgeAnalysis from "@/components/BridgeAnalysis";

type TabType = "dashboard" | "search" | "upload" | "coordinates" | "analysis";

export default function Home() {
  const [activeTab, setActiveTab] = useState<TabType>("dashboard");
  const [selectedBridgeId, setSelectedBridgeId] = useState<string | null>(null);

  const handleBridgeSelect = (bridgeId: string) => {
    setSelectedBridgeId(bridgeId);
    setActiveTab("analysis");
  };

  return (
    <div style={{ minHeight: "100vh", backgroundColor: "var(--gray-50)" }}>
      <Navigation activeTab={activeTab} onTabChange={setActiveTab} />
      
      <main style={{ maxWidth: "80rem", margin: "0 auto", padding: "2rem 1.5rem" }}>
        <div style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
          {activeTab === "dashboard" && <Dashboard onBridgeSelect={handleBridgeSelect} />}
          {activeTab === "search" && <BridgeSearch onBridgeSelect={handleBridgeSelect} />}
          {activeTab === "upload" && <ImageUpload />}
          {activeTab === "coordinates" && <CoordinateLookup onBridgeSelect={handleBridgeSelect} />}
          {activeTab === "analysis" && selectedBridgeId && <BridgeAnalysis bridgeId={selectedBridgeId} />}
        </div>
      </main>
    </div>
  );
}
