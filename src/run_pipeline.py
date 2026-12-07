import subprocess
import sys

steps = ["src/load_reviews.py", "src/add_ai.py"]

for step in steps:
    print(f"Running {step}...")
    result = subprocess.run([sys.executable, step])
    if result.returncode != 0:
        print(f"FAILED at {step}. Stopping.")
        sys.exit(1)

print("Pipeline finished successfully.")