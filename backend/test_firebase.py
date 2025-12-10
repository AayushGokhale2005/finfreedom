#!/usr/bin/env python3
"""
Test Firebase configuration
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env file
load_dotenv()

print("=" * 60)
print("Firebase Configuration Test")
print("=" * 60)

# Check environment variable
cred_path = os.getenv('FIREBASE_SERVICE_ACCOUNT_KEY')
print(f"\n1. FIREBASE_SERVICE_ACCOUNT_KEY from .env: {cred_path}")

# Convert to absolute path
if cred_path:
    if not os.path.isabs(cred_path):
        backend_dir = Path(__file__).parent
        abs_path = backend_dir / cred_path
        print(f"2. Absolute path: {abs_path}")
    else:
        abs_path = Path(cred_path)
        print(f"2. Already absolute: {abs_path}")
    
    # Check if file exists
    if abs_path.exists():
        print(f"3. ✓ File exists!")
        print(f"4. File size: {abs_path.stat().st_size} bytes")
        
        # Try to load it
        try:
            import json
            with open(abs_path, 'r') as f:
                data = json.load(f)
            print(f"5. ✓ Valid JSON")
            print(f"6. Project ID: {data.get('project_id', 'N/A')}")
            print(f"7. Client Email: {data.get('client_email', 'N/A')}")
        except Exception as e:
            print(f"5. ✗ Error reading file: {e}")
    else:
        print(f"3. ✗ File does NOT exist at: {abs_path}")
else:
    print("2. ✗ FIREBASE_SERVICE_ACCOUNT_KEY is not set!")

print("\n" + "=" * 60)

# Now try to initialize Firebase
print("\nAttempting Firebase initialization...")
try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    
    if not firebase_admin._apps:
        if cred_path and abs_path.exists():
            cred = credentials.Certificate(str(abs_path))
            firebase_admin.initialize_app(cred)
            print("✓ Firebase Admin SDK initialized!")
            
            # Try to get Firestore client
            db = firestore.client()
            print("✓ Firestore client created!")
            print(f"✓ Database project: {firebase_admin.get_app().project_id}")
        else:
            print("✗ Cannot initialize - missing credentials")
    else:
        print("✓ Firebase already initialized")
        
except Exception as e:
    print(f"✗ Firebase initialization failed: {e}")
    import traceback
    traceback.print_exc()

print("=" * 60)
