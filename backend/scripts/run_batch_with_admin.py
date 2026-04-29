import sys
import os
from datetime import timedelta

# allow importing backend modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from backend.database import SessionLocal
from backend import models
from backend import auth
from sqlalchemy.orm import Session
import requests

ADMIN_EMAIL = os.getenv('DRIFTLY_ADMIN_EMAIL', 'admin@local')
ADMIN_PASSWORD = os.getenv('DRIFTLY_ADMIN_PW', 'pass1234')

def ensure_admin():
    db: Session = SessionLocal()
    try:
        user = db.query(models.AuthUser).filter(models.AuthUser.email == ADMIN_EMAIL).first()
        if user:
            return user
        hashed = auth.hash_password(ADMIN_PASSWORD)
        new = models.AuthUser(email=ADMIN_EMAIL, password_hash=hashed)
        db.add(new)
        db.commit()
        db.refresh(new)
        return new
    finally:
        db.close()

def get_token_for(email):
    # create short-lived token
    token = auth.create_access_token({"sub": email}, expires_delta=timedelta(minutes=60))
    return token

def call_batch(token):
    url = os.getenv('DRIFTLY_URL', 'http://127.0.0.1:8000')
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    try:
        resp = requests.post(f"{url}/ml/run_batch", headers=headers, timeout=30)
        print("status:", resp.status_code)
        try:
            print(resp.json())
        except Exception:
            print(resp.text)
    except Exception as e:
        print("request error:", repr(e))

if __name__ == '__main__':
    ensure_admin()
    token = get_token_for(ADMIN_EMAIL)
    print("Using token (first 32 chars):", token[:32])
    call_batch(token)
