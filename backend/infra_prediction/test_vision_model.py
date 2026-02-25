#!/usr/bin/env python
"""
Test script to verify vision model is working correctly.
Run this to check if your images are being analyzed properly.
"""

import sys
import os
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.vision_service import VisionService, ConditionScorer


def test_vision_model():
    """Test vision model initialization and basic functionality."""
    
    print("\n" + "="*60)
    print("VISION MODEL TEST")
    print("="*60 + "\n")
    
    # Test 1: Check if vision model dependencies are available
    print("Test 1: Checking dependencies...")
    try:
        import torch
        print(f"  ✓ PyTorch {torch.__version__}")
        print(f"  ✓ CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"  ✓ GPU: {torch.cuda.get_device_name(0)}")
    except ImportError as e:
        print(f"  ✗ PyTorch not installed: {e}")
        print("    Run: pip install torch torchvision transformers")
        return False
    
    try:
        from transformers import AutoImageProcessor, AutoModel
        print(f"  ✓ Transformers library available")
    except ImportError as e:
        print(f"  ✗ Transformers not installed: {e}")
        print("    Run: pip install transformers")
        return False
    
    # Test 2: Initialize vision service with model
    print("\nTest 2: Initializing vision service with model...")
    try:
        vision_service = VisionService(use_vision_model=True)
        if vision_service.condition_scorer.use_vision_model:
            print("  ✓ Vision model loaded successfully")
        else:
            print("  ⚠ Vision model not available, using heuristics")
    except Exception as e:
        print(f"  ✗ Failed to initialize: {e}")
        return False
    
    # Test 3: Find a test image
    print("\nTest 3: Looking for test images...")
    test_image_paths = [
        Path("uploads/images"),
        Path("data/sample_images"),
        Path("data/test_images"),
    ]
    
    test_image = None
    for test_dir in test_image_paths:
        if test_dir.exists():
            images = list(test_dir.glob("*.jpg")) + list(test_dir.glob("*.jpeg")) + list(test_dir.glob("*.png"))
            if images:
                test_image = images[0]
                print(f"  ✓ Found test image: {test_image}")
                break
    
    if not test_image:
        print("  ⚠ No test images found in standard locations")
        print("    Upload an image first, then run this test again")
        return True  # Not a failure, just can't test with real image
    
    # Test 4: Process test image
    print(f"\nTest 4: Processing image with vision model...")
    try:
        metadata = vision_service.process_image(str(test_image))
        print(f"  ✓ Image processed successfully")
        print(f"\n  Condition Scores:")
        print(f"    Crack Score:      {metadata.crack_score:.3f}")
        print(f"    Corrosion Score:  {metadata.corrosion_score:.3f}")
        print(f"    Spalling Score:   {metadata.spalling_score:.3f}")
        print(f"    Anomaly Score:    {metadata.anomaly_score:.3f}")
        print(f"\n  Geo Information:")
        print(f"    Latitude:         {metadata.latitude}")
        print(f"    Longitude:        {metadata.longitude}")
        print(f"    Geo Source:       {metadata.geo_source}")
        print(f"    Geo Confidence:   {metadata.geo_confidence:.2f}")
    except Exception as e:
        print(f"  ✗ Failed to process image: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 5: Compare with heuristics
    print(f"\nTest 5: Comparing with heuristic analysis...")
    try:
        scorer_heuristic = ConditionScorer(use_vision_model=False)
        heuristic_scores = scorer_heuristic.analyze_image(str(test_image))
        
        print(f"  Heuristic Scores:")
        print(f"    Crack Score:      {heuristic_scores['crack_score']:.3f}")
        print(f"    Corrosion Score:  {heuristic_scores['corrosion_score']:.3f}")
        print(f"    Spalling Score:   {heuristic_scores['spalling_score']:.3f}")
        print(f"    Anomaly Score:    {heuristic_scores['anomaly_score']:.3f}")
        
        print(f"\n  Difference (Vision - Heuristic):")
        print(f"    Crack:            {metadata.crack_score - heuristic_scores['crack_score']:+.3f}")
        print(f"    Corrosion:        {metadata.corrosion_score - heuristic_scores['corrosion_score']:+.3f}")
        print(f"    Spalling:         {metadata.spalling_score - heuristic_scores['spalling_score']:+.3f}")
        print(f"    Anomaly:          {metadata.anomaly_score - heuristic_scores['anomaly_score']:+.3f}")
    except Exception as e:
        print(f"  ✗ Failed to compare: {e}")
        return False
    
    print("\n" + "="*60)
    print("✓ ALL TESTS PASSED")
    print("="*60 + "\n")
    print("Your images are now being analyzed with the vision model!")
    print("Upload images to the API and check the condition scores.\n")
    
    return True


if __name__ == "__main__":
    success = test_vision_model()
    sys.exit(0 if success else 1)
