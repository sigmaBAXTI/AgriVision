# AgriVision Project Scope

## 1. Project Overview
**Name:** AgriVision
**Type:** AI-Powered Mobile Application
**Goal:** To assist farmers in increasing crop yield by providing early disease detection and actionable treatment advice through image analysis.

## 2. Problem Statement
Farmers face significant losses due to late or incorrect diagnosis of plant diseases. There is a need for a fast, accessible, and accurate tool to identify plant health issues directly in the field.

## 3. Core Functionality
- **Image Capture/Upload:** User takes a photo of a plant leaf or uploads from the gallery.
- **AI Analysis:** The image is processed by a Deep Learning model (CNN based) to detect diseases.
- **Diagnosis & Advice:** The app returns:
    - Crop Type
    - Disease Name (or "Healthy")
    - Treatment/Prevention Advice
    - Confidence Score

## 4. Target Crops (MVP)
The initial release will support the following 5 crops:
1. **Apple** (Olma)
2. **Potato** (Kartoshka)
3. **Tomato** (Pomidor)
4. **Cotton** (Paxta)
5. **Wheat** (Bug‘doy)

*Future updates may include additional crops.*

## 5. Technical Stack
- **Mobile App:** React Native (Android)
- **AI Model:** Python, TensorFlow (MobileNetV3 / EfficientNet), Quantized for mobile (TFLite) or served via API.
- **Backend:** FastAPI (Python)
- **Database:** PostgreSQL (User history, disease database)
- **Infrastructure:** Cloud deployment (AWS/GCP/Railway)

## 6. Target Audience
- Farmers
- Agronomists
- Home Gardeners
