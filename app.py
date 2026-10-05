import logging
import os
from datetime import datetime

import streamlit as st

from face_verification import detect_and_extract_face, face_comparison, get_face_embeddings
from mysqldb_operations import check_duplicacy, fetch_records, insert_records
from ocr_engine import extract_text
from postprocess import extract_information
from preprocess import extract_id_card, read_image, save_image

LOG_DIR = "logs"
INTERMEDIATE_DIR = os.path.join("data", "02_intermediate_data")
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(INTERMEDIATE_DIR, exist_ok=True)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, "ekyc_logs.log"),
    level=logging.INFO,
    format="[%(asctime)s: %(levelname)s: %(module)s]: %(message)s",
)


def configure_page() -> None:
    st.set_page_config(page_title="eKYC Verification", page_icon="🪪", layout="wide")
    st.markdown(
        """
        <style>
            .block-container {max-width: 1200px; padding-top: 2rem;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.title("eKYC Identity Verification")
    st.caption("OCR-based PAN extraction with face verification and duplicate-record detection")


def main() -> None:
    configure_page()
    render_header()

    st.sidebar.header("Verification")
    id_type = st.sidebar.selectbox("Document type", ["PAN"])
    st.sidebar.info("This portfolio build supports PAN-card processing.")

    id_card_file = st.file_uploader("Upload ID card image", type=["png", "jpg", "jpeg", "webp"])
    face_file = st.file_uploader("Upload live/selfie face image", type=["png", "jpg", "jpeg", "webp"])

    if not id_card_file or not face_file:
        st.warning("Upload both a PAN card image and a face image to start verification.")
        return

    face_image = read_image(face_file, is_uploaded=True)
    id_image = read_image(id_card_file, is_uploaded=True)
    if face_image is None or id_image is None:
        st.error("One or more uploaded images could not be read.")
        return

    try:
        image_roi, _ = extract_id_card(id_image)
    except Exception as exc:
        logging.exception("ID-card extraction failed")
        st.error(f"Could not isolate the ID card: {exc}")
        return

    if image_roi is None:
        st.error("Could not detect the ID-card region in the uploaded image.")
        return

    extracted_face_path = detect_and_extract_face(img=image_roi)
    reference_face_path = save_image(face_image, "face_image.jpg", path=INTERMEDIATE_DIR)
    if extracted_face_path is None:
        st.error("No face could be detected on the ID card.")
        return

    with st.spinner("Verifying face..."):
        verified = face_comparison(extracted_face_path, reference_face_path)

    if not verified:
        st.error("Face verification failed. Please try again with clearer images.")
        return

    st.success("Face verification passed.")

    with st.spinner("Reading document text..."):
        extracted_text = extract_text(image_roi)
    text_info = extract_information(extracted_text)

    if not text_info.get("ID"):
        st.warning("OCR could not reliably extract the document number.")
        return

    st.subheader("Extracted details")
    display_data = {
        "ID": text_info.get("ID", ""),
        "Name": text_info.get("Name", ""),
        "Father's Name": text_info.get("Father's Name", ""),
        "DOB": text_info.get("DOB", ""),
        "ID Type": id_type,
    }
    st.json({k: (v.strftime("%Y-%m-%d") if isinstance(v, datetime) else v) for k, v in display_data.items()})

    try:
        records = fetch_records(text_info)
        if not records.empty:
            st.info("A record with this document number already exists.")
            st.dataframe(records, use_container_width=True)
            return

        if check_duplicacy(text_info):
            st.info(f"User already exists with ID {text_info['ID']}.")
            return

        text_info["DOB"] = (
            text_info["DOB"].strftime("%Y-%m-%d") if isinstance(text_info.get("DOB"), datetime) else text_info.get("DOB")
        )
        text_info["Embedding"] = get_face_embeddings(reference_face_path)
        insert_records(text_info)
        st.success("New user registered successfully.")
    except Exception as exc:
        logging.exception("Database operation failed")
        st.error("Database operation failed. Check your environment configuration and MySQL connection.")
        logging.error("Database error detail: %s", exc)


if __name__ == "__main__":
    main()
