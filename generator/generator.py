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

def generate_transaction(duplicate_id=None):
    """Generates a random financial transaction, occasionally injecting 'messy' data."""
    txn_id = duplicate_id if duplicate_id else str(uuid.uuid4())
    
    txn = {
        "id": txn_id,
        "transaction_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sender": f"User_{random.randint(1000, 9999)}",
        "receiver": f"User_{random.randint(1000, 9999)}",
        "amount": round(random.uniform(10.0, 5000.0), 2),
        "currency": random.choice(CURRENCIES),
        "status": random.choice(STATUSES)
    }

    # Inject "Messy" Data (10% chance for each type of error)
    chaos_roll = random.random()
    
    if chaos_roll < 0.10:
        # Missing value
        txn["amount"] = None
    elif chaos_roll < 0.20:
        # Inconsistent format (currency as lowercase and extra spaces)
        txn["currency"] = f"   {txn['currency'].lower()}   "
    elif chaos_roll < 0.30:
        # Missing critical field
        del txn["sender"]

    return txn

def main():
    print(f"Starting Financial Transaction Simulator...")
    print(f"Output directory: {os.path.abspath(OUTPUT_DIR)}")
    
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    try:
        last_txn_id = None
        while True:
            # 5% chance to duplicate the exact same transaction ID
            is_duplicate = random.random() < 0.05 and last_txn_id is not None
            txn = generate_transaction(duplicate_id=last_txn_id if is_duplicate else None)
            
            last_txn_id = txn.get("id")
            
            # Requirement: The file name should be like this <transaction timestamp>.extension
            # We use a safe filename format: YYYYMMDD_HHMMSS
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"{timestamp_str}.json"
            if is_duplicate:
                filename = f"DUPLICATE_{filename}"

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
