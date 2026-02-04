from dotenv import load_dotenv
import os

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "postgres"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "password"),
    "dbname": os.getenv("POSTGRES_DB", "images_db"),
}

FILE_EXTENSIONS = ["jpg", "jpeg", "png", "gif"]
MAX_FILE_SIZE = 5 * 1024 * 1024 # 5MB
HOST, PORT = ('0.0.0.0', 8000)
DEBUG = True
IMAGE_DIR = 'images'
BACKUP_DIR = os.getenv("BACKUP_DIR", "backups")