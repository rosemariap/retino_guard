# Diabetic Retinopathy Detector

This project is a complete React + Python OpenCV application for detecting Diabetic Retinopathy (DR) lesions in retinal fundus images.

## Folder Structure

- `backend/`
  - `app.py` — FastAPI backend with OpenCV image processing
  - `requirements.txt` — Python dependencies
- `frontend/`
  - `package.json` — React application dependencies and scripts
  - `vite.config.js` — Vite configuration for React
  - `index.html` — React root HTML file
  - `src/`
    - `main.jsx` — React entry point
    - `App.jsx` — main application container
    - `LoginPage.jsx` — login form component
    - `Dashboard.jsx` — upload and analysis dashboard
    - `UploadImage.jsx` — image upload preview component
    - `ResultViewer.jsx` — analyzed result display component
    - `api.js` — Axios API client
    - `styles.css` — UI styling

## Installation

### Backend

1. Open a terminal in `cgcg/backend`
2. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

3. Install requirements:

```powershell
pip install -r requirements.txt
```

4. Run the backend:

```powershell
python app.py
```

The backend will start on `http://localhost:8000`.

### Frontend

1. Open a terminal in `cgcg/frontend`
2. Install dependencies:

```powershell
npm install
```

3. Start the React app:

```powershell
npm run dev
```

The frontend will run on a local Vite URL, usually `http://localhost:5173`.

## Usage

1. Open the React frontend in your browser.
2. Login with:
   - Username: `admin`
   - Password: `1234`
3. Upload a retinal fundus image.
4. Click `Analyze`.
5. The dashboard shows:
   - processed image with highlighted lesions
   - severity level
   - lesion count
   - legend for each lesion type

## Detection Logic

The system uses OpenCV image processing, not deep learning. It follows these steps:

1. **Read Image**
   - The backend reads the uploaded fundus image and resizes it to `512x512`.

2. **Remove Black Background**
   - The outer black region is removed by detecting the retina region with thresholding and morphology.
   - A retina mask ensures only retinal tissue is analyzed.

3. **Convert to Grayscale**
   - The retina image is converted to grayscale so that brightness differences become easier to analyze.

4. **Improve Contrast**
   - CLAHE (Contrast Limited Adaptive Histogram Equalization) is applied.
   - This makes bright and dark lesions more visible across the image.

5. **Detect Bright Lesions (Exudates)**
   - Bright regions with intensity above `200` are thresholded.
   - Morphological closing unites nearby bright pixels.
   - Small regions under `30` pixels are removed as noise.
   - The optic disc is removed from bright lesion detection because it is a large bright circular region.

6. **Detect Dark Lesions**
   - Dark regions below intensity `80` are detected.
   - Adaptive thresholding is used to capture variable lighting conditions.
   - Contours are classified by area:
     - `area < 20`: noise
     - `20 <= area <= 150`: microaneurysm
     - `area > 150`: hemorrhage

7. **Ignore Optic Disc**
   - The optic disc is identified as a large bright region with area above `5000` pixels near the nasal side.
   - This area is excluded from exudate counts.

8. **Mark Affected Areas**
   - Exudates are drawn as yellow contours.
   - Hemorrhages are drawn as red contours.
   - Microaneurysms are drawn as blue circles.

9. **Severity Classification**
   - `0 lesions` => `No DR`
   - `1–5 lesions` => `Mild DR`
   - `6–20 lesions` => `Moderate DR`
   - `21–50 lesions` => `Severe DR`
   - `> 50 lesions` => `Proliferative DR`

## Notes

- Threshold values are tunable in `backend/app.py` for improved detection on different datasets.
- This design is suitable for academic demonstration and computer graphics projects because it explains the image-processing pipeline clearly.
