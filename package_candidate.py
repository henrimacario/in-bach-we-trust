"""Package the exact tested static build. Does not deploy a site."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

def package(dist, output, commit):
    dist, output = Path(dist), Path(output)
    editorial = json.loads((dist / "acervo-status.json").read_text(encoding="utf-8"))
    media = json.loads((dist / "midias-status.json").read_text(encoding="utf-8"))
    if editorial["catalogued"] != 207 or editorial["movements"] != 1413:
        raise ValueError("Inventário principal divergente")
    if len(media) != 12 or not all(item["verificado"] is True for item in media):
        raise ValueError("Mídias não verificadas")
    expected_media = {"bwv140-"+str(i)+".ogg" for i in range(1,8)} | {"bwv1.jpg","bwv29.jpg","bwv56.jpg","bwv140.jpg","bwv147-10.ogg"}
    if {item["arquivo"] for item in media} != expected_media:
        raise ValueError("Inventário de arquivos de mídia divergente")
    # O prepare.py já valida tamanho e SHA-1. Rejeitar um relatório sem os arquivos.
    for name in expected_media:
        path = dist / "media" / name
        if not path.is_file() or path.is_symlink() or path.stat().st_size == 0:
            raise ValueError("Mídia ausente: " + name)
    if not (dist / "index.html").is_file():
        raise ValueError("Site sem página inicial")
    output.mkdir(parents=True, exist_ok=True)
    files = []
    archive = output / "in-bach-we-trust.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(dist.rglob("*")):
            if path.is_symlink():
                raise ValueError("Link simbólico inesperado")
            if path.is_file():
                rel = path.relative_to(dist).as_posix()
                data = path.read_bytes()
                files.append({"path": rel, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
                z.writestr(rel, data)
    report = {
        "commit": commit,
        "archive": archive.name,
        "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "main_works": 207, "supplementary_works": 2,
        "main_movements": 1413, "supplementary_movements": 17,
        "verified_media": 12,
        "scope": "Pacote estático do build testado; não é hospedagem privada nem certificação de reprodução remota.",
        "files": files
    }
    (output / "manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print("CANDIDATE_PACKAGE "+json.dumps({k:v for k,v in report.items() if k!="files"},ensure_ascii=False))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--commit", required=True)
    args=parser.parse_args()
    package(args.dist,args.output,args.commit)
