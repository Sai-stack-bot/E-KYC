import os

import mysql.connector
import pandas as pd


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("EKYC_DB_HOST", "localhost"),
        port=int(os.getenv("EKYC_DB_PORT", "3306")),
        user=os.getenv("EKYC_DB_USER", "root"),
        password=os.getenv("EKYC_DB_PASSWORD", ""),
        database=os.getenv("EKYC_DB_NAME", "ekyc"),
    )


def insert_records(text_info):
    db = get_connection()
    try:
        cursor = db.cursor()
        sql = """
            INSERT INTO users(id, name, father_name, dob, id_type, embedding)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        value = (
            text_info["ID"],
            text_info["Name"],
            text_info["Father's Name"],
            text_info["DOB"],
            text_info["ID Type"],
            str(text_info["Embedding"]),
        )
        cursor.execute(sql, value)
        db.commit()
    finally:
        db.close()


def fetch_records(text_info):
    db = get_connection()
    try:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE id = %s", (text_info["ID"],))
        result = cursor.fetchall()
        if not result:
            return pd.DataFrame()
        return pd.DataFrame(result, columns=[desc[0] for desc in cursor.description])
    finally:
        db.close()


def check_duplicacy(text_info):
    return not fetch_records(text_info).empty
