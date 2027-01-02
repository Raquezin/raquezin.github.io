"""Check the generated Hugo site without making network requests."""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

SITE = "https://raquezin.github.io/"
UNSUPPORTED = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff",
               ".avif", ".heic", ".heif", ".ico", ".jxl", ".apng"}


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for key in ("href", "src", "poster"):
            if key in attrs:
                self.urls.append(attrs[key])
        if tag == "meta" and (attrs.get("property") == "og:image" or
                              attrs.get("name") == "twitter:image"):
            self.urls.append(attrs.get("content"))
        for candidate in attrs.get("srcset", "").split(","):
            if candidate.strip():
                self.urls.append(candidate.split()[0])


def check_links(root):
    pages = {path: Page(path) for path in root.rglob("*.html")}
    if root / "index.html" not in pages:
        yield "Missing site homepage"
    for path, page in pages.items():
        base = urljoin(SITE, path.relative_to(root).as_posix())
        for url in page.urls:
            if not url:
                yield f"{path}: empty URL"
                continue
            target = urlsplit(urljoin(base, url))
            if target.hostname != urlsplit(SITE).hostname:
                continue
            dest = (root / unquote(target.path).lstrip("/")).resolve()
            if dest.is_dir():
                dest = dest / "index.html"
            if not dest.is_relative_to(root) or not dest.is_file():
                yield f"{path}: missing target {url}"
            elif dest in pages and target.fragment and unquote(target.fragment) not in pages[dest].ids:
                yield f"{path}: missing anchor {url}"


def check_webp(path):
    data = path.read_bytes()
    if (data[:4] != b"RIFF" or data[8:12] != b"WEBP" or
            int.from_bytes(data[4:8], "little") + 8 != len(data)):
        return "invalid WebP header"
    # RIFF chunks have an eight-byte header and even-byte padding.
    offset = 12
    has_pixels = False
    while offset < len(data):
        tag = data[offset:offset + 4]
        size = int.from_bytes(data[offset + 4:offset + 8], "little")
        if tag in (b"EXIF", b"ICCP", b"XMP "):
            return f"remove {tag.decode().strip()} metadata"
        if tag in (b"VP8 ", b"VP8L", b"ANMF") and size:
            has_pixels = True
        offset += 8 + size + size % 2
    if offset != len(data) or not has_pixels:
        return "invalid WebP chunks"


def check_images(root):
    for path in root.rglob("*"):
        ext = path.suffix.lower()
        if ext in UNSUPPORTED:
            yield f"{path}: use WebP for raster images"
        elif ext == ".webp":
            error = check_webp(path)
            if error:
                yield f"{path}: {error}"
        elif ext == ".svg" and ElementTree.parse(path).find(".//{*}metadata") is not None:
            yield f"{path}: remove SVG metadata"


if __name__ == "__main__":
    output = Path(sys.argv[1] if len(sys.argv) > 1 else "public").resolve()
    errors = list(check_links(output))
    for directory in (Path("assets"), Path("static"), Path("content"), output):
        errors.extend(check_images(directory))
    if errors:
        sys.exit("\n".join(errors))
    print("Internal links, anchors, image references and image metadata passed.")
