import json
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
service_config["serviceDetails"]["envSpecificDetails"][
    "buildCommand"
] = "pip install gunicorn && pip install -r requirements.txt && mkdir -p instance"
service_config["serviceDetails"]["envSpecificDetails"][
    "startCommand"
] = 'gunicorn -c gunicorn.conf.py "app:create_app()"'

with open("/tmp/fixed_service_config.json", "w") as f:
    json.dump(service_config, f, indent=2)

print("Updated service configuration written to /tmp/fixed_service_config.json")

print("Use the following command to update the service configuration:")
print(
    "curl -X PATCH -H \"Authorization: Bearer $RENDER_API_KEY\" "
    "-H \"Content-Type: application/json\" "
    "-d @/tmp/fixed_service_config.json "
    "https://api.render.com/v1/services/srv-cv0m8s0gph6c738p826g"
)
print("Then deploy with: render deploys create srv-cv0m8s0gph6c738p826g --wait")
