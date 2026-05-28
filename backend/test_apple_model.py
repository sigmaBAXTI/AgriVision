"""
Test script for apple disease detection model
Tests loading the Keras model and making predictions
"""
import os
import sys

# Add backend to path
backend_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_path)

from services.apple_disease_service import (
    load_apple_model,
    predict_disease,
    get_disease_info,
    get_model_info
)
from PIL import Image
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_model_loading():
    """Test loading the apple disease model"""
    logger.info("=" * 60)
    logger.info("TEST 1: Loading Apple Disease Model")
    logger.info("=" * 60)
    
    model = load_apple_model()
    if model is not None:
        logger.info("✅ Model loaded successfully!")
        logger.info(f"   Input shape: {model.input_shape}")
        logger.info(f"   Output shape: {model.output_shape}")
        return True
    else:
        logger.error("❌ Failed to load model")
        return False


def test_model_info():
    """Test getting model information"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: Getting Model Information")
    logger.info("=" * 60)
    
    info = get_model_info()
    logger.info("Model Information:")
    logger.info(f"  Model path: {info['model_path']}")
    logger.info(f"  Model loaded: {info['model_loaded']}")
    logger.info(f"  Classes: {info['classes']}")
    return True


def test_prediction_with_sample():
    """Test prediction with sample image"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 3: Testing Prediction with Sample Image")
    logger.info("=" * 60)
    
    sample_image_path = os.path.join(os.path.dirname(__file__), "sample_leaf.jpg")
    
    if not os.path.exists(sample_image_path):
        logger.warning(f"Sample image not found at {sample_image_path}")
        logger.info("Creating a test image (128x128 green square)...")
        
        # Create a simple test image
        test_image = Image.new('RGB', (224, 224), color=(34, 139, 34))
        test_image.save(sample_image_path)
        logger.info(f"✓ Test image created at {sample_image_path}")
    
    try:
        with open(sample_image_path, 'rb') as f:
            image_bytes = f.read()
        
        logger.info(f"Testing prediction with {os.path.basename(sample_image_path)}...")
        result = predict_disease(image_bytes)
        
        if result:
            logger.info("✅ Prediction successful!")
            logger.info(f"   Disease: {result['disease_name']}")
            logger.info(f"   Confidence: {result['confidence']:.2%}")
            logger.info(f"   Class ID: {result['class_id']}")
            
            # Get disease info
            disease_info = get_disease_info(result['disease_name'])
            logger.info(f"\nDisease Information:")
            logger.info(f"   Crop: {disease_info.get('crop', 'Unknown')}")
            logger.info(f"   Disease: {disease_info.get('disease', 'Unknown')}")
            logger.info(f"   Advice: {disease_info.get('advice', 'N/A')}")
            
            return True
        else:
            logger.error("❌ Prediction failed")
            return False
    
    except Exception as e:
        logger.error(f"❌ Error during prediction test: {e}")
        return False


def main():
    """Run all tests"""
    logger.info("\n" + "=" * 60)
    logger.info("APPLE DISEASE DETECTION - TEST SUITE")
    logger.info("=" * 60 + "\n")
    
    tests = [
        ("Model Loading", test_model_loading),
        ("Model Info", test_model_info),
        ("Prediction", test_prediction_with_sample),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            logger.error(f"❌ Test '{test_name}' crashed: {e}")
            import traceback
            traceback.print_exc()
            results[test_name] = False
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{status}: {test_name}")
    
    total = len(results)
    passed = sum(1 for p in results.values() if p)
    logger.info(f"\nTotal: {passed}/{total} tests passed")
    logger.info("=" * 60 + "\n")
    
    return all(results.values())


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
