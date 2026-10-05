from datetime import datetime


def extract_information(data_string):
    """Parse PAN-related fields from EasyOCR output text."""
    words = [word.strip() for word in data_string.replace(".", "").split("|") if len(word.strip()) > 2]
    info = {"ID": "", "Name": "", "Father's Name": "", "DOB": "", "ID Type": "PAN"}

    try:
        name_index = words.index("GOVT OF INDIA") + 1
        info["Name"] = words[name_index]
        info["Father's Name"] = words[name_index + 1]

        id_number_index = words.index("Permanent Account Number") + 1
        info["ID"] = words[id_number_index]

        for word in words:
            try:
                info["DOB"] = datetime.strptime(word, "%d/%m/%Y")
                break
            except ValueError:
                continue
    except (ValueError, IndexError):
        return info

    return info
