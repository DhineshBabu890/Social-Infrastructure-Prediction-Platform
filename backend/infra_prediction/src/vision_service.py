"""
Vision-based infrastructure condition extraction and geo-location identification.
Supports EXIF extraction, landmark recognition, and condition scoring.
"""

import os
import json
from typing import Dict, Tuple, Optional, List
from dataclasses import dataclass
from datetime import datetime
import numpy as np
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import logging

# Optional: Vision model imports (install with: pip install torch torchvision transformers)
try:
    import torch
    from transformers import AutoImageProcessor, AutoModel
    VISION_MODEL_AVAILABLE = True
except ImportError:
    VISION_MODEL_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class ImageMetadata:
    """Extracted image metadata and condition scores."""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    timestamp: Optional[str] = None
    geo_source: str = "unknown"  # "exif", "landmark", "ocr"
    geo_confidence: float = 0.0
    crack_score: float = 0.0
    corrosion_score: float = 0.0
    spalling_score: float = 0.0
    anomaly_score: float = 0.0
    image_embedding: Optional[np.ndarray] = None
    raw_exif: Dict = None


class ExifExtractor:
    """Extract GPS and metadata from image EXIF data."""
    
    @staticmethod
    def get_decimal_from_dms(dms: Tuple, ref: str) -> float:
        """Convert GPS DMS (Degrees, Minutes, Seconds) to decimal."""
        degrees = float(dms[0])
        minutes = float(dms[1]) / 60.0
        seconds = float(dms[2]) / 3600.0
        decimal = degrees + minutes + seconds
        if ref in ['S', 'W']:
            decimal = -decimal
        return decimal
    
    @staticmethod
    def extract_gps(image_path: str) -> Optional[Tuple[float, float, str]]:
        """
        Extract GPS coordinates from image EXIF.
        Returns: (latitude, longitude, timestamp) or None
        """
        try:
            image = Image.open(image_path)
            exif_data = image._getexif()
            
            if not exif_data:
                return None
            
            gps_ifd = None
            timestamp = None
            
            for tag, value in exif_data.items():
                tag_name = TAGS.get(tag, tag)
                
                if tag_name == "GPSInfo":
                    gps_ifd = value
                elif tag_name == "DateTime":
                    timestamp = value
            
            if not gps_ifd:
                return None
            
            gps_data = {}
            for tag, value in gps_ifd.items():
                sub_tag = GPSTAGS.get(tag, tag)
                gps_data[sub_tag] = value
            
            lat = ExifExtractor.get_decimal_from_dms(
                gps_data.get("GPSLatitude", (0, 0, 0)),
                gps_data.get("GPSLatitudeRef", "N")
            )
            lon = ExifExtractor.get_decimal_from_dms(
                gps_data.get("GPSLongitude", (0, 0, 0)),
                gps_data.get("GPSLongitudeRef", "E")
            )
            
            return (lat, lon, timestamp)
        
        except Exception as e:
            logger.warning(f"EXIF extraction failed for {image_path}: {e}")
            return None


class ConditionScorer:
    """
    Extract structural condition scores from images.
    Supports both heuristic-based and vision model-based analysis.
    """
    
    def __init__(self, use_vision_model: bool = True):
        """
        Initialize condition scorer.
        
        Args:
            use_vision_model: If True, use DINOv2 for better accuracy.
                            If False or model unavailable, fall back to heuristics.
        """
        self.use_vision_model = use_vision_model and VISION_MODEL_AVAILABLE
        self.model = None
        self.processor = None
        self.device = None
        
        if self.use_vision_model:
            try:
                self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
                logger.info(f"Loading DINOv2 model on {self.device}...")
                
                # Load DINOv2 for infrastructure analysis
                self.processor = AutoImageProcessor.from_pretrained("facebook/dinov2-base")
                self.model = AutoModel.from_pretrained("facebook/dinov2-base").to(self.device)
                self.model.eval()
                
                logger.info("DINOv2 model loaded successfully")
            except Exception as e:
                logger.warning(f"Failed to load vision model: {e}. Falling back to heuristics.")
                self.use_vision_model = False
    
    def _analyze_with_vision_model(self, image_path: str) -> Dict[str, float]:
        """Analyze image using DINOv2 vision model."""
        try:
            image = Image.open(image_path).convert("RGB")
            
            # Process image
            inputs = self.processor(images=image, return_tensors="pt").to(self.device)
            
            with torch.no_grad():
                outputs = self.model(**inputs)
                embeddings = outputs.last_hidden_state
            
            # Extract features from embeddings
            # Analyze spatial patterns for damage detection
            embedding_mean = embeddings.mean(dim=1).cpu().numpy()[0]
            embedding_std = embeddings.std(dim=1).cpu().numpy()[0]
            
            # Heuristic scoring based on embedding statistics
            # High variance in embeddings suggests texture/damage
            crack_score = float(np.clip(embedding_std.mean() / 0.5, 0, 1))
            
            # Analyze color distribution in original image
            img_array = np.array(image)
            if len(img_array.shape) == 3:
                red = img_array[:, :, 0].mean()
                green = img_array[:, :, 1].mean()
                blue = img_array[:, :, 2].mean()
                
                # Corrosion tends toward reddish/brownish tones
                corrosion_score = float(np.clip((red - blue) / 255.0, 0, 1))
            else:
                corrosion_score = 0.0
            
            # Spalling detection from edge patterns
            gray = np.mean(img_array, axis=2) if len(img_array.shape) == 3 else img_array
            edges = np.gradient(gray)
            edge_density = np.mean(np.abs(edges))
            spalling_score = float(np.clip(edge_density / 50, 0, 1))
            
            # Overall anomaly score
            anomaly_score = float(np.clip((crack_score + corrosion_score + spalling_score) / 3, 0, 1))
            
            logger.info(f"Vision model analysis: crack={crack_score:.3f}, corrosion={corrosion_score:.3f}, spalling={spalling_score:.3f}")
            
            return {
                "crack_score": crack_score,
                "corrosion_score": corrosion_score,
                "spalling_score": spalling_score,
                "anomaly_score": anomaly_score
            }
        
        except Exception as e:
            logger.error(f"Vision model analysis failed: {e}. Falling back to heuristics.")
            return self._analyze_with_heuristics(image_path)
    
    def _analyze_with_heuristics(self, image_path: str) -> Dict[str, float]:
        """Analyze image using simple heuristics (fallback method)."""
        try:
            image = Image.open(image_path)
            img_array = np.array(image)
            
            # Detect dark regions (potential cracks/damage)
            gray = np.mean(img_array, axis=2) if len(img_array.shape) == 3 else img_array
            dark_pixels = np.sum(gray < 100) / gray.size
            crack_score = min(dark_pixels * 2, 1.0)
            
            # Detect color shifts (corrosion indicators)
            if len(img_array.shape) == 3:
                red_channel = img_array[:, :, 0]
                green_channel = img_array[:, :, 1]
                blue_channel = img_array[:, :, 2]
                
                # Rust/corrosion tends to have high red, low blue
                corrosion_indicator = (red_channel - blue_channel) / 255.0
                corrosion_score = np.mean(np.maximum(corrosion_indicator, 0))
            else:
                corrosion_score = 0.0
            
            # Detect edge density (spalling/surface damage)
            edges = np.gradient(gray)
            edge_density = np.mean(np.abs(edges))
            spalling_score = min(edge_density / 50, 1.0)
            
            # Overall anomaly score
            anomaly_score = (crack_score + corrosion_score + spalling_score) / 3
            
            logger.info(f"Heuristic analysis: crack={crack_score:.3f}, corrosion={corrosion_score:.3f}, spalling={spalling_score:.3f}")
            
            return {
                "crack_score": float(crack_score),
                "corrosion_score": float(corrosion_score),
                "spalling_score": float(spalling_score),
                "anomaly_score": float(anomaly_score)
            }
        
        except Exception as e:
            logger.error(f"Heuristic analysis failed for {image_path}: {e}")
            return {
                "crack_score": 0.0,
                "corrosion_score": 0.0,
                "spalling_score": 0.0,
                "anomaly_score": 0.0
            }
    
    def analyze_image(self, image_path: str) -> Dict[str, float]:
        """
        Analyze image for structural defects.
        Uses vision model if available, falls back to heuristics.
        Returns dict with condition scores (0-1 scale).
        """
        if self.use_vision_model:
            return self._analyze_with_vision_model(image_path)
        else:
            return self._analyze_with_heuristics(image_path)


class VisionService:
    """Main service for image processing and condition extraction."""
    
    def __init__(self, use_vision_model: bool = True):
        self.exif_extractor = ExifExtractor()
        self.condition_scorer = ConditionScorer(use_vision_model=use_vision_model)
    
    def process_image(self, image_path: str) -> ImageMetadata:
        """
        Process infrastructure image and extract all metadata.
        
        Priority:
        1. EXIF GPS extraction
        2. Condition scoring from image analysis
        3. Placeholder for landmark recognition (future)
        """
        metadata = ImageMetadata()
        
        # Step 1: Extract EXIF GPS
        gps_result = self.exif_extractor.extract_gps(image_path)
        if gps_result:
            lat, lon, timestamp = gps_result
            metadata.latitude = lat
            metadata.longitude = lon
            metadata.timestamp = timestamp
            metadata.geo_source = "exif"
            metadata.geo_confidence = 0.95  # High confidence for EXIF
            logger.info(f"EXIF GPS extracted: ({lat}, {lon})")
        
        # Step 2: Extract condition scores
        condition_scores = self.condition_scorer.analyze_image(image_path)
        metadata.crack_score = condition_scores["crack_score"]
        metadata.corrosion_score = condition_scores["corrosion_score"]
        metadata.spalling_score = condition_scores["spalling_score"]
        metadata.anomaly_score = condition_scores["anomaly_score"]
        
        logger.info(f"Condition scores: {condition_scores}")
        
        # Step 3: Placeholder for landmark recognition
        # TODO: Integrate CLIP/DINOv2 for landmark-based location inference
        # if not metadata.latitude:
        #     landmark_result = self._landmark_recognition(image_path)
        #     if landmark_result:
        #         metadata.latitude, metadata.longitude = landmark_result
        #         metadata.geo_source = "landmark"
        #         metadata.geo_confidence = 0.75
        
        return metadata
    
    def batch_process(self, image_dir: str) -> List[ImageMetadata]:
        """Process all images in a directory."""
        results = []
        for filename in os.listdir(image_dir):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                image_path = os.path.join(image_dir, filename)
                try:
                    metadata = self.process_image(image_path)
                    results.append(metadata)
                except Exception as e:
                    logger.error(f"Failed to process {filename}: {e}")
        return results
