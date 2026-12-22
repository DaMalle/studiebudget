import os
from urllib.parse import urlparse


APP_ENV = os.environ.get("APP_ENV", "production")

if APP_ENV not in {"development", "production"}:
    raise RuntimeError("Invalid APP_ENV")

IS_PRODUCTION = APP_ENV == "production"

BASE_URL = os.environ["BASE_URL"].rstrip("/")

if IS_PRODUCTION and urlparse(BASE_URL).scheme != "https":
    raise RuntimeError("Production requires HTTPS")


SESSION_SECRET = os.environ["SESSION_SECRET"]
SESSION_TTL = 3600

REDIS_URL = os.environ["REDIS_URL"]

KEYCLOAK_REALM = os.environ["KEYCLOAK_REALM"]
KEYCLOAK_CLIENT_ID = os.environ["KEYCLOAK_CLIENT_ID"]
KEYCLOAK_CLIENT_SECRET = os.environ["KEYCLOAK_CLIENT_SECRET"]

KEYCLOAK_ISSUER = (
    f"{BASE_URL}/auth/realms/{KEYCLOAK_REALM}"
)
