from ultralytics import YOLO
import sys
import os

# Add backend to path to import if needed, though not needed for just loading model
sys.path.append(os.path.dirname(__file__))

model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'best (1).pt')
print(f"Loading model from: {model_path}")

try:
    model = YOLO(model_path)
    print("Class names:")
    print(model.names)
except Exception as e:
    print(f"Error loading model: {e}")
