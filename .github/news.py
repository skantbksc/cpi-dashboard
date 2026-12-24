"""Collects recent Indian price and inflation headlines from the papers' own RSS feeds.

Usage: python3 news.py OUT.json [PREVIOUS.json]
Only the headline, link, paper and time are kept. No article text or picture is copied.
"""
import json, re, sys, urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from urllib.parse import urlsplit
from xml.etree import ElementTree

# Paper, the domain its links must be on, and its feeds. index.html has the same domains in NEWS_SITES.
PAPERS = [
    ('Economic Times', 'economictimes.indiatimes.com', [
        'https://economictimes.indiatimes.com/news/economy/rssfeeds/1373380680.cms']),
    ('Business Standard', 'business-standard.com', [
        'https://www.business-standard.com/rss/economy-102.rss']),
    ('Mint', 'livemint.com', [
        'https://www.livemint.com/rss/economy']),
    ('BusinessLine', 'thehindubusinessline.com', [
        'https://www.thehindubusinessline.com/economy/feeder/default.rss']),
    ('Financial Express', 'financialexpress.com', [
        'https://www.financialexpress.com/policy/economy/feed/']),
]
DAYS = 5         # older headlines are dropped
KEEP = 60        # headlines kept in the file, so a quiet hour does not empty the ticker
IST = timezone(timedelta(hours=5, minutes=30))


def rx(s):
    return re.compile(s, re.I)


# A headline is kept if it is about inflation itself, or names something people buy together with its price.
TOPIC = rx(r'inflation|\bdeflation|\bCPI\b|\bWPI\b|price (rise|index|pressure|stabil)|cost of living|\brepo rate|\bMPC\b|monetary policy')
GOODS = rx(r'\b(food|vegetables?|veggies|tomato(es)?|onions?|potato(es)?|pulses|dals?|tur|chana|wheat|atta|rice|paddy|sugar|milk|eggs?|'
           r'edible oils?|palm oil|cooking oil|soya(bean)?|mustard|spices?|tea|coffee|cotton|fruits?|fuel|petrol|diesel|LPG|CNG|crude|oil|'
           r'gas|electricity|power|gold|silver|retail|wholesale|consumer|commodity|commodities|essentials?|fertili[sz]ers?|cement|steel|medicines?|drug)\b')
PRICE = rx(r'\b(prices?|pricier|costlier|cheaper|dearer|tariffs? (hike|cut)|MRP)\b')
# Share tips, daily rate listings, the political party called CPI, and other countries' figures.
SKIP = rx(r'share price|stock|\bshares?\b|target price|price target|\bIPO\b|\bNifty\b|\bSensex\b|check (latest )?(rates|prices)|'
          r'(rates?|prices?) today|live updates|CPI ?\(M|CPI-M|CPIM|CPI (leader|MP|MLA|worker|general)')
# US and UK count only in capitals, so the word "us" does not.
ABROAD = re.compile(r"\b(US|U\.S|UK|Fed|BoE|ECB|BoJ|(?i:America|American|Powell|Britain|British|euro ?zone|Germany|Japan|China|Chinese|"
                    r'Pakistan|Sri Lanka|Bangladesh|Turkey|Argentina|Russia|Australia|Canada|Iran|Nigeria))\b')
HOME = rx(r'\bIndia|\bRBI\b|\bMPC\b|rupee|₹|\bRs\b|\bCentre\b|\bgovt\b|\bcrude\b|\boil\b')


def relevant(t):
    if SKIP.search(t) or (ABROAD.search(t) and not HOME.search(t)):
        return False
    return bool(TOPIC.search(t) or (GOODS.search(t) and PRICE.search(t)))


def when(s):
    s = (s or '').strip()
    try:
        d = parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(s.replace('Z', '+00:00'))
        except ValueError:
            return None
    return (d if d.tzinfo else d.replace(tzinfo=IST)).astimezone(timezone.utc)


def stamp(d):
    return d.strftime('%Y-%m-%dT%H:%M:%SZ')


def on_site(url, site):
    p = urlsplit(url)
    host = p.hostname or ''
    return p.scheme == 'https' and (host == site or host.endswith('.' + site))


def mend(x):
    """Repairs what some feeds get wrong: characters XML does not allow, and a bare & outside CDATA."""
    x = re.sub(r'^\s*<\?xml[^>]*\?>', '', re.sub(r'[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]', '', x))
    parts = re.split(r'(<!\[CDATA\[.*?\]\]>)', x, flags=re.S)
    return ''.join(p if p.startswith('<![CDATA[') else re.sub(r'&(?!(amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)', '&amp;', p) for p in parts)


def read(url):
    q = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (compatible; headline-reader/1.0)', 'Accept': 'application/rss+xml, application/xml, text/xml, */*'})
    with urllib.request.urlopen(q, timeout=25) as r:
        raw = r.read(5_000_000).strip()
    try:
        return ElementTree.fromstring(raw)
    except ElementTree.ParseError:
        return ElementTree.fromstring(mend(raw.decode('utf-8', 'replace')))


def words(t):
    return {w for w in re.findall(r'[a-z0-9.]+', t.lower()) if len(w) > 2}


def same(a, b):
    a, b = words(a), words(b)
    return len(a & b) >= .6 * max(1, min(len(a), len(b)))


def collect(previous, now):
    found, answered = [], 0
    for paper, site, feeds in PAPERS:
        for feed in feeds:
            try:
                items = read(feed).findall('.//item')
            except Exception as e:  # one paper being down must not stop the others
                print(f'FAILED  {paper}: {feed}: {e}')
                continue
            answered += 1
            kept, dates, unusable = 0, [], 0
            for i in items:
                title = ' '.join(re.sub(r'<[^>]+>', '', unescape(i.findtext('title') or '')).split())
                url = (i.findtext('link') or '').strip().split('?')[0].replace('http://', 'https://', 1)
                at = when(i.findtext('pubDate'))
                if at:
                    dates.append(at)
                if not (title and len(title) <= 220 and at and on_site(url, site)):
                    unusable += 1
                elif relevant(title):
                    found.append({'t': title, 'u': url, 's': paper, 'd': stamp(min(at, now))})
                    kept += 1
            print(f'ok      {paper}: {feed}: {len(items)} stories, {kept} about prices, {unusable} unusable, '
                  f'newest {stamp(max(dates)) if dates else "unknown"}')
    oldest = stamp(now - timedelta(days=DAYS))
    # Fresh copies come first, so a corrected headline replaces the one saved earlier.
    urls, pool, out = set(), [], []
    for x in found + previous:
        if x['u'] not in urls and x['d'] >= oldest and relevant(x['t']):
            urls.add(x['u'])
            pool.append(x)
    # When several papers have the same story, the newest one is kept.
    for x in sorted(pool, key=lambda x: x['d'], reverse=True):
        if not any(same(x['t'], y['t']) for y in out):
            out.append(x)
    return out[:KEEP], answered


if __name__ == '__main__':
    before = []
    if len(sys.argv) > 2:
        try:
            with open(sys.argv[2], encoding='utf-8') as f:
                before = json.load(f)['items']
        except (OSError, ValueError, KeyError):
            print('No earlier headlines to add to.')
    now = datetime.now(timezone.utc)
    items, answered = collect(before, now)
    if not answered:
        sys.exit('No feed answered, so the saved headlines are left as they are.')
    with open(sys.argv[1], 'w', encoding='utf-8') as f:
        json.dump({'updated': stamp(now), 'items': items}, f, ensure_ascii=False, indent=1)
    for x in items:
        print(x['d'], x['s'], '|', x['t'], '|', x['u'])
