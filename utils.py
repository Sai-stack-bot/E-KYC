import logging
import os

import yaml


def file_exists(file_path):
    exists = os.path.exists(file_path)
    if exists:
        logging.info("File exists: %s", file_path)
    return exists


def read_yaml(path_to_yaml):
    with open(path_to_yaml, encoding="utf-8") as yaml_file:
        return yaml.safe_load(yaml_file)


def create_dirs(dirs):
    for directory in dirs:
        os.makedirs(directory, exist_ok=True)
