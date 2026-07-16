from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import base64
import uvicorn

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def read_image_bytes(file_bytes: bytes) -> np.ndarray:
    image_array = np.frombuffer(file_bytes, np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Unable to decode image file")
    return image


def preprocess_image(image: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    resized = cv2.resize(image, (512, 512), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(blurred)

    retina_mask = detect_retina_mask(blurred)
    retina = cv2.bitwise_and(resized, resized, mask=retina_mask)
    return retina, gray, blurred, enhanced, retina_mask


def detect_retina_mask(gray: np.ndarray) -> np.ndarray:
    _, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=3)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return np.full_like(gray, 255)

    largest = max(contours, key=cv2.contourArea)
    retina_mask = np.zeros_like(gray)
    cv2.drawContours(retina_mask, [largest], -1, 255, -1)

    erosion_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    retina_mask = cv2.erode(retina_mask, erosion_kernel, iterations=1)
    return retina_mask


def detect_optic_disc(bright_mask: np.ndarray) -> np.ndarray:
    contours, _ = cv2.findContours(bright_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    optic_mask = np.zeros_like(bright_mask)
    height, width = bright_mask.shape

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 5000:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        cx = x + w / 2
        aspect_ratio = float(w) / max(h, 1)
        perimeter = cv2.arcLength(contour, True)
        circularity = (4 * np.pi * area) / max(perimeter ** 2, 1)

        if cx < width * 0.5 and 0.6 < aspect_ratio < 1.4 and circularity > 0.45:
            cv2.drawContours(optic_mask, [contour], -1, 255, -1)

    return optic_mask


def detect_exudates(enhanced: np.ndarray, retina_mask: np.ndarray) -> tuple[list[dict], np.ndarray]:
    _, threshold = cv2.threshold(enhanced, 200, 255, cv2.THRESH_BINARY)
    threshold = cv2.bitwise_and(threshold, retina_mask)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    closed = cv2.morphologyEx(threshold, cv2.MORPH_CLOSE, kernel, iterations=2)

    optic_mask = detect_optic_disc(closed)
    cleaned = cv2.bitwise_and(closed, cv2.bitwise_not(optic_mask))

    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    exudates = []

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 30:
            continue

        moments = cv2.moments(contour)
        if moments["m00"] == 0:
            continue

        cx = int(moments["m10"] / moments["m00"])
        cy = int(moments["m01"] / moments["m00"])
        exudates.append({"contour": contour, "center": (cx, cy), "area": int(area)})

    return exudates, optic_mask


def detect_hemorrhages(enhanced: np.ndarray, retina_mask: np.ndarray) -> list[dict]:
    _, dark_thresh = cv2.threshold(enhanced, 80, 255, cv2.THRESH_BINARY_INV)
    adaptive = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 21, 10)
    combined = cv2.bitwise_and(dark_thresh, adaptive)
    combined = cv2.bitwise_and(combined, retina_mask)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    processed = cv2.morphologyEx(combined, cv2.MORPH_OPEN, kernel, iterations=1)
    processed = cv2.morphologyEx(processed, cv2.MORPH_CLOSE, kernel, iterations=1)

    contours, _ = cv2.findContours(processed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hemorrhages = []
    height, width = enhanced.shape
    border_margin = 5

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 50 or area > 500:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        if x <= border_margin or y <= border_margin or x + w >= width - border_margin or y + h >= height - border_margin:
            continue

        moments = cv2.moments(contour)
        if moments["m00"] == 0:
            continue

        cx = int(moments["m10"] / moments["m00"])
        cy = int(moments["m01"] / moments["m00"])
        hemorrhages.append({"contour": contour, "center": (cx, cy), "area": int(area)})

    return hemorrhages


def draw_lesions(image: np.ndarray, exudates: list[dict], hemorrhages: list[dict]) -> np.ndarray:
    output = image.copy()

    for lesion in exudates:
        radius = int(min(max(6, np.sqrt(lesion["area"]) * 0.8), 30))
        cv2.circle(output, lesion["center"], radius, (0, 255, 255), 2)

    for lesion in hemorrhages:
        radius = int(min(max(6, np.sqrt(lesion["area"]) * 0.8), 30))
        cv2.circle(output, lesion["center"], radius, (0, 0, 255), 2)

    return output


def classify_severity(total_lesions: int, cluster_count: int) -> str:
    if total_lesions == 0:
        return "No DR"
    if cluster_count >= 3 or total_lesions > 60:
        return "Proliferative DR"
    if total_lesions > 30:
        return "Severe DR"
    if total_lesions > 10:
        return "Moderate DR"
    return "Mild DR"


def count_clusters(lesions: list[dict], distance_threshold: int = 40) -> int:
    centers = [lesion["center"] for lesion in lesions]
    clusters = []

    for center in centers:
        added = False
        for cluster in clusters:
            if any(np.hypot(center[0] - c[0], center[1] - c[1]) < distance_threshold for c in cluster):
                cluster.append(center)
                added = True
                break
        if not added:
            clusters.append([center])

    return sum(1 for cluster in clusters if len(cluster) >= 4)


def encode_image_to_base64(image: np.ndarray) -> str:
    success, buffer = cv2.imencode(".png", image)
    if not success:
        raise ValueError("Failed to encode processed image")
    return base64.b64encode(buffer).decode("utf-8")


@app.post("/analyze")
async def analyze(image: UploadFile = File(...)):
    try:
        file_bytes = await image.read()
        input_image = read_image_bytes(file_bytes)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Image processing failed: {exc}")

    retina, gray, blurred, enhanced, retina_mask = preprocess_image(input_image)
    exudates, optic_disc_mask = detect_exudates(enhanced, retina_mask)
    hemorrhages = detect_hemorrhages(enhanced, retina_mask)
    output_image = draw_lesions(retina, exudates, hemorrhages)

    lesions = exudates + hemorrhages
    cluster_count = count_clusters(lesions)
    severity = classify_severity(len(lesions), cluster_count)

    result = {
        "severity_level": severity,
        "lesion_count": len(lesions),
        "exudate_count": len(exudates),
        "hemorrhage_count": len(hemorrhages),
        "grayscale_image": f"data:image/png;base64,{encode_image_to_base64(gray)}",
        "gaussian_blur_image": f"data:image/png;base64,{encode_image_to_base64(blurred)}",
        "clahe_image": f"data:image/png;base64,{encode_image_to_base64(enhanced)}",
        "processed_image": f"data:image/png;base64,{encode_image_to_base64(output_image)}",
    }

    return result


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
