"""
tests.py - Phase 4 Test Suite for Website Blocker.

Tests valid, invalid, and boundary inputs plus exception handling
(PermissionError, FileNotFoundError, ValueError) using a temporary
hosts file so the real Windows hosts file is never modified.

Run: python tests.py
"""

import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import blocker
import storage


class TestCleanAndValidate(unittest.TestCase):
    """Valid, invalid, and boundary tests for clean_site & is_valid_site."""

    def test_clean_plain_domain(self):
        self.assertEqual(blocker.clean_site("youtube.com"), "youtube.com")

    def test_clean_strips_protocol_www_and_path(self):
        self.assertEqual(
            blocker.clean_site("  HTTPS://www.Youtube.com/watch?v=123  "),
            "youtube.com",
        )

    def test_valid_domains(self):
        for domain in ("youtube.com", "sub.domain.co.uk", "a-b.org", "x.io"):
            with self.subTest(domain=domain):
                self.assertTrue(blocker.is_valid_site(domain))

    def test_invalid_empty_and_whitespace(self):
        for bad in ("", "   ", "https://"):
            with self.subTest(bad=bad):
                self.assertFalse(blocker.is_valid_site(bad))

    def test_invalid_localhost_and_ip(self):
        for bad in ("localhost", "127.0.0.1", "no_tld", "-bad.com", "bad-.com"):
            with self.subTest(bad=bad):
                self.assertFalse(blocker.is_valid_site(bad))

    def test_boundary_max_domain_length(self):
        too_long = ("a" * 250) + ".com"
        self.assertFalse(blocker.is_valid_site(too_long))


class TestBlockUnblockOperations(unittest.TestCase):
    """Tests for block_site, unblock_site, get_blocked_sites, clear_all_blocks."""

    def setUp(self):
        self.base_lines = [
            "# Windows hosts",
            "127.0.0.1 localhost",
            "::1 localhost",
        ]

    def test_block_adds_root_and_www(self):
        updated, added = blocker.block_site("youtube.com", self.base_lines)
        self.assertEqual(added, ["youtube.com", "www.youtube.com"])
        self.assertIn("127.0.0.1 youtube.com", updated)
        self.assertIn("127.0.0.1 www.youtube.com", updated)

    def test_block_skips_duplicates(self):
        lines, _ = blocker.block_site("reddit.com", self.base_lines)
        lines2, added2 = blocker.block_site("https://www.reddit.com/r/python", lines)
        self.assertEqual(added2, [])
        self.assertEqual(lines, lines2)

    def test_block_invalid_raises_value_error(self):
        with self.assertRaises(ValueError):
            blocker.block_site("not a valid site", self.base_lines)

    def test_unblock_removes_both_variants(self):
        lines, _ = blocker.block_site("instagram.com", self.base_lines)
        updated, removed = blocker.unblock_site("instagram.com", lines)
        self.assertEqual(removed, 2)
        self.assertNotIn("127.0.0.1 instagram.com", updated)
        self.assertNotIn("127.0.0.1 www.instagram.com", updated)

    def test_unblock_preserves_localhost(self):
        lines, _ = blocker.block_site("twitter.com", self.base_lines)
        updated, _ = blocker.unblock_site("twitter.com", lines)
        self.assertIn("127.0.0.1 localhost", updated)

    def test_get_blocked_sites_sorted_unique_and_no_localhost(self):
        lines, _ = blocker.block_site("youtube.com", self.base_lines)
        lines, _ = blocker.block_site("facebook.com", lines)
        self.assertEqual(
            blocker.get_blocked_sites(lines),
            ["facebook.com", "youtube.com"],
        )

    def test_clear_all_blocks_keeps_localhost_and_comments(self):
        lines, _ = blocker.block_site("youtube.com", self.base_lines)
        lines, _ = blocker.block_site("reddit.com", lines)
        updated, removed = blocker.clear_all_blocks(lines)
        self.assertEqual(removed, 4)
        self.assertEqual(updated, self.base_lines)


class TestStorageAndExceptions(unittest.TestCase):
    """Tests for storage.py backup/write and exception handling."""

    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp(prefix="wb_test_"))
        self.hosts = self.tmp_dir / "hosts"
        self.backup = self.tmp_dir / "hosts.bak"
        self.hosts.write_text("127.0.0.1 localhost\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_read_and_backup_write(self):
        lines = storage.read_hosts(self.hosts)
        lines, _ = blocker.block_site("youtube.com", lines)
        storage.backup_and_write(lines, self.hosts, self.backup)

        self.assertTrue(self.backup.exists())
        self.assertEqual(
            self.backup.read_text(encoding="utf-8"),
            "127.0.0.1 localhost\n",
        )
        new_lines = storage.read_hosts(self.hosts)
        self.assertIn("youtube.com", blocker.get_blocked_sites(new_lines))

    def test_missing_hosts_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            storage.read_hosts(self.tmp_dir / "missing_hosts")

    def test_permission_error_propagates_cleanly(self):
        with patch.object(Path, "write_text", side_effect=PermissionError("Access denied")):
            with self.assertRaises(PermissionError):
                storage.backup_and_write(["127.0.0.1 localhost"], self.hosts, self.backup)


if __name__ == "__main__":
    print("========== WEBSITE BLOCKER TEST SUITE ==========")
    unittest.main(verbosity=2)
