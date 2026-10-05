import os
import logging

import cv2
import face_recognition
import numpy as np
from deepface import DeepFace

from utils import file_exists, read_yaml

config = read_yaml("config.yaml")
artifacts = config["artifacts"]
cascade_path = artifacts["HAARCASCADE_PATH"]
output_path = artifacts["INTERMEDIATE_DIR"]


def detect_and_extract_face(img):
    """Detect and save the largest face found in an image."""
    if img is None:
        return None

    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cascade_path)
    if face_cascade.empty():
        raise FileNotFoundError(f"Haar cascade not found: {cascade_path}")

    faces = face_cascade.detectMultiScale(gray_img, scaleFactor=1.1, minNeighbors=5)
    largest_face = max(faces, key=lambda box: box[2] * box[3], default=None)
    if largest_face is None:
        return None

    x, y, w, h = largest_face
    new_w, new_h = int(w * 1.5), int(h * 1.5)
    new_x = max(0, x - int((new_w - w) / 2))
    new_y = max(0, y - int((new_h - h) / 2))
    extracted_face = img[new_y:new_y + new_h, new_x:new_x + new_w]

    os.makedirs(output_path, exist_ok=True)
    filename = os.path.join(output_path, "extracted_face.jpg")
    cv2.imwrite(filename, extracted_face)
    return filename


def face_recog_face_comparison(image1_path, image2_path):
    """Compare two faces using the face-recognition library."""
    if not (file_exists(image1_path) and file_exists(image2_path)):
        return False

    image1 = face_recognition.load_image_file(image1_path)
    image2 = face_recognition.load_image_file(image2_path)
    encodings1 = face_recognition.face_encodings(image1)
    encodings2 = face_recognition.face_encodings(image2)
    if not encodings1 or not encodings2:
        return False
    return bool(face_recognition.compare_faces(np.array([encodings1[0]]), np.array([encodings2[0]]))[0])


def deepface_face_comparison(image1_path, image2_path):
    """Compare two face images using DeepFace."""
    if not (file_exists(image1_path) and file_exists(image2_path)):
        return False
    verification = DeepFace.verify(img1_path=image1_path, img2_path=image2_path, enforce_detection=False)
    return bool(verification.get("verified", False))


def face_comparison(image1_path, image2_path, model_name="deepface"):
    if model_name == "deepface":
        return deepface_face_comparison(image1_path, image2_path)
    if model_name == "facerecognition":
        return face_recog_face_comparison(image1_path, image2_path)
    raise ValueError(f"Unsupported face model: {model_name}")


def get_face_embeddings(image_path):
    """Generate a FaceNet embedding for an image."""
    if not file_exists(image_path):
        return None
    embedding_objs = DeepFace.represent(img_path=image_path, model_name="Facenet", enforce_detection=False)
    return embedding_objs[0]["embedding"] if embedding_objs else None
