import os
import json
import secrets
import getpass
from pathlib import Path
from werkzeug.security import generate_password_hash

os.umask(0o077)
path = Path.home() / ".cloudsafe-auth.json"
if path.exists():
    raise SystemExit("Authentication configuration already exists.")
password = getpass.getpass("Create password: ")
if len(password) < 12:
    raise SystemExit("Use at least 12 characters.")
with path.open("x") as file:
    json.dump({"password": generate_password_hash(password), "secret": secrets.token_hex(32)}, file)
print("Authentication configured successfully.")
