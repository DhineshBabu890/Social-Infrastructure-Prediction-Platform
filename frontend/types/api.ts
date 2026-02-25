// Multi-Modal API Types

export interface ImageMetadata {
    latitude: number | null;
    longitude: number | null;
    timestamp: string | null;
    geo_source: string;
    geo_confidence: number;
    crack_score: number;
    corrosion_score: number;
    spalling_score: number;
    anomaly_score: number;
}

export interface ImageUploadResponse {
    success: boolean;
    asset_id: string | null;
    image_metadata: ImageMetadata;
    dataset_updates: Record<string, any>;
    message: string;
    file_path: string;
}

export interface MultiModalPredictionRequest {
    bridge_id: string;
    image_features?: {
        crack_score: number;
        corrosion_score: number;
        spalling_score: number;
        anomaly_score: number;
    };
}

export interface MultiModalPredictionResponse {
    bridge_id: string;
    days_until_maintenance: number;
    lower_bound: number;
    upper_bound: number;
    risk_trend: string;
    urgency_level: string;
    confidence_score: number;
    image_condition_score: number | null;
    risk_factors: Record<string, number>;
}

export interface RetrainingStatusResponse {
    status: string;
    assets_retrained: string[];
    dataset_updates: Record<string, any>;
    cycle_duration_seconds: number;
    errors: string[];
}

export interface SystemStatusResponse {
    timestamp: string;
    dataset: {
        loaded: boolean;
        size: number;
        path: string;
    };
    image_processing: {
        upload_directory: string;
        images_uploaded: number;
    };
    retraining: Record<string, any>;
    services: {
        vision_service: string;
        dataset_updater: string;
        retraining_orchestrator: string;
    };
}

// Legacy types (kept for backward compatibility)
export interface InfrastructureSearchResult {
    id: string;
    name: string;
    location: string;
    type: string;
    Bridge_ID?: string;
    District?: string;
    Bridge_Type?: string;
}

export interface InfrastructureSearchResponse {
    total: number;
    infrastructure_type: string;
    results: InfrastructureSearchResult[];
}

export interface RiskFactor {
    factor: string;
    impact: number;
}

export interface InfrastructureDetails {
    location: string;
    construction_year: number;
    bridge_type: string;
    material_type: string;
    current_condition_index: number;
    annual_traffic_volume: number;
    average_daily_traffic: number;
    days_since_last_maintenance: number;
    last_inspection_date: string;
    structural_issues: string;
    surface_condition: number;
    load_capacity_remaining: number;
    maintenance_history: string;
}

export interface SimplePredictionResult {
    bridge_name: string;
    bridge_id: string;
    infrastructure_type: string;
    days_until_maintenance: number;
    urgency_level: "CRITICAL" | "HIGH_PRIORITY" | "MEDIUM_PRIORITY" | "LOW_PRIORITY";
    confidence: number;
    top_risk_factors: RiskFactor[];
    recommendations: string[];
    prediction_timestamp: string;
    model_version: string;
    infrastructure_details: InfrastructureDetails;
}

export interface HealthResponse {
    status: string;
    timestamp: string;
    version: string;
    model_loaded: boolean;
    total_predictions: number;
}
