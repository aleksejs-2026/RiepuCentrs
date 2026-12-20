import hashlib, os, secrets
from db import one
from catalog import Invalid


def digest(password, salt):
    return hashlib.scrypt(
        password.encode(), salt=bytes.fromhex(salt), n=2**15, r=8, p=1, maxmem=67108864
    ).hex()


def setup_admin(c):
    login = os.getenv("ADMIN_USER", "")
    password = os.getenv("ADMIN_PASSWORD", "")
    if not login and not password and not os.getenv("RENDER"):
        return
    if not login or len(password) < 12:
        raise RuntimeError(
            "Iestatiet ADMIN_USER un ADMIN_PASSWORD (vismaz 12 rakstzīmes)."
        )
    current = one(c, "SELECT * FROM admins WHERE id=1")
    if current and current["login"] == login and verify(current, password):
        return
    salt = secrets.token_hex(16)
    c.execute(
        "INSERT OR REPLACE INTO admins VALUES(1,?,?)",
        (login, salt + "$" + digest(password, salt)),
    )


def verify(row, password):
    salt, expected = row["password_hash"].split("$")
    return secrets.compare_digest(expected, digest(password, salt))


def authenticate(c, f):
    user = one(c, "SELECT * FROM admins WHERE login=?", str(f.get("login", "")))
    if not user or not verify(user, str(f.get("password", ""))):
        raise Invalid("Nepareizs lietotājvārds vai parole.")
    return user["id"]


def token(session):
    return session.setdefault("csrf", secrets.token_urlsafe(24))


def check(session, f):
    if not secrets.compare_digest(
        token(session).encode(), str(f.get("csrf", "")).encode()
    ):
        raise Invalid("Sesija beigusies. Atveriet lapu no jauna.")
