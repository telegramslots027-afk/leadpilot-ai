#!/usr/bin/env python3
"""
Respectful public-business website spider.

Crawls only URLs explicitly supplied by the operator, stays on each seed's host,
checks robots.txt, rate-limits requests, and extracts public business contact
channels from HTML. It does not log in, submit forms, bypass blocks, or collect
private/personal account data.

Python 3.10+; standard library only.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import time
from collections import deque
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

USER_AGENT = "LeadPilotPublicBusinessResearchBot/1.0 (+https://github.com/telegramslots027-afk/leadpilot-ai)"
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)")
CONTACT_WORDS = ("contact", "about", "location", "support", "reach-us", "customer-care")
SIGNAL_TERMS = {
    "online_ordering": ("order online", "add to cart", "checkout", "shop now", "order now"),
    "catalogue_or_menu": ("catalogue", "catalog", "menu", "products", "shop"),
    "contact_channel": ("contact", "whatsapp", "mailto:", "tel:"),
    "delivery_or_booking": ("delivery", "pickup", "book now", "reservation", "booking"),
}
MAX_BODY_BYTES = 1_500_000


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_parts = []
        self.text_parts = []
        self.links = []
        self.in_title = False
        self.meta_description = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "meta" and attrs.get("name", "").lower() == "description":
            self.meta_description = attrs.get("content", "")
        if tag == "a" and attrs.get("href"):
            self.links.append((attrs["href"], attrs.get("aria-label", "") or attrs.get("title", "")))

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        cleaned = " ".join(data.split())
        if not cleaned:
            return
        if self.in_title:
            self.title_parts.append(cleaned)
        self.text_parts.append(cleaned)


def clean_url(url: str) -> str:
    p = urlsplit(url.strip())
    if p.scheme not in ("http", "https") or not p.netloc:
        return ""
    return urlunsplit((p.scheme, p.netloc.lower(), p.path or "/", p.query, ""))


def normalized_phone(candidate: str) -> str:
    digits = re.sub(r"\D", "", candidate)
    if 8 <= len(digits) <= 15:
        return "+" + digits if candidate.strip().startswith("+") else digits
    return ""


def read_robots(origin: str) -> RobotFileParser | None:
    robots_url = origin + "/robots.txt"
    parser = RobotFileParser()
    parser.set_url(robots_url)
    try:
        req = Request(robots_url, headers={"User-Agent": USER_AGENT})
        with urlopen(req, timeout=10) as response:
            parser.parse(response.read(256_000).decode("utf-8", "replace").splitlines())
        return parser
    except HTTPError as exc:
        if exc.code == 404:
            parser.parse(["User-agent: *", "Allow: /"])
            return parser
        print(f"[skip] robots.txt returned HTTP {exc.code}: {origin}", file=sys.stderr)
        return None
    except Exception as exc:
        print(f"[skip] Could not verify robots.txt for {origin}: {exc}", file=sys.stderr)
        return None


def fetch_page(url: str) -> tuple[str, str] | None:
    req = Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.1",
    })
    try:
        with urlopen(req, timeout=15) as response:
            content_type = response.headers.get("Content-Type", "").lower()
            if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
                return None
            body = response.read(MAX_BODY_BYTES + 1)
            if len(body) > MAX_BODY_BYTES:
                body = body[:MAX_BODY_BYTES]
            charset = response.headers.get_content_charset() or "utf-8"
            return response.geturl(), body.decode(charset, "replace")
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        print(f"[skip] {url}: {exc}", file=sys.stderr)
        return None


def crawl_seed(seed: str, max_pages: int, max_depth: int, delay: float):
    seed = clean_url(seed)
    if not seed:
        return None
    parsed = urlsplit(seed)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    allowed_host = parsed.netloc.lower()
    robots = read_robots(origin)
    if robots is None:
        return None

    result = {
        "domain": allowed_host,
        "seed_url": seed,
        "pages_crawled": 0,
        "page_titles": set(),
        "emails": set(),
        "phones": set(),
        "contact_pages": set(),
        "whatsapp_links": set(),
        "signals_detected": set(),
        "source_urls": set(),
    }
    queue = deque([(seed, 0)])
    visited = set()

    while queue and result["pages_crawled"] < max_pages:
        url, depth = queue.popleft()
        url = clean_url(url)
        if not url or url in visited:
            continue
        if urlsplit(url).netloc.lower() != allowed_host:
            continue
        if not robots.can_fetch(USER_AGENT, url):
            continue
        visited.add(url)
        time.sleep(max(0.0, delay))
        fetched = fetch_page(url)
        if not fetched:
            continue
        final_url, html = fetched
        if urlsplit(final_url).netloc.lower() != allowed_host:
            continue

        parser = PageParser()
        try:
            parser.feed(html)
        except Exception:
            continue
        result["pages_crawled"] += 1
        result["source_urls"].add(final_url)
        title = " ".join(parser.title_parts).strip()
        if title:
            result["page_titles"].add(title[:180])

        text_blob = " ".join(parser.text_parts)
        signal_text = (text_blob + " " + " ".join(href for href, _ in parser.links)).lower()
        for signal, terms in SIGNAL_TERMS.items():
            if any(term in signal_text for term in terms):
                result["signals_detected"].add(signal)
        result["emails"].update(EMAIL_RE.findall(text_blob))
        for match in PHONE_RE.findall(text_blob):
            phone = normalized_phone(match)
            if phone:
                result["phones"].add(phone)

        for href, label in parser.links:
            raw_target = urljoin(final_url, href)
            lower = (href + " " + label).lower()
            if href.lower().startswith("mailto:"):
                email = href.split(":", 1)[1].split("?", 1)[0].strip()
                if EMAIL_RE.fullmatch(email):
                    result["emails"].add(email)
                continue
            if href.lower().startswith("tel:"):
                phone = normalized_phone(href.split(":", 1)[1])
                if phone:
                    result["phones"].add(phone)
                continue
            target = clean_url(raw_target)
            if not target:
                continue
            if "wa.me/" in lower or "api.whatsapp.com" in lower or "whatsapp" in lower:
                result["whatsapp_links"].add(raw_target)
            if any(word in lower for word in CONTACT_WORDS):
                result["contact_pages"].add(target)
            if depth < max_depth and urlsplit(target).netloc.lower() == allowed_host:
                if urlsplit(target).scheme in ("http", "https"):
                    queue.append((target, depth + 1))

    result["signals_not_detected"] = sorted(set(SIGNAL_TERMS) - result["signals_detected"])
    for key in ("page_titles", "emails", "phones", "contact_pages", "whatsapp_links",
                "signals_detected", "signals_not_detected", "source_urls"):
        result[key] = sorted(result[key])
    return result


def main():
    ap = argparse.ArgumentParser(description="Crawl public business pages politely and export public contact channels.")
    ap.add_argument("seeds", nargs="+", help="Explicit public business website URLs to inspect")
    ap.add_argument("--max-pages", type=int, default=12, help="Maximum pages per website (default: 12)")
    ap.add_argument("--max-depth", type=int, default=2, help="Maximum link depth (default: 2)")
    ap.add_argument("--delay", type=float, default=2.0, help="Seconds between requests to the same site (default: 2)")
    ap.add_argument("--out", default="prospect_spider_results.csv", help="CSV output path")
    args = ap.parse_args()

    if args.max_pages < 1 or args.max_depth < 0 or args.delay < 1:
        ap.error("Use max-pages >= 1, max-depth >= 0, and delay >= 1 second.")

    rows = []
    for seed in args.seeds:
        print(f"[crawl] {seed}", file=sys.stderr)
        row = crawl_seed(seed, args.max_pages, args.max_depth, args.delay)
        if row:
            for key in ("page_titles", "emails", "phones", "contact_pages", "whatsapp_links",
                        "signals_detected", "signals_not_detected", "source_urls"):
                row[key] = " | ".join(row[key])
            rows.append(row)

    fields = ["domain", "seed_url", "pages_crawled", "page_titles", "emails", "phones",
              "contact_pages", "whatsapp_links", "signals_detected", "signals_not_detected", "source_urls"]
    with open(args.out, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} site records to {args.out}")


if __name__ == "__main__":
    main()
