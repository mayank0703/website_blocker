# Website Blocker

A beginner-friendly Python utility for local domain control on Windows, built around Python's standard library (`pathlib`, `shutil`, `re`) with automatic `hosts.bak` backups before every edit.

**Project Team:** Sujal (2601730246) · Mayank Bodwal (2601730239) · Krishav raj (2601730210)

---

## Project Structure

```text
website_blocker/
├── main.py             # Interactive 5-option CLI menu
├── blocker.py          # Core domain cleaning, validation, block/unblock logic
├── storage.py          # Safe Windows hosts file read/write + hosts.bak backup
├── tests.py            # 16 unit/integration tests (standard library unittest)
├── sample_hosts.txt    # Sample hosts file with blocked entries
├── analytics.py        # Optional Phase 3 hosts analysis & chart generator
├── charts/             # Generated PNG charts
└── README.md           # Documentation & execution steps
```

## Core Features

1. **Block a website** — Normalizes input (strips `https://`, `www.`, paths), validates the domain, and writes both `<domain>` and `www.<domain>` pointing to `127.0.0.1` without duplicates.
2. **Unblock a website** — Removes both root and `www.` redirect entries for the given domain.
3. **View blocked sites** — Lists all unique blocked domains sorted alphabetically, while ignoring `127.0.0.1 localhost`.
4. **Unblock everything** — Clears all blocked domain redirects (with confirmation) while preserving `localhost` and system comments.
5. **Safe file edits** — Automatically creates `hosts.bak` via `shutil.copy2` before writing to `C:\Windows\System32\drivers\etc\hosts`.


  ## Contributors

| Name | Roll Number | GitHub |
|---|---|---|
| Mayank Bodwal | 2601730239 | [@mayank0703](https://github.com/mayank0703) |
| Sujal Choudhary | 2601730246 | [@i-amsujal](https://github.com/i-amsujal) |
| Krishav | 2601730210 | [@krishav4raj-boop](https://github.com/krishav4raj-boop) |
  ```

## How to Run on Windows

1. **Install Python** from [python.org](https://www.python.org) (tick **"Add to PATH"**).
2. **Open Command Prompt / PowerShell as Administrator** (Administrator rights are required to edit the Windows `hosts` file).
3. **Navigate to the project folder and launch:**
   ```bash
   cd website_blocker
   python main.py
   ```
   > **Note:** The core application (`main.py`, `blocker.py`, `storage.py`) requires **0 external pip packages**.

---

## Running Tests & Analytics

- **Run the test suite** (uses a temporary mock `hosts` file, safe without Admin rights):
  ```bash
  python tests.py


- **Generate Phase 3 charts** (requires `pandas` and `matplotlib`):
  ```bash
  python analytics.py
  ```

