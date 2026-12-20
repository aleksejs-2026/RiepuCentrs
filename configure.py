"""Generate private local credentials interactively on first launch."""

import getpass, secrets
from pathlib import Path
from dotenv import set_key

path = Path(__file__).with_name(".env")
if __name__ == "__main__" and not path.exists():
    name = input("Administratora lietotājvārds: ").strip()
    password = getpass.getpass("Parole (vismaz 12 rakstzīmes): ")
    if not name or len(password) < 12:
        raise SystemExit("Pārbaudiet ievadītos datus.")
    path.touch(mode=0o600, exist_ok=False)
    for k, v in [
        ("SESSION_SECRET", secrets.token_hex(32)),
        ("ADMIN_USER", name),
        ("ADMIN_PASSWORD", password),
    ]:
        set_key(str(path), k, v)
