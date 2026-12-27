"""Brings the dashboard's saved CPI data up to date with MoSPI's data portal.

Usage: python3 .github/cpi_update.py [--check] [--from YYYY-MM] [--wait | --hold] [--manual] [--times FOLDER]

It reads the new month and the month before it (or every month from --from) for all items, checks them against
MoSPI's own headline and division indices, and saves a new version in the same way as an upload on the page.
--check shows what would change and saves nothing. It needs no login.
--wait keeps looking until 5 PM India time when the new month is due but not published yet, and does nothing after 5 PM.
If someone has already uploaded the new month on the page, a scheduled run does nothing.
--hold only keeps an early run waiting until 11:15 AM, because one GitHub job can last six hours at most.
--manual is for runs started by a person: it may replace a version that someone uploaded or chose on the page.
--times keeps a table in that folder of when the portal was first seen with each month.
The login comes from CPI_EMAIL and CPI_PASSWORD. No AI is used. See "The automatic update" in CLAUDE.md.
"""
import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# The three addresses can be changed only for tests with a local database.
MOSPI = os.environ.get('MOSPI_URL', 'https://api.mospi.gov.in/api/cpi/getCPIData')
STORE = os.environ.get('STORE_URL', 'https://firestore.googleapis.com/v1/')
LOGIN = os.environ.get('LOGIN_URL', 'https://identitytoolkit.googleapis.com/v1/')
PAGE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html'), encoding='utf-8').read()
PROJECT, KEY = re.search(r'FIREBASE_PROJECT="([^"]+)",FIREBASE_KEY="([^"]+)"', PAGE).groups()
DOCS = f'projects/{PROJECT}/databases/(default)/documents'

RELEASE_DAY = 11       # MoSPI releases CPI between the 11th and the 15th
LOOK_FROM = datetime.time(15, 55)  # always at 4 PM India time, so waiting runs look from just before that
LOOK_TO = datetime.time(17, 0)     # after this the owner uploads the workbook instead
HOLD_TO = datetime.time(11, 15)    # an early run is held until then, and the update itself starts after that
LAST_DAY = 15          # at 5 PM on this day a month that is still missing makes the run fail, so that GitHub can email
CLOSE = 0.05           # largest allowed gap between an index worked out from the items and MoSPI's own
JUMP = 25              # month-on-month changes above this, in %, are listed for a person to look at
MARK = 'MoSPI portal, '  # how the file names of automatic versions start
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
SHIFT = datetime.timedelta(0)
if os.environ.get('CPI_NOW'):  # for tests: pretend that it is this India time, such as 2027-01-12T16:10
    SHIFT = datetime.datetime.fromisoformat(os.environ['CPI_NOW']).replace(tzinfo=IST) - datetime.datetime.now(IST)


def clock():
    return datetime.datetime.now(IST) + SHIFT


class Stop(Exception):
    """Something is wrong, so nothing is saved. The text is for people."""


class Refused(Exception):
    """An error answer from Firebase."""
    def __init__(self, status, why, text):
        super().__init__(f'HTTP {status} {why} {text}')
        self.why, self.text = why, text


def back(ym, n):
    y, m = map(int, ym.split('-'))
    y, m = divmod(y * 12 + m - 1 - n, 12)
    return f'{y}-{m + 1:02d}'


def name(ym):
    return datetime.date(int(ym[:4]), int(ym[5:]), 1).strftime('%b %Y')


def say(text):
    print(text, flush=True)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(text + '\n\n')


# ---- MoSPI ----
def page(ym, number):
    query = urllib.parse.urlencode({
        'base_year': 2024, 'series': 'Current', 'year': int(ym[:4]), 'month_code': int(ym[5:]),
        'state_code': 1,   # All India
        'sector_code': 3,  # Rural and urban combined
        'limit': 100, 'page': number})
    request = urllib.request.Request(f'{MOSPI}?{query}', headers={'User-Agent': 'cpi-dashboard'})
    for left in (2, 1, 0):
        try:
            with urllib.request.urlopen(request, timeout=60) as reply:
                body = json.load(reply)
            if not isinstance(body, dict) or not isinstance(body.get('data'), list):
                raise ValueError('an answer without data')
            return body
        except (OSError, ValueError) as e:
            if not left:
                raise Stop(f'MoSPI’s portal could not be read for {name(ym)}: {e}')
            time.sleep(5)


def month(ym):
    """The items' indices by code, and MoSPI's own headline ('') and division indices. None if not published."""
    first = page(ym, 1)
    if not first['data']:
        return None
    rows, about = first['data'], first.get('meta_data') or {}
    for number in range(2, int(about.get('totalPages', 1)) + 1):
        rows += page(ym, number)['data']
    if len(rows) != about.get('totalRecords'):
        raise Stop(f'{name(ym)}: MoSPI sent {len(rows)} rows instead of {about.get("totalRecords")}.')
    items, totals = {}, {}
    want = (ym[:4], datetime.date(2000, int(ym[5:]), 1).strftime('%B'), 'All India', 'Combined', '2024')
    for r in rows:
        if tuple(str(r.get(k)) for k in ('year', 'month', 'state', 'sector', 'base_year')) != want:
            raise Stop(f'{name(ym)}: MoSPI sent rows for another month, area or base year.')
        code = r.get('code') or ''
        if r.get('item'):
            into = items
        elif not r.get('group') and re.fullmatch(r'(\d\d)?', code):
            into = totals
        else:
            continue
        try:
            value = float(r['index'])
        except (KeyError, TypeError, ValueError):
            value = 0
        if not 0 < value < 1e5:
            raise Stop(f'{name(ym)}: there is no valid index for {r.get("item") or r.get("division")}.')
        if code in into:
            raise Stop(f'{name(ym)}: the code {code or "for all items"} appears twice.')
        into[code] = value
    return items, totals


def checked(ym, found, saved):
    """The month's indices in the saved item order, after comparing them with MoSPI's own totals."""
    values, totals = found
    codes = [i['c'] for i in saved['items']]
    missing, extra = set(codes) - set(values), set(values) - set(codes)
    if missing or extra:
        raise Stop(f'{name(ym)}: MoSPI’s list of items differs from the dashboard’s ({len(missing)} missing, '
                   f'{len(extra)} new: {", ".join(sorted(missing | extra)[:5])}).')
    for part in [''] + sorted({c[:2] for c in codes}):
        inside = [i for i in saved['items'] if i['c'].startswith(part)]
        ours = sum(i['w'] * values[i['c']] for i in inside) / sum(i['w'] for i in inside)
        if part not in totals:
            raise Stop(f'{name(ym)}: MoSPI’s own index for {"division " + part if part else "all items"} is missing.')
        if abs(ours - totals[part]) > CLOSE:
            raise Stop(f'{name(ym)}: the items give {ours:.2f} for {"division " + part if part else "all items"}, '
                       f'but MoSPI’s own index is {totals[part]:.2f}.')
    return [values[c] for c in codes]


# ---- when the portal had each month ----
class Times:
    """MoSPI gives no publication time, so this notes the last look without a month and the first look with it."""
    def __init__(self, folder):
        self.folder, self.seen = folder, {}
        if folder and os.path.exists(os.path.join(folder, 'times.json')):
            with open(os.path.join(folder, 'times.json'), encoding='utf-8') as f:
                self.seen = json.load(f)

    def wanted(self, ym):
        return bool(self.folder) and 'found' not in self.seen.get(ym, {})

    def note(self, ym, there, manual):
        # A run by hand long after a release says nothing about when the month appeared.
        if not self.wanted(ym) or (there and manual and ym not in self.seen):
            return
        now = clock()
        self.seen.setdefault(ym, {})['found' if there else 'missing'] = now.isoformat(timespec='minutes')
        if there:
            say(f'{name(ym)} was first seen on MoSPI’s portal at {self.show(ym, "found")}. '
                f'Last look without it: {self.show(ym, "missing")}.')
        with open(os.path.join(self.folder, 'times.json'), 'w', encoding='utf-8') as f:
            json.dump(self.seen, f, indent=1, sort_keys=True)
        lines = ['# When MoSPI’s portal had each CPI month', '',
                 'Written by the "CPI data" job. Times are India time. MoSPI does not publish them, so the month appeared '
                 'at some time between the two looks. The job looks about every five minutes on release day.', '',
                 '| CPI month | Last look without it | First look with it |', '|---|---|---|']
        lines += [f'| {name(m)} | {self.show(m, "missing")} | {self.show(m, "found")} |'
                  for m in sorted(self.seen, reverse=True)]
        with open(os.path.join(self.folder, 'README.md'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')

    def show(self, ym, key):
        at = self.seen[ym].get(key)
        if not at:
            return 'none, it was already there' if key == 'missing' else 'not yet'
        at = datetime.datetime.fromisoformat(at)
        return f'{at.day} {at:%b %Y}, {at.hour % 12 or 12}:{at:%M %p} IST'


# ---- the database ----
def ask(url, body=None, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    request = urllib.request.Request(url, json.dumps(body, ensure_ascii=False).encode() if body else None, headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as e:
        try:
            error = json.load(e)['error']
        except (ValueError, KeyError, TypeError):
            error = {}
        raise Refused(e.code, error.get('status', ''), error.get('message', '')) from None


def get(path, **query):
    return ask(f'{STORE}{DOCS}/{path}?{urllib.parse.urlencode({**query, "key": KEY})}')


def fields(doc):
    return {k: v.get('stringValue', v.get('timestampValue')) for k, v in doc.get('fields', {}).items()}


def versions():
    out, token = [], ''
    while True:
        reply = get('cpiVersions', pageSize=300, **({'pageToken': token} if token else {}))
        out += [{'id': d['name'].split('/')[-1], **fields(d)} for d in reply.get('documents', [])]
        token = reply.get('nextPageToken')
        if not token:
            return sorted(out, key=lambda v: v['savedAt'])


def save(data, file, stamp):
    email, password = os.environ.get('CPI_EMAIL'), os.environ.get('CPI_PASSWORD')
    if not email or not password:
        raise Stop('There is new data, but the login is missing. Add the repository secrets CPI_EMAIL and CPI_PASSWORD.')
    try:
        token = ask(f'{LOGIN}accounts:signInWithPassword?key={KEY}',
                    {'email': email, 'password': password, 'returnSecureToken': True})['idToken']
    except Refused as e:
        raise Stop(f'The login did not work ({e.text[:80]}). Check the secrets CPI_EMAIL and CPI_PASSWORD.')
    text = lambda **o: {k: {'stringValue': v} for k, v in o.items()}
    vid, months = f'v{int(time.time() * 1000)}auto', sorted(data['months'])
    # The same three writes as an upload on the page. They all go in or none does, and only if the saved data
    # has not changed since it was read.
    writes = [
        {'update': {'name': f'{DOCS}/cpiData/{vid}',
                    'fields': text(json=json.dumps(data, ensure_ascii=False, separators=(',', ':')))},
         'currentDocument': {'exists': False}},
        {'update': {'name': f'{DOCS}/cpiVersions/{vid}',
                    'fields': text(file=file, first=months[0], last=months[-1])},
         'updateTransforms': [{'fieldPath': 'savedAt', 'setToServerValue': 'REQUEST_TIME'}],
         'currentDocument': {'exists': False}},
        {'update': {'name': f'{DOCS}/cpi/current', 'fields': text(version=vid)},
         'currentDocument': {'updateTime': stamp}}]
    try:
        ask(f'{STORE}{DOCS}:commit', {'writes': writes}, token)
    except Refused as e:
        if e.why == 'PERMISSION_DENIED':
            raise Stop('The account may not save. Add its User UID to the list in the Firestore rules.')
        if e.why in ('FAILED_PRECONDITION', 'ABORTED', 'ALREADY_EXISTS'):
            raise Stop('Someone else saved data at the same moment, so nothing was changed. The next run tries again.')
        raise Stop(f'The database did not accept the update ({e}).')
    if fields(get('cpi/current')).get('version') != vid:
        raise Stop('The update was sent, but the dashboard does not point to it. Look at Saved versions on the page.')
    return vid


# ---- the update ----
def pause(now):
    """Seconds until the next look: at 3:55 PM, then every five minutes, with the last at 5 PM.
    None after that, and None in the early morning, when the wait would outlast the job."""
    first, last = (datetime.datetime.combine(now.date(), t, IST) for t in (LOOK_FROM, LOOK_TO))
    if now >= last or first - now > datetime.timedelta(hours=4, minutes=45):
        return None
    return (first - now if now < first else min(datetime.timedelta(minutes=5), last - now)).total_seconds()


def hold(target):
    """Waits until 11:15 AM, unless the month is already on the portal."""
    left = (datetime.datetime.combine(clock().date(), HOLD_TO, IST) - clock()).total_seconds()
    if not 0 < left < 340 * 60:
        return
    try:
        if page(target, 1)['data']:
            return
    except Stop as e:
        print(e, flush=True)
    print(f'Waiting {left / 60:.0f} minutes, until 11:15 AM India time.', flush=True)
    time.sleep(left)


def left_alone(target, cid, saved):
    """Why this month needs no update, if a person has already dealt with it on the page."""
    now = next((v for v in saved if v['id'] == cid), None)
    if now and now['last'] >= target and not now['file'].startswith(MARK):
        return f'{name(target)} was already uploaded on the page ({now["file"]}), so the figures were left alone.'
    auto = [v['id'] for v in saved if v['file'].startswith(MARK) and v['last'] == target]
    if auto and auto[-1] != cid:
        return f'Someone replaced the automatic update for {name(target)} on the page, so it was left alone.'
    return ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--manual', action='store_true')
    ap.add_argument('--from', dest='start', default='')
    ap.add_argument('--wait', action='store_true')
    ap.add_argument('--hold', action='store_true')
    ap.add_argument('--times', default='')
    args = ap.parse_args()
    times = Times(args.times)
    if args.start and not re.fullmatch(r'20\d\d-(0[1-9]|1[0-2])', args.start):
        raise Stop('Write the first month as year-month, such as 2025-01.')

    today = clock().date()
    target = back(today.strftime('%Y-%m'), 1)
    if args.hold:
        hold(target)
        return
    if args.wait and clock().time() >= LOOK_TO:
        say('GitHub started this run after 5 PM India time, so it did nothing.')
        return
    while True:
        # Read the dashboard first, each time round: someone may upload the workbook while this waits.
        current = get('cpi/current')
        stamp, cid = current['updateTime'], fields(current)['version']
        alone = '' if args.manual or args.check else left_alone(target, cid, versions())
        if alone and not times.wanted(target):
            say(alone)
            return
        problem = None
        try:
            latest = month(target)
            times.note(target, bool(latest), args.manual)
        except Stop as e:  # the portal is unreachable, or the month is only partly there
            latest, problem = None, e
        rest = pause(clock()) if args.wait else None
        if latest or today.day < RELEASE_DAY or rest is None:
            break
        print(f'{name(target)} is not ready on MoSPI’s portal yet. Looking again in {rest / 60:.0f} minutes.', flush=True)
        time.sleep(rest)
    if alone:  # only the time was wanted
        say(alone)
        return
    if problem:
        raise problem
    if not latest:
        if today.day > LAST_DAY or today.day == LAST_DAY and clock().time() >= LOOK_TO:
            raise Stop(f'{name(target)} is still not on MoSPI’s portal. Look there, or upload the workbook on the page.')
        say(f'{name(target)} is not on MoSPI’s portal yet. Nothing was changed.')
        if not (args.manual or args.check):
            return
        target = back(target, 1)
        latest = month(target)
        if not latest:
            raise Stop(f'{name(target)} is not on MoSPI’s portal either.')

    old = json.loads(fields(get('cpiData/' + cid))['json'])
    have = max(old['months'])
    if have > target:
        raise Stop(f'The dashboard already has {name(have)}, which MoSPI has not published. Nothing was changed.')

    start = min(args.start or target, back(target, 1), back(have, -1))
    months, ym = [], start
    while ym <= target:
        months.append(ym)
        ym = back(ym, -1)
    data = {'items': old['items'], 'names': old['names'], 'months': dict(old['months'])}
    lines, changed = [], 0
    for ym in months:
        found = latest if ym == target else month(ym)
        if not found:
            raise Stop(f'{name(ym)} is not on MoSPI’s portal.')
        new = checked(ym, found, old)
        was, before = old['months'].get(ym), data['months'].get(back(ym, 1))
        if was is None:
            changed += len(new)
            lines.append(f'- {name(ym)}: new, {len(new)} items')
            if new == before:
                raise Stop(f'{name(ym)} is identical to the month before, so it is probably not final.')
        else:
            k = sum(abs(a - b) > 1e-9 for a, b in zip(was, new))
            changed += k
            lines.append(f'- {name(ym)}: {k} of {len(new)} items revised' if k else f'- {name(ym)}: no change')
        if before and was is None:
            for i, a, b in zip(old['items'], new, before):
                if abs(a / b - 1) * 100 > JUMP:
                    lines.append(f'  - Please look at {i["n"]}: {b:g} to {a:g}')
        data['months'][ym] = new
    w = [i['w'] for i in old['items']]
    level = lambda ym: sum(a * b for a, b in zip(w, data['months'][ym]))
    if back(target, 12) in data['months']:
        lines.append(f'- Headline inflation, {name(target)}: {(level(target) / level(back(target, 12)) - 1) * 100:.2f}%')
    lines.append(f'- Source: MoSPI, eSankhyiki portal. The items match MoSPI’s headline and division indices within {CLOSE}.')

    if not changed:
        say('The dashboard already has MoSPI’s latest figures. Nothing was changed.\n' + '\n'.join(lines))
    elif args.check:
        say('Check only, nothing was saved. An update would bring:\n' + '\n'.join(lines))
    else:
        vid = save(data, f'{MARK}{name(target)}', stamp)
        say(f'Saved. The dashboard now shows version {vid}.\n' + '\n'.join(lines))


if __name__ == '__main__':
    try:
        main()
    except Refused as e:
        say(f'The database could not be read ({e}). Nothing was changed.')
        sys.exit(1)
    except (Stop, OSError) as e:
        say(f'STOPPED: {e}')
        sys.exit(1)
