from transformers import AutoModelForImageClassification, AutoFeatureExtractor
import traceback

model_name = "Abuzaid01/plant-disease-classifier"

try:
    print(f"Testing loading: {model_name}")
    model = AutoModelForImageClassification.from_pretrained(model_name)
    feature_extractor = AutoFeatureExtractor.from_pretrained(model_name)
    print("Success!")
except Exception as e:
    print("Failed")
    traceback.print_exc()
