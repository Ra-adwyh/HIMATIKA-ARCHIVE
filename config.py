"""Konfigurasi dibaca dari environment variable (jangan commit rahasia ke GitHub)."""
import os

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
DB_NAME = os.environ.get("DB_NAME", "himatika_archive_db")

SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-dengan-string-acak-panjang")
XOR_KEY = os.environ.get("XOR_KEY", "ganti-kunci-stream-xor-rahasia")

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin12345")
