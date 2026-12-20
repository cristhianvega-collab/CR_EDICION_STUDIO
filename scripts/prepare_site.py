#!/usr/bin/env python3
"""Create a clean GitHub Pages folder and inject the repository's real URLs."""
from __future__ import annotations
import argparse, json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ["index.html", "editor.html", "portal.html", "manifest.webmanifest", "service-worker.js", "version.json", "ABRIR_CR_EDICION.bat", "ABRIR_EDITOR.bat", "INICIO_RAPIDO.txt", "privacidad.html"]
DIRS = ["icons", "assets"]

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="GitHub repository in owner/name format")
    parser.add_argument("--output", default="site")
    args = parser.parse_args()
    if "/" not in args.repo:
        raise SystemExit("Repositorio inválido. Usa owner/nombre-repositorio.")
    owner, repo = args.repo.split("/", 1)
    out = (ROOT / args.output).resolve()
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    for name in FILES:
        src = ROOT / name
        if not src.is_file(): raise SystemExit(f"Falta el archivo requerido: {name}")
        shutil.copy2(src, out / name)
    for name in DIRS:
        src = ROOT / name
        if not src.is_dir(): raise SystemExit(f"Falta la carpeta requerida: {name}")
        shutil.copytree(src, out / name)
    (out / ".nojekyll").write_text("", encoding="utf-8")
    site_url = f"https://{owner}.github.io/" if repo.lower() == f"{owner.lower()}.github.io" else f"https://{owner}.github.io/{repo}/"
    release_url = f"https://github.com/{owner}/{repo}/releases/latest/download/CR_EDICION_STUDIO.zip"
    meta_path = out / "version.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta["repositoryUrl"] = f"https://github.com/{owner}/{repo}"
    meta["siteUrl"] = site_url
    meta["downloadUrl"] = release_url
    meta["appUrl"] = site_url + "#media"
    meta["portalUrl"] = site_url + "#inicio"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    index_path = out / "index.html"
    html = index_path.read_text(encoding="utf-8")
    html = html.replace('<meta property="og:image" content="./assets/cr-edicion-emblema.webp">', f'<meta property="og:image" content="{site_url}assets/cr-edicion-emblema.webp">')
    html = html.replace('<meta property="og:type" content="website">', f'<meta property="og:type" content="website">\n<meta property="og:url" content="{site_url}">')
    index_path.write_text(html, encoding="utf-8")
    (out / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    (out / "sitemap.xml").write_text(f"""<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\"><url><loc>{site_url}</loc></url></urlset>\n""", encoding="utf-8")
    print(f"Sitio listo: {out}")
    print(f"URL esperada: {site_url}")
    print(f"Descarga Release: {release_url}")

if __name__ == "__main__": main()
