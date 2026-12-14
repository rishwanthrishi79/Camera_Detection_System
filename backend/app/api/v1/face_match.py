import os
import tempfile
import cv2
import numpy as np
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/face-match", tags=["Face Detection & Matching"])

MATCH_THRESHOLD = 60.0
FACE_SIZE = (128, 128)


def _get_face_cascade() -> cv2.CascadeClassifier:
    cascade_path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
    cascade = cv2.CascadeClassifier(cascade_path)
    if cascade.empty():
        raise RuntimeError("Failed to load Haar cascade for face detection.")
    return cascade


def _extract_largest_face(image_bgr: np.ndarray, cascade: cv2.CascadeClassifier) -> np.ndarray | None:
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    if len(faces) == 0:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    crop = image_bgr[y : y + h, x : x + w]
    return cv2.resize(crop, FACE_SIZE)


def _compute_face_similarity(face_a_bgr: np.ndarray, face_b_bgr: np.ndarray) -> float:
    """Compute similarity percentage (0-100) between two aligned face crops."""
    gray_a = cv2.equalizeHist(cv2.cvtColor(face_a_bgr, cv2.COLOR_BGR2GRAY)).astype(np.float32)
    gray_b = cv2.equalizeHist(cv2.cvtColor(face_b_bgr, cv2.COLOR_BGR2GRAY)).astype(np.float32)

    # 1. Normalized cross-correlation on equalized grayscale faces
    norm_a = gray_a - np.mean(gray_a)
    norm_b = gray_b - np.mean(gray_b)
    denom = np.linalg.norm(norm_a) * np.linalg.norm(norm_b)
    cosine_sim = float(np.sum(norm_a * norm_b) / denom) if denom > 1e-6 else 0.0
    cosine_score = max(0.0, min(1.0, (cosine_sim + 1.0) / 2.0))

    # 2. HSV color histogram correlation
    hsv_a = cv2.cvtColor(face_a_bgr, cv2.COLOR_BGR2HSV)
    hsv_b = cv2.cvtColor(face_b_bgr, cv2.COLOR_BGR2HSV)
    hist_a = cv2.calcHist([hsv_a], [0, 1], None, [32, 32], [0, 180, 0, 256])
    hist_b = cv2.calcHist([hsv_b], [0, 1], None, [32, 32], [0, 180, 0, 256])
    cv2.normalize(hist_a, hist_a)
    cv2.normalize(hist_b, hist_b)
    hist_corr = float(cv2.compareHist(hist_a, hist_b, cv2.HISTCMP_CORREL))
    hist_score = max(0.0, min(1.0, (hist_corr + 1.0) / 2.0))

    combined = (0.65 * cosine_score) + (0.35 * hist_score)
    return round(combined * 100.0, 1)


@router.post("/analyze")
async def analyze_face_match(
    photo: UploadFile = File(...),
    video: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """Detect the face in an uploaded photo and match it against faces in an uploaded video."""
    photo_bytes = await photo.read()
    np_arr = np.frombuffer(photo_bytes, np.uint8)
    photo_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if photo_bgr is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid image file. Please upload a valid photo (JPG, PNG).",
        )

    cascade = _get_face_cascade()
    target_face = _extract_largest_face(photo_bgr, cascade)
    if target_face is None:
        return {
            "photo_face_detected": False,
            "match_found": False,
            "match_percentage": 0.0,
            "best_timestamp_sec": 0.0,
            "frames_analyzed": 0,
            "faces_detected_in_video": 0,
            "message": "No face detected in the uploaded photo. Please upload a clearer front-facing photo.",
        }

    suffix = os.path.splitext(video.filename or "upload.mp4")[1] or ".mp4"
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await video.read())
            tmp_path = tmp.name

        cap = cv2.VideoCapture(tmp_path)
        if not cap.isOpened():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to open the uploaded video file.",
            )

        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        # Sample up to ~40 frames evenly across the video for fast response
        step = max(1, total_frames // 40) if total_frames > 0 else max(1, int(fps * 0.5))

        best_match = 0.0
        best_timestamp = 0.0
        frames_analyzed = 0
        faces_detected_in_video = 0
        frame_idx = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if frame_idx % step == 0:
                frames_analyzed += 1
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.equalizeHist(gray)
                faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
                for (x, y, w, h) in faces:
                    faces_detected_in_video += 1
                    candidate = cv2.resize(frame[y : y + h, x : x + w], FACE_SIZE)
                    score = _compute_face_similarity(target_face, candidate)
                    if score > best_match:
                        best_match = score
                        best_timestamp = round(frame_idx / fps, 1)
            frame_idx += 1

        cap.release()
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)

    match_found = best_match >= MATCH_THRESHOLD
    if faces_detected_in_video == 0:
        message = "No faces were detected in the uploaded video."
    elif match_found:
        message = f"Matching photo found in video ({best_match}% match at {best_timestamp}s)."
    else:
        message = f"No matching face found above {MATCH_THRESHOLD}% threshold (highest: {best_match}%)."

    return {
        "photo_face_detected": True,
        "match_found": match_found,
        "match_percentage": best_match,
        "best_timestamp_sec": best_timestamp,
        "frames_analyzed": frames_analyzed,
        "faces_detected_in_video": faces_detected_in_video,
        "message": message,
    }
