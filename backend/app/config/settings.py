import os
import json
from pathlib import Path

# Locate config.json dynamically by walking up parents if needed
config_data = {}
search_paths = [
    Path("config.json"),
    Path("../config.json"),
    Path("../../config.json"),
    Path(os.getcwd()) / "config.json"
]

config_file = None
for path in search_paths:
    if path.exists() and path.is_file():
        config_file = path
        break

if config_file:
    try:
        with open(config_file, "r") as f:
            config_data = json.load(f)
    except Exception as e:
        print(f"Warning: Failed to load config file {config_file}: {e}")
else:
    print("Warning: config.json file not found, using default environment variables.")

# Extract configurations
APP_NAME = config_data.get("app", {}).get("name", "golang-clean-architecture")
WEB_PORT = config_data.get("web", {}).get("port", 3000)

DB_USER = config_data.get("database", {}).get("username", "root")
DB_PASS = config_data.get("database", {}).get("password", "fadel123")
DB_HOST = config_data.get("database", {}).get("host", "localhost")
DB_PORT = config_data.get("database", {}).get("port", 3307)
DB_NAME = config_data.get("database", {}).get("name", "golang_architecture_jwt")

JWT_SECRET = config_data.get("secretkey", "fadel123453")
