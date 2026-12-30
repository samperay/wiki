"""Keep legacy wiki URLs working while leaving the Markdown sources intact."""
from collections import Counter
from html import escape
from pathlib import Path
import posixpath
import json
from urllib.parse import urlsplit

from mkdocs.exceptions import PluginError

REDIRECTS = json.loads(Path(__file__).with_name("redirects.json").read_text(encoding="utf-8"))


def on_nav(nav, *, config, files):
    """Compare physical documents with the resolved MkDocs menu before deployment."""
    pages = {f.src_uri for f in files.documentation_pages() if f.inclusion.is_in_nav()}
    listed = Counter(p.file.src_uri for p in nav.pages)
    missing = sorted(pages - listed.keys())
    duplicates = sorted(p for p, count in listed.items() if count > 1)
    def links(items):
        for item in items:
            if item.is_section:
                yield from links(item.children)
            elif item.is_link:
                yield item

    invalid = [link.url for link in links(nav.items) if urlsplit(link.url).path.endswith(".md")
               and not urlsplit(link.url).netloc]
    if missing or duplicates or invalid:
        raise PluginError(f"Check mkdocs.yml nav. Unlisted: {missing}, repeated: {duplicates}, missing: {invalid}")
    for old, target in REDIRECTS.items():
        if route(old) in {route(p) for p in pages} or (not urlsplit(target).netloc and urlsplit(target).path not in pages):
            raise PluginError(f"Review legacy route {old} -> {target}")
    return nav


def route(source):
    path = source.removesuffix(".md")
    return posixpath.dirname(path) if posixpath.basename(path) == "index" else path


def on_post_build(*, config):
    """Keep old page URLs and fragment bookmarks out of the search index."""
    for old, target in REDIRECTS.items():
        folder = route(old)
        dest = Path(config.site_dir, folder, "index.html")
        script = ""
        if not urlsplit(target).netloc:
            path, sep, anchor = target.partition("#")
            target = posixpath.relpath(route(path), folder) + "/" + sep + anchor
            # Preserve query strings and hashes only on same-site redirects.
            script = ('<script>const u=new URL(' + json.dumps(target) +
                      ',location.href);u.search=location.search;'
                      'if(!u.hash)u.hash=location.hash;location.replace(u.href)</script>')
        url = escape(target, quote=True)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="robots" content="noindex">' + script +
            f'<meta http-equiv="refresh" content="0;url={url}">'
            f'<title>Page moved</title><a href="{url}">Continue to the reference</a></html>',
            encoding="utf-8",
        )
