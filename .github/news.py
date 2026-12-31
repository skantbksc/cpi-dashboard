"""Collects recent headlines on Indian inflation, and on world and home prices that feed into it,
from the papers' own RSS feeds.

Usage: python3 news.py OUT.json [PREVIOUS.json]
Only the headline, link, paper, time and subject are kept. No article text or picture is copied.
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from urllib.parse import urlsplit
from xml.etree import ElementTree

# Paper, the domain its links must be on, and its feeds. index.html has the same domains in NEWS_SITES.
PAPERS = [
    ('Economic Times', 'economictimes.indiatimes.com', [
        'https://economictimes.indiatimes.com/news/economy/rssfeeds/1373380680.cms',
        'https://economictimes.indiatimes.com/markets/commodities/rssfeeds/1808152121.cms']),
    ('Business Standard', 'business-standard.com', [
        'https://www.business-standard.com/rss/economy-102.rss',
        'https://www.business-standard.com/rss/markets/commodities-10608.rss',
        'https://www.business-standard.com/rss/industry/agriculture-21704.rss',
        'https://www.business-standard.com/rss/industry/news-21705.rss']),
    ('Mint', 'livemint.com', [
        'https://www.livemint.com/rss/economy',
        'https://www.livemint.com/rss/markets',
        'https://www.livemint.com/rss/industry']),
    ('BusinessLine', 'thehindubusinessline.com', [
        'https://www.thehindubusinessline.com/economy/feeder/default.rss',
        'https://www.thehindubusinessline.com/markets/commodities/feeder/default.rss',
        'https://www.thehindubusinessline.com/economy/agri-business/feeder/default.rss']),
    ('Financial Express', 'financialexpress.com', [
        'https://www.financialexpress.com/policy/economy/feed/']),
]
DAYS = 3         # older headlines are dropped, as in NEWS_DAYS in index.html
KEEP = 500       # only a guard against a faulty feed; far more than three days ever hold
IST = timezone(timedelta(hours=5, minutes=30))
SLOTS = (6, 17)  # the feeds are read once after each of these hours, India time


def rx(s):
    return re.compile(s, re.I)


# 1. Inflation itself.
TOPIC = rx(r'inflation|\bdeflation|\bCPI\b|\bWPI\b|price (index|pressure|stabil)|cost of living|\brepo rate|\bMPC\b|monetary policy')
# 2. What drives it: something people or farms buy, or the world commodity behind it, together with its price, a move or its supply.
CRUDE = rx(r'\b(crude|brent|WTI|OPEC\+?)(?!\w)|(?<!edible )(?<!palm )(?<!cooking )(?<!mustard )(?<!soya )(?<!soy )(?<!soybean )(?<!sunflower )(?<!vegetable )(?<!coconut )(?<!olive )\boil\b')
EDIBLE = rx(r'\b((edible|palm|cooking|mustard|soya|soy|soybean|sunflower|vegetable|coconut) oils?|CPO|palmolein|soyoil|vanaspati|oilseeds?|soya ?beans?|rapeseed|mustard|groundnut)\b')
METAL = rx(r'\b(gold|silver|bullion)\b')
FARM = rx(r'\b(foodgrains?|food|vegetables?|veggies|tomato(es)?|onions?|potato(es)?|pulses|dals?|tur|urad|moong|chana|gram|wheat|atta|rice|paddy|maize|corn|'
          r'sugar(cane)?|milk|dairy|eggs?|chicken|spices?|turmeric|cumin|jeera|chill?i(es)?|pepper|tea|coffee|cocoa|cotton|fruits?|crops?|kharif|rabi)\b')
OTHER = rx(r'\b(fuel|petrol|diesel|ATF|LPG|LNG|CNG|PNG|natural gas|gas|coal|electricity|power|fertili[sz]ers?|urea|DAP|potash|cement|steel|copper|alumin(i)?um|'
           r'medicines?|drug|retail|wholesale|consumer|commodity|commodities|essentials?|freight)\b')
PRICE = rx(r'\b(prices?|pricier|costlier|cheaper|dearer|tariffs? (hike|cut)|MRP)\b')
# Price moves told without the word "price", such as "Brent slides towards $80". Only for goods that trade daily.
MOVE = rx(r'\b(rises?|rose|gains?|jumps?|surges?|soars?|rall(y|ies)|climbs?|spikes?|firms?|rebounds?|recovers?|falls?|fell|drops?|slips?|slides?|slumps?|'
          r'plunges?|tumbles?|sinks?|eases?|dips?|steady|steadies|record (high|low)|\w+-(month|year|week) (high|low)|per barrel|a barrel|surplus|glut|shortage)\b')
SUPPLY = rx(r'\b(import (duty|duties|tax|curbs?|dependence)|(import|export)s? (ban|curbs?|quota|limits?)|(ban|curbs?|limits?) on \w+ (im|ex)ports?|imports?|exports?|stock limits?|'
            r'buffer stocks?|stockpiles?|stocks|MSP|support price|sowing|acreage|output|production|harvest|arrivals|procure(s|d|ment)?|auctions?|quotas?|open market sales?|shortage|supply|supplies|crop loss|subsidy)\b')
WEATHER = rx(r'\bmonsoon|\bel ni[nñ]o|\bla ni[nñ]a|\bheatwave|\bdeficient rain|\bunseasonal rain')
RUPEE = rx(r'\brupee\b.*(record low|all-time low|weakens?|depreciat|slumps?|plunges?|slides?)|imported inflation')
# Share tips, trading advice, futures, daily rate listings, and the political party called CPI.
SKIP = rx(r'share price|(?<!buffer )(?<!coal )(?<!food )(?<!foodgrain )(?<!grain )(?<!wheat )(?<!rice )(?<!sugar )(?<!pulses )(?<!crude )(?<!FCI )(?<!central pool )\bstocks?\b(?! limit| of (food|foodgrains?|grain|wheat|rice|pulses|sugar|edible|palm|crude|fertili[sz]ers?|coal)\b)|\bshares?\b(?! of)|target price|price target|'
          r'\bIPO\b|\bNifty\b|\bSensex\b|\bETFs?\b|mutual fund|check (latest )?(rates|prices)|(rates?|prices?) today|live updates|\baccumulate\b|oversold|overbought|'
          r'should you (buy|sell|invest)|(buy|sell) or (buy|sell|hold)|trading (strategy|guide)|\bbitcoin|\bcrypto|\bGI tag|home prices?|house prices?|'
          r'CPI ?\(M|CPI-M|CPIM|CPI (leader|MP|MLA|worker|general)|\bfutures\b|\bMCX\b|\bNCDEX\b|\bCOMEX\b|\bCBOT\b|\bF&O\b')
# Forecasts of prices, such as "Gold may rise" or "Oil in 2027: ...". Forecasts of inflation and of the monsoon are kept.
FORECAST = rx(r'\bforecasts?\b|\bpredict(s|ed|ions?)?\b|\boutlook\b|\bprojections?\b|\bprojected\b|\btest (support|resistance)|\bheaded (in|for|to)\b|\bfaces? 20\d\d|'
              r'^(crude|oil|brent|gold|silver|copper)( prices?)? in 20\d\d\b|\bsees? (\w+ ){0,3}(at|above|below|hitting|averaging|rising|falling|rebounding)\b|'
              r'\b(may|might|could|(likely|expected|set|poised|seen) to|expects? (\w+ ){0,3}to) (\w+ )?(rise|fall|gain|drop|dip|decline|climb|slip|slide|surge|soar|rally|rebound|recover|'
              r'grow|harden|soften|firm|hit|touch|reach|cross|top|test|average|stay|remain|see|ease(?! (\w+ )?(curbs?|norms|rules|limits?|restrictions?|import|export|stock|duty|duties)))\b')
# Daily gold and silver rates by city, and advice on buying them.
RATES = rx(r"today['’]?s (gold|silver)|\b(gold|silver|bullion)\b.*\b(rates?|prices?)\b.*\b(today|cities|carat|karat|Delhi|Mumbai|Kolkata|Chennai|Bengaluru|Bangalore|Hyderabad|Pune|"
           r'Ahmedabad|Coimbatore|Nagpur|Visakhapatnam|Surat|Jaipur|Lucknow|Chandigarh|Patna|Kochi|Kerala)\b|\bexperts?\b|\binvestment strategy|\bto buy\b|\d+ ?(carat|karat|K)\b.*\bgold')
# Other countries' inflation and home prices are left out. US and UK count only in capitals, so the word "us" does not.
ABROAD = re.compile(r"\b(US|U\.S|UK|Fed|BoE|ECB|BoJ|(?i:America|American|Powell|Britain|British|euro ?zone|Germany|Japan|China|Chinese|"
                    r'Pakistan|Sri Lanka|Bangladesh|Turkey|Argentina|Russia|Australia|Canada|Iran|Nigeria))\b')
HOME = rx(r'\bIndia|\bRBI\b|\bMPC\b|rupee|₹|\bRs\b|\bCentre\b|\bgovt\b')
WORLD = rx(r'\b(global|world|wheat|sugar|corn|soya ?beans?|natural gas|LNG|urea|DAP|fertili[sz]ers?|commodity|commodities|copper)\b')


def subject(t):
    """Says what a headline is about: inflation, crude, edible, metal or other. None means it is not wanted."""
    if SKIP.search(t):
        return None
    if METAL.search(t) and (RATES.search(t) or FORECAST.search(t)):
        return None
    local = HOME.search(t) or not ABROAD.search(t)
    if TOPIC.search(t) and local:
        return 'inflation'
    if FORECAST.search(t) and not WEATHER.search(t):
        return None
    price, move, supply = PRICE.search(t), MOVE.search(t), SUPPLY.search(t)
    if EDIBLE.search(t):
        return 'edible' if price or move or supply else None
    if CRUDE.search(t) and (price or move or re.search(r'\bOPEC', t)):
        return 'crude'
    if METAL.search(t):
        return 'metal' if price or move else None
    if not (local or WORLD.search(t)):
        return None
    if WEATHER.search(t) or RUPEE.search(t) or (FARM.search(t) and (price or supply)) or (OTHER.search(t) and price):
        return 'other'
    return None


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
    if re.match(rb'(<!--.*?-->\s*)*<(!doctype )?html', raw, re.I | re.S):
        raise ValueError('sent a web page instead of its feed, so it is probably refusing automatic readers')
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
            kept, dates, unusable, passed = 0, [], 0, []
            for i in items:
                title = ' '.join(re.sub(r'<[^>]+>', '', unescape(i.findtext('title') or '')).split())
                url = (i.findtext('link') or '').strip().split('?')[0].replace('http://', 'https://', 1)
                at = when(i.findtext('pubDate'))
                if at:
                    dates.append(at)
                if not (title and len(title) <= 220 and at and on_site(url, site)):
                    unusable += 1
                elif subject(title):
                    found.append({'t': title, 'u': url, 's': paper, 'd': stamp(min(at, now)), 'k': subject(title)})
                    kept += 1
                else:
                    passed.append(title)
            print(f'ok      {paper}: {feed}: {len(items)} stories, {kept} about prices, {unusable} unusable, '
                  f'newest {stamp(max(dates)) if dates else "unknown"}')
            for t in passed:  # listed so that the word lists above can be improved
                print('        passed over:', t)
    oldest = stamp(now - timedelta(days=DAYS))
    # Fresh copies come first, so a corrected headline replaces the one saved earlier.
    urls, pool, out = set(), [], []
    for x in found + previous:
        if x['u'] not in urls and x['d'] >= oldest and subject(x['t']):
            urls.add(x['u'])
            pool.append({**x, 'k': subject(x['t'])})
    # When several papers have the same story, the newest one is kept.
    for x in sorted(pool, key=lambda x: x['d'], reverse=True):
        if not any(same(x['t'], y['t']) for y in out):
            out.append(x)
    return out[:KEEP], answered


def due(last, now):
    """Whether the feeds are still to be read for the present slot, given when they were last read."""
    day = now.astimezone(IST).replace(minute=0, second=0, microsecond=0)
    start = max(s for s in (day.replace(hour=h) - timedelta(days=d) for h in SLOTS for d in (0, 1)) if s <= now)
    return last is None or last < start


if __name__ == '__main__':
    before, last = [], None
    if len(sys.argv) > 2:
        try:
            with open(sys.argv[2], encoding='utf-8') as f:
                saved = json.load(f)
            before, last = saved['items'], when(saved.get('updated'))
        except (OSError, ValueError, KeyError):
            print('No earlier headlines to add to.')
    now = datetime.now(timezone.utc)
    # A run started by hand always reads the feeds.
    if os.environ.get('GITHUB_EVENT_NAME') == 'schedule' and not due(last, now):
        print(f'The feeds were already read at {stamp(last)}, so this run does nothing.')
        sys.exit()
    items, answered = collect(before, now)
    if not answered:
        sys.exit('No feed answered, so the saved headlines are left as they are.')
    with open(sys.argv[1], 'w', encoding='utf-8') as f:
        json.dump({'updated': stamp(now), 'items': items}, f, ensure_ascii=False, indent=1)
    for x in items:
        print(x['d'], x['s'], '|', x['k'], '|', x['t'], '|', x['u'])
