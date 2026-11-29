"""Manage scoped TeleKlaus credentials stored outside the release."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
from tempfile import NamedTemporaryFile

SCOPES = ("ask", "jobs")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
DIGEST = re.compile(r"[a-f0-9]{64}")


def token_digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def read_clients(path):
    with path.open() as file:
        mode = os.fstat(file.fileno()).st_mode
        if not stat.S_ISREG(mode) or stat.S_IMODE(mode) != 0o600:
            raise ValueError("Die Client-Datei muss eine reguläre Datei mit Modus 0600 sein.")
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("Ungültige Client-Datei.")
    digests = set()
    for name, entry in data.items():
        if not (NAME.fullmatch(name) and isinstance(entry, dict)
                and isinstance(entry.get("sha256"), str) and DIGEST.fullmatch(entry["sha256"])
                and isinstance(entry.get("scopes"), list) and entry["scopes"]
                and all(scope in SCOPES for scope in entry["scopes"])
                and entry["sha256"] not in digests):
            raise ValueError("Ungültiger Eintrag in der Client-Datei.")
        digests.add(entry["sha256"])
    return data


def write_clients(path, clients):
    with NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as file:
        temporary = Path(file.name)
        try:
            json.dump(clients, file, indent=2, sort_keys=True)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def change_clients(path, command, name, scopes):
    lock_path = path.with_name(path.name + ".lock")
    with lock_path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            clients = read_clients(path)
        except FileNotFoundError:
            clients = {}
        if command == "remove":
            if name not in clients:
                raise ValueError("Client nicht gefunden.")
            del clients[name]
            write_clients(path, clients)
            return
        if name in clients:
            raise ValueError("Client-Name bereits vergeben.")
        token = secrets.token_urlsafe(32)
        clients[name] = {"sha256": token_digest(token), "scopes": sorted(set(scopes))}
        write_clients(path, clients)
        return token


def main(argv=None):
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("name")
    add.add_argument("--scope", choices=SCOPES, action="append", required=True)
    commands.add_parser("list")
    remove = commands.add_parser("remove")
    remove.add_argument("name")
    args = parser.parse_args(argv)
    if not os.getenv("REMOTE_CLIENTS_FILE"):
        parser.error("REMOTE_CLIENTS_FILE muss gesetzt sein.")
    path = Path(os.environ["REMOTE_CLIENTS_FILE"])
    try:
        if args.command == "list":
            try:
                clients = read_clients(path)
            except FileNotFoundError:
                clients = {}
            for name, entry in sorted(clients.items()):
                print(name, ", ".join(entry["scopes"]))
        else:
            if not NAME.fullmatch(args.name):
                parser.error("Ungültiger Client-Name.")
            token = change_clients(path, args.command, args.name, getattr(args, "scope", ()))
            if token:
                print(token)
    except (OSError, ValueError) as error:
        parser.exit(1, f"clients: {error}\n")


if __name__ == "__main__":
    main()
