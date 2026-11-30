"""
main.py - Interactive CLI Menu Layer for Website Blocker.

Built entirely on Python's standard library (zero pip dependencies).
Run as Administrator on Windows to modify the system hosts file:
    python main.py
"""

from blocker import (
    block_site,
    clear_all_blocks,
    get_blocked_sites,
    is_valid_site,
    unblock_site,
)
import storage


def prompt_website() -> str:
    """Prompt the user for a website domain and validate it."""
    while True:
        site = input("Enter website: ").strip()
        if is_valid_site(site):
            return site
        print("Invalid domain name. Example: youtube.com")


def print_menu() -> None:
    print("\n========== WEBSITE BLOCKER ==========")
    print("1. Block a website")
    print("2. Unblock a website")
    print("3. View blocked sites")
    print("4. Unblock everything")
    print("5. Quit")


def main() -> None:
    while True:
        print_menu()
        opt = input("Choose an option (1-5): ").strip()

        try:
            if opt == "1":
                site = prompt_website()
                lines = storage.read_hosts()
                out, added = block_site(site, lines)
                if not added:
                    print(f"Already blocked: {site}")
                else:
                    storage.backup_and_write(out)
                    print(f"Backup saved: {storage.BACKUP}")
                    for host in added:
                        print(f"Blocked {host}")
                    print(f"{len(added)} entries added to hosts file")

            elif opt == "2":
                site = prompt_website()
                lines = storage.read_hosts()
                out, removed = unblock_site(site, lines)
                if removed == 0:
                    print(f"Website is not currently blocked: {site}")
                else:
                    storage.backup_and_write(out)
                    print(f"Backup saved: {storage.BACKUP}")
                    print(f"Unblocked {site} ({removed} entries removed)")

            elif opt == "3":
                lines = storage.read_hosts()
                sites = get_blocked_sites(lines)
                if not sites:
                    print("No websites are currently blocked.")
                else:
                    print(f"\nBlocked websites ({len(sites)}):")
                    for idx, s in enumerate(sites, 1):
                        print(f"  {idx}. {s}")

            elif opt == "4":
                lines = storage.read_hosts()
                out, removed = clear_all_blocks(lines)
                if removed == 0:
                    print("No blocked websites to clear.")
                else:
                    confirm = input(f"Clear all {removed} blocked entries? (y/n): ").strip().lower()
                    if confirm == "y":
                        storage.backup_and_write(out)
                        print(f"Backup saved: {storage.BACKUP}")
                        print(f"Cleared {removed} entries from hosts file.")
                    else:
                        print("Cancelled.")

            elif opt == "5":
                print("Goodbye!")
                break

            else:
                print("Invalid option. Please choose 1-5.")

        except PermissionError:
            print("Admin rights required. Please run terminal as Administrator.")
        except FileNotFoundError as exc:
            print(f"File error: {exc}")
        except ValueError as exc:
            print(f"Input error: {exc}")
        except OSError as exc:
            print(f"System error: {exc}")


if __name__ == "__main__":
    main()
