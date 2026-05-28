
import os
import tensorflow as tf

model_path = r"C:\Users\user\Desktop\Universitet\4-kurs 1-Semestr\BMI\models\agri_tomato_potato_unknown_mnv2.keras"

try:
    model = tf.keras.models.load_model(model_path)
    print("Model loaded successfully.")
    
    # Print input shape
    print(f"Input Shape: {model.input_shape}")
    
    # Print output shape
    print(f"Output Shape: {model.output_shape}")
    
    # Try to find class names if they are saved in the model configuration (rare but possible)
    # Otherwise we just see the number of classes
    config = model.get_config()
    # print(config) 

except Exception as e:
    print(f"Error loading model: {e}")
