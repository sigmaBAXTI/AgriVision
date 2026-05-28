"""
apple_disease_model.keras faylidagi quantization_config muammosini hal qilish uchun patch skript.
Bu skript modelni o'qib, config.json dan `quantization_config` ni olib tashlaydi va 
apple_disease_model_fixed.keras nomi bilan saqlaydi.
"""
import zipfile
import json
import os
import numpy as np

MODEL_PATH = r'C:\Users\user\Desktop\BMI\models\apple_disease_model.keras'
FIXED_PATH = r'C:\Users\user\Desktop\BMI\models\apple_disease_model_fixed.keras'


def remove_quantization_config(obj):
    """Rekursiv ravishda quantization_config ni olib tashlash"""
    if isinstance(obj, dict):
        obj.pop('quantization_config', None)
        for v in obj.values():
            remove_quantization_config(v)
    elif isinstance(obj, list):
        for item in obj:
            remove_quantization_config(item)
    return obj


# 1. .keras (ZIP) faylini o'qish
print("1. .keras fayli o'qilmoqda...")
with zipfile.ZipFile(MODEL_PATH, 'r') as zin:
    names = zin.namelist()
    print(f"   Ichidagi fayllar: {names}")
    cfg_raw = zin.read('config.json').decode('utf-8')

# 2. quantization_config ni olib tashlash
print("2. config.json patching...")
cfg = json.loads(cfg_raw)
cfg = remove_quantization_config(cfg)
cfg_str_fixed = json.dumps(cfg, ensure_ascii=False)
print(f"   Config uzunligi: {len(cfg_str_fixed)} belgi")

# 3. Yangi .keras fayli yozish
print(f"3. Yangi model yozilmoqda: {FIXED_PATH}")
with zipfile.ZipFile(MODEL_PATH, 'r') as zin:
    with zipfile.ZipFile(FIXED_PATH, 'w', compression=zipfile.ZIP_DEFLATED) as zout:
        for name in zin.namelist():
            if name == 'config.json':
                zout.writestr(name, cfg_str_fixed.encode('utf-8'))
                print(f"   ✅ config.json patched")
            else:
                zout.writestr(name, zin.read(name))
                print(f"   📄 {name} copied")

print(f"\n✅ Fixed model saqlandi: {FIXED_PATH}")

# 4. Test: yangi modelni yuklash
print("\n4. Fixed modelni test qilish...")
import keras

m = keras.models.load_model(FIXED_PATH, compile=False)
print(f"   ✅ Model yuklandi!")
print(f"   Input shape: {m.input_shape}")
print(f"   Output shape: {m.output_shape}")

# Dummy inference
target_h, target_w = m.input_shape[1], m.input_shape[2]
dummy = (np.random.rand(1, target_h, target_w, 3) * 255).astype('float32') / 255.0
preds = m.predict(dummy, verbose=0)[0]
classes = ["Healthy Apple", "Apple Multiple Diseases", "Cedar Apple Rust", "Apple Scab"]
print(f"   Test prediction: {dict(zip(classes, [f'{p:.4f}' for p in preds]))}")
print(f"   Predicted class: {classes[int(preds.argmax())]}")
print("\n🎉 Patch muvaffaqiyatli!")
