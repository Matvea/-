import os
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials, HTTPBearer, HTTPAuthorizationCredentials
import secrets

security_basic = HTTPBasic()
security_bearer = HTTPBearer()

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "Admin_1")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "123456")

API_KEY = os.getenv("API_KEY", "secret-api-key")

def verify_admin(credentials: HTTPBasicCredentials = Depends(security_basic)):
    correct_username = secrets.compare_digest(credentials.username, ADMIN_USERNAME)
    correct_password = secrets.compare_digest(credentials.password, ADMIN_PASSWORD)
    if not (correct_username and correct_password): 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверные имя пользователя или пароль", headers={"WWW-Authenticate": "Basic"},)
    return credentials.username

def verify_api_key(auth: HTTPAuthorizationCredentials = Depends(security_bearer)):
    if auth.credentials != API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный API-ключ",)
    return auth.credentials