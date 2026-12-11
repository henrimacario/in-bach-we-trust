import copy
import unittest
from complete_bwv147 import assemble, SOURCE_URL

class Complete147Test(unittest.TestCase):
    def setUp(self):
        self.research = {
            "id": 147, "status": "research_only", "librettist": "Autor", "occasion": "Ocasião",
            "overview": "Contexto", "version": "Versão", "bible": ["Referência"],
            "sources": [{"title": "Fonte", "url": "https://example.org/source"}],
            "recording": {"performer": "Grupo", "conductor": "Regente", "url": "https://example.org/recording"},
            "movements": [
                {"number": i, "title": f"Título {i}", "form": "Forma", "voices": "Voz",
                 "analysis": "Comentário", "listen": "Escuta", "pt": "Tradução", "en": "Translation"}
                for i in range(1, 11)
            ],
        }
        self.candidate = {
            "id": 147, "stage": "source_candidate_only", "source": SOURCE_URL, "sha256": "a" * 64,
            "movements": [
                {"number": str(i), "originals": [{"language": "de", "text": f"Título {i}. Texto."}]}
                for i in range(1, 11)
            ],
        }

    def test_assemble(self):
        result = assemble(self.research, self.candidate)
        self.assertEqual(result[0]["status"], "draft")
        self.assertEqual(len(result[0]["study"]["movements"]), 10)
        self.assertEqual(result[0]["study"]["movements"][0]["de"], "Título 1. Texto.")
        self.assertNotIn("de", self.research["movements"][0])

    def test_invalid_version(self):
        candidate = copy.deepcopy(self.candidate)
        candidate["movements"].pop()
        with self.assertRaises(ValueError):
            assemble(self.research, candidate)

    def test_wrong_incipit(self):
        candidate = copy.deepcopy(self.candidate)
        candidate["movements"][0]["originals"][0]["text"] = "Outro começo"
        with self.assertRaises(ValueError):
            assemble(self.research, candidate)

    def test_wrong_source(self):
        candidate = copy.deepcopy(self.candidate)
        candidate["source"] = "https://example.org/"
        with self.assertRaises(ValueError):
            assemble(self.research, candidate)

    def test_wrong_language(self):
        candidate = copy.deepcopy(self.candidate)
        candidate["movements"][0]["originals"][0]["language"] = "en"
        with self.assertRaises(ValueError):
            assemble(self.research, candidate)

if __name__ == "__main__":
    unittest.main()
