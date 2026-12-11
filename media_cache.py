"""Cache de arquivos de mídia, sempre verificados por tamanho e SHA-1 do manifesto."""
import hashlib
import re
import tempfile
from pathlib import Path

def cache_path(directory, manifest):
    digest = manifest["sha1"]
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{40}", digest):
        raise ValueError("SHA-1 de manifesto inválido")
    return Path(directory) / digest

def valid(data, manifest):
    return len(data) == manifest["bytes"] and hashlib.sha1(data).hexdigest() == manifest["sha1"]

def read_verified(directory, manifest):
    path = cache_path(directory, manifest)
    if not path.is_file():
        return None
    data = path.read_bytes()
    return data if valid(data, manifest) else None

def store_verified(directory, manifest, data):
    if not valid(data, manifest):
        raise ValueError("Mídia inválida: cache recusado")
    path = cache_path(directory, manifest)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Arquivo temporário no mesmo sistema de arquivos para substituição atômica.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        tmp = Path(handle.name)
        handle.write(data)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
