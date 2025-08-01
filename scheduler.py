import time
import subprocess

INTERVAL_SECONDS = 10  # Change this to your preferred interval

while True:
    print("Running outlook_reader.py ...")
    result = subprocess.run(["python3", "outlook_reader.py"], capture_output=True, text=True)
    
    print(result.stdout)
    if result.returncode != 0:
        print(f"Error occurred:\n{result.stderr}")
    
    print(f"Waiting for {INTERVAL_SECONDS} minutes before next run...\n")
    time.sleep(INTERVAL_SECONDS)
