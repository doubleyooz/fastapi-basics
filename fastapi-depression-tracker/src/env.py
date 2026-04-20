import os

from dotenv import find_dotenv, load_dotenv

dotenv_path = find_dotenv()

load_dotenv(dotenv_path)

CLIENT = os.getenv("CLIENT")
UPLOADS_DIR = os.getenv("UPLOADS_DIR")