"""Keep legacy wiki URLs working while leaving the Markdown sources intact."""
from collections import Counter
from html import escape
from pathlib import Path
import posixpath
import re
from urllib.parse import urlsplit

from mkdocs.exceptions import PluginError

BASH = "linux/bashscripting.md"
INTERVIEW = "career/devops-sre-interviews.md"
# Virtual old paths -> existing documents, sections or maintained references.
REDIRECTS = {
    "linux/scripting/overview.md": BASH,
    "linux/scripting/faq.md": BASH + "#interview-questions_1",
    "linux/scripting/hackerrank.md": BASH + "#hackerrank",
    "networking/fundamentals/dns-resolution.md": INTERVIEW + "#74-dns-resolution",
    "networking/fundamentals/tcp-connection-lifecycle.md": INTERVIEW + "#75-tcp-and-ports",
    "networking/backend-protocols/quic-http3.md": "sysdesign/components.md#http3-2020",
    "networking/backend-protocols/grpc-protobuf.md": "https://grpc.io/docs/what-is-grpc/introduction/",
    "networking/backend-protocols/realtime-communication.md": "https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API",
}
# These relative links originated in three documents merged into one.
BASH_LINKS = {
    "overview.md": "#bash-overview",
    "faq.md": "#interview-questions_1",
    "hackerrank.md": "#hackerrank",
    "../admin/basics.md": "admin/basics.md",
    "../admin/troubleshooting.md": "admin/troubleshooting.md",
}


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
        if old in pages or (not urlsplit(target).netloc and urlsplit(target).path not in pages):
            raise PluginError(f"Review legacy route {old} -> {target}")
    return nav


def on_page_markdown(markdown, *, page, **kwargs):
    """Rewrite only known link destinations in the in-memory build."""
    source = page.file.src_uri
    folder = posixpath.dirname(source)

    def resolve(match):
        url = match.group(1)
        if source == BASH and url in BASH_LINKS:
            return BASH_LINKS[url]
        target = REDIRECTS.get(posixpath.normpath(posixpath.join(folder, url)))
        if not target:
            return url
        if urlsplit(target).netloc:
            return target
        return posixpath.relpath(target, folder)

    return re.sub(r"(?<=\]\()([^()\s]+\.md)(?=\))", resolve, markdown)


def on_post_build(*, config):
    """Serve permanent bookmarks as small HTML redirects, outside the search index."""
    for old, target in REDIRECTS.items():
        folder = old.removesuffix(".md")
        dest = Path(config.site_dir, folder, "index.html")
        if not urlsplit(target).netloc:
            path, sep, anchor = target.partition("#")
            target = posixpath.relpath(path.removesuffix(".md"), folder) + "/" + sep + anchor
        url = escape(target, quote=True)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0;url={url}">'
            f'<title>Page moved</title><a href="{url}">Continue to the reference</a></html>',
            encoding="utf-8",
        )
