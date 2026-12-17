import unittest
from audit_embedding import classify

class EmbedAuditTests(unittest.TestCase):
    def test_positive_is_not_playback(self):
        self.assertEqual(classify('{"playabilityStatus":{"status":"OK","playableInEmbed":true}}')["status"],"positive_signal_not_playback")
    def test_explicit_embed_restriction(self):
        self.assertEqual(classify('{"playabilityStatus":{"status":"UNPLAYABLE","playableInEmbed":false,"reason":"restricted"}}')["status"],"embed_restriction_signal")
    def test_context_restriction(self):
        self.assertEqual(classify('ytInitialPlayerResponse = {"playabilityStatus":{"status":"LOGIN_REQUIRED","reason":"login"}};')["status"],"provider_restriction_or_context_signal")
    def test_inconclusive(self):
        self.assertEqual(classify('<html>Video unavailable</html>')["status"],"inconclusive")
