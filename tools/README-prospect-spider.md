# Public business prospect spider

This is a small, transparent research helper for collecting **public business contact channels** and basic commercial website signals from websites you choose.

## Safety and operating limits

- Supply the seed URLs yourself; the script does not search the web or guess targets.
- It checks each site's `robots.txt` and skips the site if that check cannot be completed.
- It stays on the seed host, uses a clear user-agent, waits at least one second between requests, and limits pages/depth.
- It does not sign in, submit forms, bypass CAPTCHAs, evade rate limits, or access private data.
- Use it only for legitimate business research. Follow each site's terms and applicable law. Do not spam people.

## Run

Requires Python 3.10+; no third-party packages.

```bash
python tools/prospect_spider.py https://example-business.com https://another-business.cm --max-pages 10 --delay 2 --out prospects.csv
```

The CSV contains:
- Domain and seed URL
- Page titles
- Public emails and phone numbers
- Contact pages and WhatsApp links
- Commercial signals detected: online ordering, catalogue/menu, contact channel, delivery/booking
- Signals not detected in the pages crawled

**Important:** a signal not detected is not proof that a feature is absent. JavaScript-rendered content, social pages and third-party ordering platforms may not appear in the initial HTML. Manually verify every result and the business's actual needs before making an offer.

## Current limitation

This is a seed-based crawler, not a search-engine scraper. First identify public business websites through permitted search or directories, then provide those URLs as seeds. Dynamic pages may not expose all content in their initial HTML.
