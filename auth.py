from passlib.context import CryptContext

# Setup the context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str):
    # FORCE the password to be bytes and cut it to 72 BEFORE it hits the hasher
    # This prevents the ValueError entirely
    password_bytes = password.encode('utf-8')
    safe_password = password_bytes[:72]
    return pwd_context.hash(safe_password)

def verify_password(plain_password: str, hashed_password: str):
    # Same thing here for login
    password_bytes = plain_password.encode('utf-8')
    safe_password = password_bytes[:72]
    return pwd_context.verify(safe_password, hashed_password)