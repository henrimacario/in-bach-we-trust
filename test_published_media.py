import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from published_media import recover, KEY, DIGEST, SIZE, BASES

MANIFEST = {"sha1": DIGEST, "bytes": SIZE, "license": "CC0 1.0"}

class Response:
    def __init__(self, url, data=b"fixture"):
        self.url, self.data = url, data
    def geturl(self):
        return self.url
    def read(self, size):
        return self.data[:size]
    def __enter__(self):
        return self
    def __exit__(self, *args):
        pass

class PublishedMediaTest(unittest.TestCase):
    def test_allowlist_and_license(self):
        def forbidden(*args, **kwargs):
            self.fail("unexpected network access")
        self.assertIsNone(recover("other.ogg", MANIFEST, forbidden))
        self.assertIsNone(recover(KEY, {**MANIFEST,"license":"unknown"}, forbidden))
        self.assertIsNone(recover(KEY, {**MANIFEST,"bytes":1}, forbidden))

    def test_valid_copy(self):
        with patch("published_media.valid", return_value=True):
            self.assertEqual(recover(KEY, MANIFEST, lambda req, **kw: Response(req.full_url)),
                             (b"fixture", BASES[0]+KEY))

    def test_invalid_copy(self):
        self.assertIsNone(recover(KEY, MANIFEST, lambda req, **kw: Response(req.full_url)))

    def test_redirect_rejected(self):
        with patch("published_media.valid", return_value=True):
            self.assertIsNone(recover(KEY, MANIFEST, lambda req, **kw: Response("https://other.example/media")))

    def test_404_uses_other_project_path(self):
        calls=[]
        def opener(req, **kw):
            calls.append(req.full_url)
            if len(calls)==1:
                raise HTTPError(req.full_url,404,"missing",{},None)
            return Response(req.full_url)
        with patch("published_media.valid", return_value=True):
            self.assertEqual(recover(KEY, MANIFEST, opener)[1], BASES[1]+KEY)
        self.assertEqual(len(calls),2)

    def test_429_no_retry(self):
        calls=[]
        def opener(req, **kw):
            calls.append(req.full_url)
            raise HTTPError(req.full_url,429,"limited",{},None)
        self.assertIsNone(recover(KEY, MANIFEST, opener))
        self.assertEqual(len(calls),1)

if __name__ == "__main__":
    unittest.main()
