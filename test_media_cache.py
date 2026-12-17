import hashlib
import tempfile
import unittest
from pathlib import Path
from media_cache import cache_path, read_verified, store_verified

class CacheTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data = b"fixture"
        self.m = {"sha1": hashlib.sha1(self.data).hexdigest(), "bytes": len(self.data)}

    def test_miss_and_roundtrip(self):
        self.assertIsNone(read_verified(self.tmp.name, self.m))
        store_verified(self.tmp.name, self.m, self.data)
        self.assertEqual(read_verified(self.tmp.name, self.m), self.data)

    def test_invalid_data_rejected(self):
        with self.assertRaises(ValueError):
            store_verified(self.tmp.name, self.m, b"bad")

    def test_corrupt_cache_not_used(self):
        store_verified(self.tmp.name, self.m, self.data)
        cache_path(self.tmp.name, self.m).write_bytes(b"corrupt")
        self.assertIsNone(read_verified(self.tmp.name, self.m))

    def test_manifest_length_mismatch(self):
        store_verified(self.tmp.name, self.m, self.data)
        self.assertIsNone(read_verified(self.tmp.name, {**self.m, "bytes": 99}))

    def test_invalid_digest(self):
        with self.assertRaises(ValueError):
            cache_path(self.tmp.name, {"sha1": "../escape"})

if __name__ == "__main__":
    unittest.main()
