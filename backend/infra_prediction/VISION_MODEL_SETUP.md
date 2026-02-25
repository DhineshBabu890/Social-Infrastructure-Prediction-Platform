# Vision Model Setup Guide

## Problem
Your images are being analyzed using **simple heuristics** (dark pixels, color shifts) instead of a real vision model. This means the condition scores aren't accurately detecting infrastructure damage.

## Solution
We've integrated **DINOv2** (Meta's self-supervised vision model) for accurate infrastructure damage detection.

## Installation

### Step 1: Install Dependencies
```bash
cd backend/infra_prediction
pip install -r requirements.txt
```

This installs:
- `torch` - Deep learning framework
- `torchvision` - Computer vision utilities
- `transformers` - Pre-trained models (including DINOv2)

### Step 2: Verify Installation
```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}')"
```

If CUDA is available, the model will run on GPU (much faster). Otherwise, it uses CPU.

## How It Works

### Before (Heuristic-based)
```
Image → Dark pixels? → Crack score
      → Red-blue difference? → Corrosion score
      → Edge density? → Spalling score
```
**Problem**: Doesn't understand what it's looking at. Any dark area = crack.

### After (Vision Model-based)
```
Image → DINOv2 encoder → Rich embeddings → Damage patterns
      → Texture analysis → Corrosion detection
      → Edge patterns → Spalling detection
```
**Benefit**: Understands infrastructure-specific damage patterns.

## Usage

The vision service automatically uses the model if available:

```python
from src.vision_service import VisionService

# Initialize with vision model (default)
vision_service = VisionService(use_vision_model=True)

# Process image
metadata = vision_service.process_image("path/to/image.jpg")

print(f"Crack score: {metadata.crack_score}")
print(f"Corrosion score: {metadata.corrosion_score}")
print(f"Spalling score: {metadata.spalling_score}")
print(f"Anomaly score: {metadata.anomaly_score}")
```

### Fallback to Heuristics
If the vision model fails to load or you want to use heuristics:

```python
# Use heuristics only
vision_service = VisionService(use_vision_model=False)
```

## API Integration

The FastAPI app automatically uses the vision model:

```bash
# Start the API
python -m uvicorn api.app_multimodal:app --reload
```

When you upload an image:
```bash
curl -X POST "http://localhost:8000/upload-image" \
  -F "file=@bridge_image.jpg"
```

The response will include condition scores from the vision model:
```json
{
  "image_metadata": {
    "crack_score": 0.45,
    "corrosion_score": 0.32,
    "spalling_score": 0.18,
    "anomaly_score": 0.32
  }
}
```

## Performance Notes

### First Run
- **First time**: Model downloads (~350MB) and caches locally
- **Time**: 30-60 seconds per image (CPU) or 5-10 seconds (GPU)

### Subsequent Runs
- **Time**: 5-10 seconds per image (CPU) or 1-2 seconds (GPU)
- Model is cached, no re-download needed

### GPU Acceleration
If you have NVIDIA GPU:
```bash
# Install CUDA support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

This makes inference 5-10x faster.

## Troubleshooting

### Model fails to load
```
WARNING: Failed to load vision model: ... Falling back to heuristics.
```

**Solution**: Check internet connection (model downloads from Hugging Face). The system will automatically fall back to heuristics.

### Out of memory error
```
RuntimeError: CUDA out of memory
```

**Solution**: Use CPU instead:
```python
vision_service = VisionService(use_vision_model=False)
```

Or reduce batch size in API.

### Slow inference
If processing is slow:
1. Check if GPU is available: `torch.cuda.is_available()`
2. Install CUDA support for GPU acceleration
3. Use heuristics for real-time requirements

## Next Steps

### Option 1: Fine-tune on Your Data
If you have labeled infrastructure images, fine-tune DINOv2 for better accuracy:

```python
from src.vision_service import ConditionScorer
# Custom fine-tuning code here
```

### Option 2: Use Specialized Models
For specific damage types:
- **YOLOv8**: Crack detection
- **SAM**: Precise damage segmentation
- **Custom CNN**: Domain-specific training

### Option 3: Ensemble Approach
Combine multiple models for robustness:
```python
# Use both DINOv2 and heuristics, average scores
```

## References

- [DINOv2 Paper](https://arxiv.org/abs/2304.07193)
- [Hugging Face Model Card](https://huggingface.co/facebook/dinov2-base)
- [PyTorch Documentation](https://pytorch.org/docs/stable/index.html)
