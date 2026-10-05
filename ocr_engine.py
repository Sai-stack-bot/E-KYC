import easyocr


def extract_text(image_path, confidence_threshold=0.3, languages=None):
    """Run EasyOCR and return high-confidence recognized text separated by '|'."""
    languages = languages or ["en"]
    reader = easyocr.Reader(languages)
    result = reader.readtext(image_path)
    filtered_text = "|"
    for _, recognized_text, confidence in result:
        if confidence > confidence_threshold:
            filtered_text += recognized_text + "|"
    return filtered_text
