"""
blocker.py - Core Domain Blocking Logic for Website Blocker.

Pure list operations using Python's standard library:
- clean_site: normalizes URLs/inputs into bare domain names
- is_valid_site: rejects invalid or empty domain names
- block_site: adds root and www. loopback entries without duplicates
- unblock_site: removes root and www. entries for a given domain
- get_blocked_sites: returns sorted unique blocked domains (preserving localhost)
- clear_all_blocks: removes all 127.0.0.1 domain redirects except localhost
"""

import re

REDIRECT = "127.0.0.1"

_DOMAIN_PATTERN = re.compile(
    r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$"
)


def clean_site(site: str) -> str:
    """Strip protocol, paths, whitespace, and leading 'www.'."""
    s = site.strip().lower().split("://")[-1]
    return s.split("/")[0].split("?")[0].split("#")[0].removeprefix("www.")


def is_valid_site(site: str) -> bool:
    """Validate that the cleaned input is a proper domain name (not localhost/IP/empty)."""
    cleaned = clean_site(site)
    if not cleaned or cleaned == "localhost" or len(cleaned) > 253:
        return False
    return bool(_DOMAIN_PATTERN.match(cleaned))


def block_site(site: str, lines: list[str]) -> tuple[list[str], list[str]]:
    """
    Add root and www. redirect entries for *site* to *lines*.
    Returns (updated_lines, newly_added_hosts).
    Raises ValueError if the domain is invalid.
    """
    cleaned = clean_site(site)
    if not is_valid_site(cleaned):
        raise ValueError(f"Invalid website domain: '{site}'")

    updated = list(lines)
    added = []
    for host in (cleaned, "www." + cleaned):
        entry = f"{REDIRECT} {host}"
        if not any(line.strip() == entry for line in updated):
            updated.append(entry)
            added.append(host)
    return updated, added


def unblock_site(site: str, lines: list[str]) -> tuple[list[str], int]:
    """
    Remove root and www. redirect entries for *site* from *lines*.
    Returns (updated_lines, removed_count).
    """
    cleaned = clean_site(site)
    if not is_valid_site(cleaned):
        raise ValueError(f"Invalid website domain: '{site}'")

    drop = {f"{REDIRECT} {cleaned}", f"{REDIRECT} www.{cleaned}"}
    updated = [line for line in lines if line.strip() not in drop]
    removed_count = len(lines) - len(updated)
    return updated, removed_count


def get_blocked_sites(lines: list[str]) -> list[str]:
    """Return a sorted list of unique blocked root domains (excluding localhost)."""
    sites = set()
    for line in lines:
        parts = line.strip().split()
        if len(parts) == 2 and parts[0] == REDIRECT:
            if parts[1].lower() != "localhost":
                sites.add(parts[1].lower().removeprefix("www."))
    return sorted(sites)


def clear_all_blocks(lines: list[str]) -> tuple[list[str], int]:
    """
    Remove all 127.0.0.1 redirect entries except localhost.
    Returns (updated_lines, removed_count).
    """
    updated = []
    removed = 0
    for line in lines:
        parts = line.strip().split()
        if len(parts) == 2 and parts[0] == REDIRECT and parts[1].lower() != "localhost":
            removed += 1
        else:
            updated.append(line)
    return updated, removed
