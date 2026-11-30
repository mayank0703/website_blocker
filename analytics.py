"""
analytics.py - Optional Phase 3 Analysis & Visualization for Website Blocker.

Analyzes hosts file entries (using sample_hosts.txt by default or a given hosts file)
with Pandas and generates labeled Matplotlib charts in charts/.
Note: The core Website Blocker CLI (main.py, blocker.py, storage.py) requires
zero external packages; this script is for Phase 3 reporting & visualization.
"""

from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from blocker import REDIRECT, get_blocked_sites

BASE_DIR = Path(__file__).resolve().parent
CHARTS_DIR = BASE_DIR / "charts"
SAMPLE_HOSTS = BASE_DIR / "sample_hosts.txt"


def analyze_hosts(hosts_path: Path = SAMPLE_HOSTS) -> pd.DataFrame:
    """Parse hosts entries into a Pandas DataFrame for analysis."""
    lines = hosts_path.read_text(encoding="utf-8").splitlines()
    records = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split()
        if len(parts) >= 2:
            ip, host = parts[0], parts[1].lower()
            is_redirect = ip == REDIRECT and host != "localhost"
            root = host.removeprefix("www.")
            variant = "www" if host.startswith("www.") else "root"
            records.append(
                {
                    "ip": ip,
                    "host": host,
                    "root_domain": root,
                    "variant": variant if is_redirect else "system",
                    "is_blocked_entry": is_redirect,
                }
            )
    return pd.DataFrame(records)


def generate_charts(hosts_path: Path = SAMPLE_HOSTS) -> list[Path]:
    """Generate Website Blocker summary charts and return saved file paths."""
    CHARTS_DIR.mkdir(exist_ok=True)
    df = analyze_hosts(hosts_path)
    blocked_df = df[df["is_blocked_entry"]]
    saved = []

    # 1. Blocked Entries vs System Entries (Bar Chart)
    counts = pd.Series(
        {
            "Blocked Domain Entries": int(df["is_blocked_entry"].sum()),
            "System / Localhost Entries": int((~df["is_blocked_entry"]).sum()),
        }
    )
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(counts.index, counts.values, color=["#2563eb", "#64748b"], width=0.5)
    ax.set_title("Hosts File Breakdown: Blocked vs System Entries", fontweight="bold")
    ax.set_ylabel("Number of Hosts Entries")
    for bar, val in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.2, str(val), ha="center", fontweight="bold")
    plt.tight_layout()
    p1 = CHARTS_DIR / "hosts_entry_breakdown.png"
    plt.savefig(p1, dpi=150)
    plt.close()
    saved.append(p1)

    # 2. Blocked Domains & Variant Coverage (Horizontal Bar)
    if not blocked_df.empty:
        domain_counts = blocked_df.groupby("root_domain")["variant"].count().sort_values()
        fig, ax = plt.subplots(figsize=(7, max(4, len(domain_counts) * 0.6)))
        bars = ax.barh(domain_counts.index, domain_counts.values, color="#1e40af")
        ax.set_title("Blocked Websites (Root + www. Entries per Domain)", fontweight="bold")
        ax.set_xlabel("Hosts File Entries (127.0.0.1)")
        ax.set_xlim(0, 2.5)
        for bar, val in zip(bars, domain_counts.values):
            ax.text(val + 0.08, bar.get_y() + bar.get_height() / 2, f"{val} entries", va="center")
        plt.tight_layout()
        p2 = CHARTS_DIR / "blocked_domains_coverage.png"
        plt.savefig(p2, dpi=150)
        plt.close()
        saved.append(p2)

    return saved


if __name__ == "__main__":
    df = analyze_hosts()
    sites = get_blocked_sites(SAMPLE_HOSTS.read_text(encoding="utf-8").splitlines())
    print("========== WEBSITE BLOCKER ANALYTICS ==========")
    print(f"Total active hosts lines : {len(df)}")
    print(f"Blocked entries (127.0.0.1): {int(df['is_blocked_entry'].sum())}")
    print(f"Unique blocked domains   : {len(sites)} -> {', '.join(sites)}")
    paths = generate_charts()
    for p in paths:
        print(f"Saved chart: {p}")
