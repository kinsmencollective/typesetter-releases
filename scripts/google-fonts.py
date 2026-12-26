#!/usr/bin/env python3
"""Maakt google-fonts.json: alle Google Fonts voor de Google Fonts-pagina in Typesetter.

Bron: de officiële Google Fonts-API (sleutel in GOOGLE_FONTS_API_KEY). De licentie per familie komt uit de openbare
verzameling google/fonts op GitHub (mappen ofl, apache en ufl). Alleen de standaardbibliotheek van Python.

    GOOGLE_FONTS_API_KEY=... python3 scripts/google-fonts.py google-fonts.json
    python3 scripts/google-fonts.py uit.json --from-files popularity.json date.json vf.json   (om te testen)
"""
import datetime
import json
import os
import re
import sys
import urllib.request

API = "https://www.googleapis.com/webfonts/v1/webfonts"
BASE = "https://fonts.gstatic.com/s/"


def fetch(url, headers=None):
    request = urllib.request.Request(url, headers={"User-Agent": "typesetter-catalog", **(headers or {})})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def api(key, **params):
    query = "&".join(f"{k}={v}" for k, v in {"key": key, **params}.items())
    return fetch(f"{API}?{query}")["items"]


def licenses():
    """Familienaam (alleen letters en cijfers, klein) -> OFL, Apache of UFL. Leeg als GitHub niet bereikbaar is."""
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    result = {}
    try:
        root = fetch("https://api.github.com/repos/google/fonts/git/trees/main", headers)
        for entry in root["tree"]:
            label = {"ofl": "OFL", "apache": "Apache", "ufl": "UFL"}.get(entry["path"])
            if not label:
                continue
            for item in fetch(entry["url"], headers)["tree"]:
                if item["type"] == "tree":
                    result[item["path"]] = label
    except Exception as error:  # Zonder licenties is de lijst nog bruikbaar.
        print(f"licenties niet gelezen: {error}", file=sys.stderr)
    return result


def short(url):
    url = url.replace("http://", "https://", 1)
    return url[len(BASE):] if url.startswith(BASE) else url


def build(popular, by_date, variable, license_map):
    newest = {item["family"]: index for index, item in enumerate(by_date)}
    axes = {item["family"]: [axis["tag"] for axis in item.get("axes", [])] for item in variable}
    families = []
    for index, item in enumerate(popular):
        name = item["family"]
        files = item.get("files", {})
        family = {
            "n": name,
            "c": item.get("category", ""),
            "v": item.get("version", ""),
            "p": index,
            "d": newest.get(name, len(by_date)),
            "s": [{"k": variant, "u": short(files[variant])} for variant in item.get("variants", []) if variant in files],
        }
        key = re.sub(r"[^a-z0-9]", "", name.lower())
        if key in license_map:
            family["l"] = license_map[key]
        if item.get("menu"):
            family["m"] = short(item["menu"])
        if axes.get(name):
            family["a"] = axes[name]
        if family["s"]:
            families.append(family)
    return {
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base": BASE,
        "families": families,
    }


def main():
    out = sys.argv[1]
    if "--from-files" in sys.argv:
        paths = sys.argv[sys.argv.index("--from-files") + 1:]
        popular, by_date, variable = (json.load(open(p))["items"] for p in paths)
        license_map = {}
    else:
        key = os.environ.get("GOOGLE_FONTS_API_KEY", "")
        if not key:
            sys.exit("GOOGLE_FONTS_API_KEY ontbreekt")
        popular = api(key, sort="popularity")
        by_date = api(key, sort="date")
        variable = api(key, capability="VF")
        license_map = licenses()
    catalog = build(popular, by_date, variable, license_map)
    if len(catalog["families"]) < 100 and "--from-files" not in sys.argv:
        sys.exit(f"maar {len(catalog['families'])} families; lijst niet bijgewerkt")
    with open(out, "w") as handle:
        json.dump(catalog, handle, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(catalog['families'])} families, {sum(len(f['s']) for f in catalog['families'])} bestanden, "
          f"{sum(1 for f in catalog['families'] if 'l' in f)} met licentie")


if __name__ == "__main__":
    main()
