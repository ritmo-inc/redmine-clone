import json
import os
import subprocess
import sys

result = subprocess.run(
    ["render", "services", "get", "srv-cv0m8s0gph6c738p826g", "--output", "json"],
    capture_output=True,
    text=True,
)

if result.returncode != 0:
    print(f"Error getting service configuration: {result.stderr}")
    sys.exit(1)

service_config = json.loads(result.stdout)[0]["service"]

service_config["branch"] = "devin/1745467802-fix-render-deployment-clean"
service_config["serviceDetails"]["envSpecificDetails"]["buildCommand"] = (
    "pip install gunicorn && pip install -r requirements.txt && "
    "mkdir -p instance && python -m flask db stamp head || true && "
    "python -m flask db upgrade || true"
)

with open("/tmp/updated_service_config.json", "w") as f:
    json.dump(service_config, f, indent=2)

print("Updated service configuration written to /tmp/updated_service_config.json")
print("You can use this file to update the service configuration manually.")
