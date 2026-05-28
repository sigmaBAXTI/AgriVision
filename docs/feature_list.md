# AgriVision Feature List (MVP)

## 1. User Interface (UI/UX)
- **Splash Screen:** AgriVision branding.
- **Home Screen:**
    - "Take Photo" button (Camera integration).
    - "Upload Photo" button (Gallery integration).
    - Recent history snippet.
- **Result Screen:**
    - Displayed Image.
    - Detected Crop & Disease.
    - **Confidence Score** (e.g., 98% confident).
    - **Advice Section:** Tips for cure and prevention.
- **History Screen:** List of past scans with dates and results.
- **Settings:** Language selection (Uzbek/English), App info.

## 2. Functional Requirements
### AI Engine
- **Input:** Image (JPG/PNG).
- **Process:**
    - Resize/Normalize image.
    - Inference via TFLite (On-device) OR API Call.
- **Output:** Class ID -> Mapped to Disease Name & Advice.

### Backend (API)
- `POST /predict`: Receives image, returns JSON result.
- `GET /history`: Returns user's past scans.

## 3. Non-Functional Requirements
- **Accuracy:** > 85% for supported crops.
- **Speed:** Analysis should take < 3 seconds.
- **Offline Mode:** (Optional for MVP, strictly online for Phase 1 API approach).
