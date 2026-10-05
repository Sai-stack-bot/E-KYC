import logging
import os

import cv2
import numpy as np

from utils import file_exists, read_yaml

config = read_yaml("config.yaml")
artifacts = config["artifacts"]
intermediate_dir_path = artifacts["INTERMEDIATE_DIR"]
contour_file_name = artifacts["CONTOUR_FILE"]


def read_image(image_path, is_uploaded=False):
    """Read an uploaded Streamlit file or a local image path."""
    try:
        if is_uploaded:
            image_bytes = image_path.read()
            image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
        else:
            image = cv2.imread(image_path)
        if image is None:
            raise ValueError("Unable to decode image")
        return image
    except Exception as exc:
        logging.exception("Image read failed: %s", exc)
        return None


def extract_id_card(img):
    """Extract the largest likely ID-card region using contour detection."""
    if img is None:
        return None

    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray_img, (5, 5), 0)
    thresh = cv2.adaptiveThreshold(
        blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 2
    )
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None

    largest_contour = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest_contour) <= 0:
        return None

    x, y, w, h = cv2.boundingRect(largest_contour)
    contour_id = img[y : y + h, x : x + w]

    os.makedirs(intermediate_dir_path, exist_ok=True)
    filename = os.path.join(intermediate_dir_path, contour_file_name)
    if file_exists(filename):
        os.remove(filename)
    cv2.imwrite(filename, contour_id)
    return contour_id, filename


def save_image(image, filename, path="."):
    """Save an OpenCV image and return its path."""
    os.makedirs(path, exist_ok=True)
    full_path = os.path.join(path, filename)
    if file_exists(full_path):
        os.remove(full_path)
    cv2.imwrite(full_path, image)
    return full_path
