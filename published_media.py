"""Recuperação restrita de mídia CC0 previamente distribuída pelo próprio projeto.

Não usa espelhos de terceiros, não altera o manifesto, não tenta contornar
limites do fornecedor original. Aceita somente a cópia binária verificada.
"""
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from media_cache import valid

BASES = (
    "https://henrimacario.github.io/in-bach-we-trust/beta/media/",
    "https://henrimacario.github.io/in-bach-we-trust/media/",
)
KEY = "bwv147-10.ogg"
DIGEST = "42f9cd90c3228fa480ada72ba17040339e3aa8ba"
SIZE = 3726571

def recover(key, manifest, opener=urlopen):
    if (key != KEY or manifest.get("sha1") != DIGEST
            or manifest.get("bytes") != SIZE
            or manifest.get("license") != "CC0 1.0"):
        return None
    for base in BASES:
        url = base + KEY
        try:
            request = Request(url, headers={
                "User-Agent": "InBachWeTrust/0.1 (verified reuse of project-owned distribution)"
            })
            with opener(request, timeout=20) as response:
                if response.geturl() != url:
                    return None
                data = response.read(SIZE + 1)
            if valid(data, manifest):
                return data, url
            return None
        except HTTPError as exc:
            if exc.code == 404:
                continue
            return None
        except (URLError, TimeoutError, OSError):
            return None
    return None
