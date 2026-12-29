# /// script
# requires-python = ">=3.11"
# dependencies = ["huggingface_hub>=1.0,<2"]
# ///
"""Inventory, download, then optionally mirror public files to a NEW private HF dataset."""

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path, PurePosixPath
from urllib.parse import urlencode
from urllib.request import urlopen

DOI = "doi:10.82201/RVQGUG"
SITE = "https://dataverse.bsc.es"
META = (
    SITE
    + "/api/datasets/:persistentId/versions/:latest-published?"
    + urlencode({"persistentId": DOI})
)


def manifest(version):
    records = []
    seen = set()
    for entry in version["files"]:
        item = entry["dataFile"]
        if (
            entry.get("restricted")
            or item.get("restricted")
            or entry.get("embargo")
            or item.get("embargo")
        ):
            raise ValueError(
                "El conjunto contiene archivos restringidos o con embargo. Revisar permisos."
            )
        # Dataverse stores the checksum of the original upload for ingested tables.
        name = item.get("originalFileName") or item["filename"]
        rel = PurePosixPath(entry.get("directoryLabel") or "") / name
        if (
            PurePosixPath(name).name != name
            or rel.is_absolute()
            or ".." in rel.parts
            or any(c in str(rel) for c in "\\:\n\r")
            or any(p.startswith(".") for p in rel.parts)
            or str(rel).casefold() in seen
        ):
            raise ValueError("Ruta de archivo no segura o duplicada")
        seen.add(str(rel).casefold())
        checksum = item["checksum"]
        algo = checksum["type"].lower().replace("-", "")
        if algo not in {"md5", "sha1", "sha256", "sha512"}:
            raise ValueError("Algoritmo de comprobación no admitido")
        size = int(item.get("originalFileSize") or item["filesize"])
        records.append(
            {
                "file": str(rel),
                "bytes": size,
                "algorithm": algo,
                "checksum": checksum["value"].lower(),
                "id": int(item["id"]),
            }
        )
    if not records:
        raise ValueError("No se encontraron archivos publicados")
    return records


def valid(path, rec):
    if not path.is_file() or path.stat().st_size != rec["bytes"]:
        return False
    with path.open("rb") as f:
        return hashlib.file_digest(f, rec["algorithm"]).hexdigest() == rec["checksum"]


def download(rec, folder):
    path = folder / rec["file"]
    if not path.resolve().is_relative_to(folder.resolve()) or path.is_symlink():
        raise ValueError("Ruta fuera del destino")
    if valid(path, rec):
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(folder).free < rec["bytes"]:
        raise OSError("Espacio local insuficiente")
    part = path.with_name("." + path.name + ".part")
    if part.is_symlink():
        raise ValueError("Archivo temporal no seguro")
    with (
        urlopen(f"{SITE}/api/access/datafile/{rec['id']}?format=original", timeout=180) as src,
        part.open("wb") as dest,
    ):
        shutil.copyfileobj(src, dest, 1024 * 1024)
    if not valid(part, rec):
        raise ValueError(f"Tamaño o checksum incorrecto para {rec['file']}. Se detuvo la carga.")
    part.replace(path)


def upload(root, records, repo):
    from huggingface_hub import HfApi

    api = HfApi()
    if "/" not in repo:
        repo = f"{api.whoami()['name']}/{repo}"
    paths = [
        "README.md",
        "dataverse.json",
        "manifest.json",
        *["original/" + r["file"] for r in records],
    ]
    local = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    if local != set(paths) or any(p.is_symlink() for p in root.rglob("*")):
        raise ValueError("Carpeta con archivos inesperados. Usar un destino vacío.")
    api.create_repo(repo_id=repo, repo_type="dataset", private=True, exist_ok=False)
    if not api.repo_info(repo_id=repo, repo_type="dataset").private:
        raise ValueError("El repositorio no es privado")
    api.upload_folder(
        repo_id=repo, repo_type="dataset", folder_path=str(root), commit_message=f"Import {DOI}"
    )
    remote = {
        p.path: p.size
        for p in api.list_repo_tree(repo_id=repo, repo_type="dataset", recursive=True)
        if hasattr(p, "size")
    }
    if any(remote.get(p) != (root / p).stat().st_size for p in paths):
        raise ValueError("Verificar la carga. Faltan archivos o difieren los tamaños.")
    print(f"https://huggingface.co/datasets/{repo}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path("data/raw/bsc-rvqgug"))
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--version", help="Detener si cambió la versión revisada en Dataverse")
    parser.add_argument("--upload", metavar="REPO_PRIVADO_NUEVO")
    parser.add_argument("--rights-confirmed", action="store_true")
    args = parser.parse_args()
    if args.upload and not args.rights_confirmed:
        parser.error("Revisa la licencia y los derechos de copia antes de usar --rights-confirmed.")
    if args.upload and not args.version:
        parser.error("Indica con --version la edición para la que se revisaron los derechos.")
    with urlopen(META, timeout=60) as response:
        data = json.load(response)["data"]
    v = f"{int(data['versionNumber'])}.{int(data['versionMinorNumber'])}"
    if args.version and args.version != v:
        parser.error("Cambió la versión del conjunto. Volver a revisar los términos.")
    title = next(
        f["value"] for f in data["metadataBlocks"]["citation"]["fields"] if f["typeName"] == "title"
    )
    terms = data.get("license") or data.get("termsOfUse") or "Consultar en Dataverse"
    print(title, "· versión", v, "· licencia", terms)
    print(
        "Condiciones:",
        data.get("termsOfAccess") or "Ver ficha",
        SITE + "/dataset.xhtml?persistentId=" + DOI,
    )
    records = manifest(data)
    print(len(records), "archivos,", sum(r["bytes"] for r in records), "bytes")
    for rec in records[:15]:
        print(rec["file"], rec["bytes"])
    if not (args.download or args.upload):
        return
    os.umask(0o077)
    root = args.dir / f"v{v}"
    root.mkdir(parents=True, exist_ok=True)
    if root.is_symlink() or (root / "original").is_symlink():
        raise ValueError("Directorio no seguro")
    for rec in records:
        download(rec, root / "original")
    for filename, payload in [("dataverse.json", data), ("manifest.json", records)]:
        path = root / filename
        if path.is_symlink():
            raise ValueError("Metadatos no seguros")
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    card = root / "README.md"
    if card.is_symlink():
        raise ValueError("README no seguro")
    card.write_text(
        f"# {title}\n\nFuente original [Dataverse BSC](https://doi.org/10.82201/RVQGUG), versión {v}.\n\n{data.get('citation', '')}\n\nLicencia y condiciones de origen en dataverse.json. Los archivos de original/ se conservan sin modificar.\n",
        encoding="utf-8",
    )
    print("Copia local verificada", root)
    if args.upload:
        upload(root, records, args.upload)


if __name__ == "__main__":
    main()
