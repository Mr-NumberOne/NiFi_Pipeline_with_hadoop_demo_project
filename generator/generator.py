import json
import uuid
import random
import time
import os
from datetime import datetime

# Configuration
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "shared_data", "input")
CURRENCIES = ["USD", "EUR", "GBP", "JPY", "AED"]
STATUSES = ["SUCCESS", "PENDING", "FAILED"]

def generate_transaction():
    """Generates a random financial transaction."""
    return {
        "id": str(uuid.uuid4()),
        "transaction_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sender": f"User_{random.randint(1000, 9999)}",
        "receiver": f"User_{random.randint(1000, 9999)}",
        "amount": round(random.uniform(10.0, 5000.0), 2),
        "currency": random.choice(CURRENCIES),
        "status": random.choice(STATUSES)
    }

def main():
    print(f"Starting Financial Transaction Simulator...")
    print(f"Output directory: {os.path.abspath(OUTPUT_DIR)}")
    
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    try:
        while True:
            txn = generate_transaction()
            
            # Requirement: The file name should be like this <transaction timestamp>.extension
            # We use a safe filename format: YYYYMMDD_HHMMSS
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"{timestamp_str}.json"
            filepath = os.path.join(OUTPUT_DIR, filename)
            
            with open(filepath, "w") as f:
                json.dump(txn, f, indent=4)
            
            print(f"[{datetime.now()}] Generated: {filename}")
            
            # Wait between 1 to 5 seconds
            time.sleep(random.randint(1, 5))
            
    except KeyboardInterrupt:
        print("\nSimulator stopped by user.")

if __name__ == "__main__":
    main()
