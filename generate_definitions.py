#!/usr/bin/env python3
"""Render RabbitMQ definitions using the password hashing format RabbitMQ expects."""
import base64
import hashlib
import json
import os
import secrets
from pathlib import Path

root = Path(__file__).resolve().parent
template_path = root / "definitions.template.json"
output_path = root / "definitions.json"
password = os.environ.get("RABBITMQ_PASSWORD", "")
if not password:
    raise SystemExit("RABBITMQ_PASSWORD must be set in .env")

# RabbitMQ's default user password format is Base64(salt[4] + SHA256(salt + password)).
salt = secrets.token_bytes(4)
digest = hashlib.sha256(salt + password.encode("utf-8")).digest()
password_hash = base64.b64encode(salt + digest).decode("ascii")
template = json.loads(template_path.read_text(encoding="utf-8"))
for user in template.get("users", []):
    if user.get("name") == os.environ.get("RABBITMQ_USERNAME", ""):
        user["password_hash"] = password_hash
        break
else:
    raise SystemExit("Template does not contain the RABBITMQ_USERNAME user")

tmp_path = output_path.with_suffix(".json.tmp")
tmp_path.write_text(json.dumps(template, indent=2) + "\n", encoding="utf-8")
os.chmod("definitions.json", 0o644)
tmp_path.replace(output_path)
print("Generated definitions.json from definitions.template.json")
