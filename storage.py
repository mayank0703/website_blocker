"""
storage.py - Safe Hosts File I/O Layer for Website Blocker.

Uses only Python's standard library (pathlib, shutil) to read the Windows
hosts file and create an automatic backup (hosts.bak) before every write.
"""

import shutil
from pathlib import Path

HOSTS = Path(r"C:\Windows\System32\drivers\etc\hosts")
BACKUP = Path("hosts.bak")


def read_hosts(hosts_path: Path = HOSTS) -> list[str]:
    """Read the hosts file and return a list of lines."""
    if not hosts_path.exists():
        raise FileNotFoundError(f"Hosts file not found at: {hosts_path}")
    return hosts_path.read_text(encoding="utf-8").splitlines()


def backup_and_write(
    lines: list[str],
    hosts_path: Path = HOSTS,
    backup_path: Path = BACKUP,
) -> None:
    """Create a safety snapshot (hosts.bak) before writing updated lines."""
    if hosts_path.exists():
        shutil.copy2(hosts_path, backup_path)
    content = "\n".join(lines) + "\n" if lines else ""
    hosts_path.write_text(content, encoding="utf-8")
