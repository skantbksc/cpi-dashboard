"""Builds cpi2012.json: the 2012-base indices of the items that the 2012 and 2024 CPI baskets have in common.
It also holds whole subgroups for items that the two series divide differently (WHOLE).

Usage: python3 .github/old_series.py

"Find an item" uses the file for its long history. MoSPI's 2012-base series ended in December 2025, so this normally
never has to run again, unless SAME changes. It reads MoSPI's data portal and needs no login.
See "The long history of items" in CLAUDE.md.
"""
import concurrent.futures
import json
import os
import time
import urllib.request

URL = 'https://api.mospi.gov.in/api/cpi/getItemIndex?base_year=2012&limit=100&page='
# All India, rural and urban combined
WHOLE_URL = 'https://api.mospi.gov.in/api/cpi/getCPIIndex?base_year=2012&series=Current&state_code=99&sector_code=3&limit=100'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cpi2012.json')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November',
          'December']

# 2024-base item code | name of the same item in the 2012-base series. MoSPI publishes no such list, so it was made by
# hand from the two lists of names. Left out: items that were clearly widened, and "Other ..." items,
# because what falls in those depends on the rest of the list. Items that were split or merged are in JOINED and WHOLE.
SAME = """
01.1.1.1.1.01|Rice – Other Sources
01.1.1.1.1.03|Jowar & its Products
01.1.1.1.1.04|Ragi & its Products
01.1.1.1.1.05|Bajra & its Products
01.1.1.1.1.06|Maize & Products
01.1.1.1.1.07|Small Millets & their Products
01.1.1.1.1.11|Rice – PDS
01.1.1.2.1.02|Maida
01.1.1.3.1.04|Bread (bakery)
01.1.1.4.1.02|Muri
01.1.1.9.1.01|Suji, Rawa
01.1.1.9.1.02|Chira
01.1.2.2.1.01|Chicken
01.1.2.2.1.02|Goat Meat/mutton
01.1.2.2.1.03|Beef/ Buffalo Meat
01.1.2.2.1.04|Pork
01.1.3.1.1.01|Fish, Prawn
01.1.4.1.1.01|Milk: Liquid (litre)
01.1.4.3.1.01|Milk: Condensed/ Powder
01.1.4.6.1.01|Curd
01.1.4.7.1.01|Tea: Cups (no.)
01.1.4.7.1.03|Coffee: Cups (no.)
01.1.4.8.1.01|Eggs (no.)
01.1.5.1.1.01|Refined Oil [sunflower, Soyabean, Saffola, Etc.]
01.1.5.1.1.02|Mustard Oil
01.1.5.1.1.03|Groundnut Oil
01.1.5.1.1.04|Coconut Oil
01.1.5.2.1.01|Ghee
01.1.5.2.1.02|Butter
01.1.5.3.1.01|Vanaspati, Margarine
01.1.6.1.1.01|Banana (no.)
01.1.6.1.1.02|Mango
01.1.6.1.1.03|Green Coconut (no.)
01.1.6.1.1.04|Coconut (no.)
01.1.6.1.1.05|Papaya
01.1.6.1.1.06|Guava
01.1.6.1.1.07|Pineapple (no.)
01.1.6.2.1.01|Orange, Mausami (no.)
01.1.6.2.1.02|Lemon (no.)
01.1.6.3.1.01|Apple
01.1.6.3.1.02|Leechi
01.1.6.3.1.03|Pears/nashpati
01.1.6.4.1.01|Berries
01.1.6.5.1.01|Grapes
01.1.6.5.1.02|Watermelon
01.1.6.5.1.03|Kharbooza
01.1.6.5.1.04|Singara
01.1.6.7.1.01|Dates
01.1.6.7.1.02|Raisin, Kishmish, Monacca, etc.
01.1.6.7.1.03|Coconut: Copra
01.1.6.8.1.01|Groundnut
01.1.6.8.1.02|Cashewnut
01.1.7.1.1.01|Cauliflower
01.1.7.1.1.02|Cabbage
01.1.7.1.1.03|Palak/other Leafy Vegetables
01.1.7.2.1.01|Tomato
01.1.7.2.1.02|Lady's Finger
01.1.7.2.1.03|Brinjal
01.1.7.2.1.04|Green Chillies
01.1.7.2.1.05|Gourd, Pumpkin
01.1.7.2.1.06|Parwal/patal, Kundru
01.1.7.3.1.01|Beans, Barbati
01.1.7.3.1.02|Peas (vegetables)
01.1.7.4.1.01|Onion
01.1.7.4.1.02|Garlic (gm)
01.1.7.4.1.03|Carrot
01.1.7.4.1.04|Radish
01.1.7.4.1.05|Jackfruit
01.1.7.5.1.01|Potato
01.1.7.6.1.01|Arhar, Tur
01.1.7.6.1.02|Moong
01.1.7.6.1.03|Urd
01.1.7.6.1.04|Masur
01.1.7.6.1.05|Gram: Split
01.1.7.6.1.06|Gram: Whole
01.1.7.9.1.02|Pickles (gm)
01.1.8.1.1.01|Sugar - Other Sources
01.1.8.1.1.02|Gur
01.1.8.1.1.03|Sugar - PDS
01.1.8.3.1.02|Honey
01.1.8.6.1.01|Ice-cream
01.1.8.9.1.02|Candy, Misri
01.1.9.2.1.01|Baby Food
01.1.9.3.1.01|Salt
01.1.9.4.1.01|Dry Chillies (gm)
01.1.9.4.1.02|Jeera (gm)
01.1.9.4.1.03|Dhania (gm)
01.1.9.4.1.04|Ginger (gm)
01.1.9.4.1.05|Turmeric (gm)
01.1.9.4.1.06|Curry Powder (gm)
01.1.9.4.1.07|Black Pepper (gm)
01.1.9.4.1.08|Tamarind (gm)
01.1.9.4.1.09|Oilseeds (gm)
01.1.9.9.1.01|Papad, Bhujia, Namkeen, Mixture, Chanachur
01.2.1.0.1.01|Fruit Juice and Shake (litre)
01.2.2.0.1.01|Coffee: Powder (gm)
01.2.3.0.1.01|Tea: Leaf (gm)
01.2.5.0.1.01|Mineral Water (litre)
01.3.0.0.2.01|Grinding Charges
02.1.1.0.1.01|Foreign/refined Liquor or Wine (litre)
02.1.1.0.1.02|Country Liquor (litre)
02.1.2.2.1.01|Toddy (litre)
02.1.3.0.1.01|Beer (litre)
02.3.0.1.1.01|Cigarettes (no.)
02.3.0.2.1.01|Cheroot (no.)
02.3.0.9.1.02|Pan: Finished (no.)
02.3.0.9.1.03|Bidi (no.)
02.3.0.9.1.04|Ingredients for Pan (gm)
02.3.0.9.1.05|Leaf Tobacco (gm)
02.3.0.9.1.06|Pan: Leaf (no.)
02.3.0.9.1.07|Hookah Tobacco (gm)
02.3.0.9.1.08|Snuff (gm)
03.1.2.2.1.01|Saree (no.)
03.1.3.1.1.01|Gamchha, Towel, Handkerchief (no.)
03.1.3.1.1.02|Shawl, Chaddar (no.)
03.1.4.1.2.01|Washerman, Laundry, Ironing
03.1.4.2.2.01|Tailor
04.1.1.0.2.01|House Rent, Garage Rent
04.3.1.1.1.01|Plugs, Switches & Other Electrical Fittings
04.3.2.0.2.01|Residential Building & Land (cost of Repairs Only)
04.3.2.0.2.03|Watch Man Charges (other Cons Taxes)
04.4.1.1.2.01|Water Charges
04.4.4.9.2.01|Sweeper
04.5.1.0.2.01|Electricity (std. Unit)
04.5.2.2.1.01|LPG [excl. Conveyance]
04.5.3.0.1.01|Kerosene – Other Sources (litre)
04.5.3.0.1.02|Kerosene – PDS (litre)
04.5.4.1.1.01|Coal
04.5.4.2.1.01|Firewood and Chips
04.5.4.3.1.01|Charcoal
04.5.4.9.1.01|Dung Cake
05.1.1.1.1.01|Chair, Stool, Bench, Table
05.1.1.1.1.02|Almirah, Dressing Table
05.1.1.1.1.03|Bedstead
05.1.1.4.1.01|Carpet, Daree & Other Floor Mattings
05.2.1.1.1.01|Cloth for Upholstery, Curtains, Tablecloth, etc. (metre)
05.2.1.2.1.01|Bed Sheet, Bed Cover (no.)
05.2.1.2.1.02|Rug, Blanket (no.)
05.2.1.2.1.05|Mosquito Net (no.)
05.3.1.1.1.01|Refrigerator
05.3.1.1.1.02|Stove, Gas Burner
05.3.1.2.1.01|Washing Machine
05.3.1.9.1.01|Water Purifier
05.3.1.9.1.03|Sewing Machine
05.3.2.9.1.01|Electric Fan
05.3.2.9.1.02|Bathroom and Sanitary Equipment
05.3.2.9.1.03|Electric Iron, Heater, Toaster, Oven & Other Electric Heating Appliances
05.4.0.1.1.01|Glassware
05.4.0.3.1.02|Stainless Steel Utensils
05.4.0.3.1.07|Pressure Cooker/ Pressure Pan
05.5.2.2.1.02|Electric Batteries
05.6.1.1.1.01|Washing Soap/soda/powder
05.6.1.9.1.01|Incense (agarbatti), Room Freshener
05.6.1.9.1.02|Mosquito Repellent, Insecticide, Acid etc.
05.6.1.9.1.04|Matches (box)
05.6.1.9.1.05|Candle (no.)
05.6.2.1.2.01|Domestic Servant/cook
06.1.1.1.1.01|Medicine (non-institutional)
06.1.2.2.1.01|Family Planning Devices
06.1.3.1.1.01|Spectacles
06.2.3.1.2.01|Doctor’s/ Surgeon’s Fee-first Consultation (non-institutional)
06.3.1.0.2.01|Hospital & Nursing Home Charges
06.4.1.0.2.01|X-ray, Ecg, Pathological Test, etc. (non-institutional)
07.1.1.1.1.01|Motor Car, Jeep
07.1.2.0.1.01|Motor Cycle, Scooter
07.1.3.0.1.01|Bicycle(without Accessories)
07.2.1.1.1.01|Tyres & Tubes
07.2.2.1.1.01|Diesel for Vehicle
07.2.2.2.1.01|Petrol for Vehicle
07.3.1.1.2.01|Railway Fare
07.3.2.9.2.02|Rickshaw (hand Drawn & Cycle) Fare
07.3.3.1.2.01|Air Fare (normal): Economy Class(adult)
07.3.4.0.2.01|Steamer, Boat Fare
08.1.2.0.1.01|Mobile Handset
08.1.3.1.1.01|PC/ Laptop/ Other Peripherals Incl. Software
08.1.4.0.1.01|Television
08.3.3.0.2.01|Internet Expenses
08.3.4.0.2.01|Telephone Charges: Mobile
08.3.4.0.2.02|Telephone Charges: Landline*
08.3.9.2.1.01|Monthly Charges for Cable Tv Connection
09.1.1.1.1.01|Camera & Photographic Equipment
09.3.1.2.1.01|Flower (fresh): All Purposes
09.6.1.0.2.01|Cinema: New Release(normal Day)
09.6.3.0.1.01|Photography
09.7.1.1.1.01|Books, Journals: First Hand
09.7.2.1.1.01|Newspapers, Periodicals
10.5.0.1.2.01|Private Tutor/ Coaching Centre
11.1.1.1.1.01|Cooked Meals Purchased (no.)
11.1.1.2.1.01|Cooked Snacks Purchased [samosa, Puri, Paratha, Burger, Chowmein, Idli, Dosa, Vada, Chops, Pakoras, Pao Bhaji, Etc.]
11.2.0.1.2.01|Hotel Lodging Charges
13.1.2.0.1.01|Toilet Soap
13.1.2.0.1.04|Toothpaste, Toothbrush, Comb, etc.
13.1.2.0.1.07|Sanitary Napkins
13.1.2.0.1.09|Shaving Blades, Shaving Stick, Razor
13.1.2.0.1.10|Shaving Cream, Aftershave Lotion
13.1.3.2.2.01|Barber, Beautician, etc.
13.2.1.1.1.01|Gold
13.2.1.1.1.02|Silver
13.2.1.1.1.03|Clock, Watch
13.2.9.1.1.03|Umbrella, Raincoat
"""

# 2024-base group code: the 2012-base subgroup that covers the same goods, as MoSPI's code and name. Footwear was divided
# by material and is now divided by who wears it, so only the whole can be compared. Each needs an entry in WHOLE in
# index.html too.
WHOLE = {'03.2': ('3.1.02', 'Footwear')}

# Items that were split or merged, put together on the 2012 side. Key | 2012-base items, each with its weight in % of CPI.
# The weights are from Annexure III of MoSPI's "CPI: Changes in the Revised Series" and matter only when there are two.
# A key that is an item code is one 2024-base item. The others are entries of WHOLE in index.html, which lists their items.
JOINED = """
01.1.7.9.1.01|Besan=0.15725|Gram Products=0.02327
03.1.2.1.1.04|Dhoti (no.)=0.07465|Lungi (no.)=0.11463
03.1.2.4.1.01|School/college Uniform: Boys=0.16970|School/college Uniform: Girls=0.13530
03.1.1.0.1.01|Cloth for Shirt, Pyjama, Kurta, Salwar, etc. (metre)=0.67661|Cloth for Coat, Trousers, Suit, etc. (metre)=0.42346
wheat|Wheat/ Atta – PDS=0.17389|Wheat/ Atta – Other Sources=2.56052
biscuits|Biscuits, Chocolates, etc.=0.88308
noodles|Sewai, Noodles=0.03381
sweets|Prepared Sweets, Cake, Pastry=0.55402
sauces|Sauce, Jam, Jelly (gm)=0.02341
colddrinks|Cold Beverages: Bottled/canned (litre)=0.08850
cocoa|Other Beverages: Cocoa, Chocolate, etc.=0.08627
bedding|Pillow, Quilt, Mattress (no.)=0.04733|Bedding: Others=0.00055
cooling|Air Conditioner, Air Cooler=0.05368
bulbs|Electric Bulb, Tubelight=0.18174
plastics|Bucket, Water Bottle/ Feeding Bottle & Other Plastic Goods=0.06602
bus|Bus/tram Fare=1.36717|School Bus, Van, etc.=0.24583
taxi|Taxi, Auto-rickshaw Fare=0.56825
tuition|Tuition and Other Fees (school, College, Etc.)=2.89814
creams|Powder, Snow, Cream, Lotion and Perfume=0.39324
hair|Hair Oil, Shampoo, Hair Cream=0.45016
stationery|Stationery, Photocopying Charges=0.38800
"""


def read(url):
    for left in (3, 2, 1, 0):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'cpi-dashboard'}), timeout=60) as reply:
                return json.load(reply)
        except OSError:
            if not left:
                raise
            time.sleep(5)


def page(number):
    return read(URL + str(number))


def whole(code, name):
    """{(year, month): index} of a subgroup. It starts in 2013, a year before the items."""
    body = read(f'{WHOLE_URL}&subgroup_code={code}')
    rows = body['data']
    for number in range(2, body['meta_data']['totalPages'] + 1):
        rows += read(f'{WHOLE_URL}&subgroup_code={code}&page={number}')['data']
    out = {(int(r['year']), MONTHS.index(r['month'])): float(r['index']) for r in rows}
    if len(out) != len(rows) or {(r['subgroup'], r['state'], r['sector']) for r in rows} != {(name, 'All India', 'Combined')}:
        raise SystemExit(f'Unexpected rows for {name}')
    return out


def main():
    same = dict(line.split('|') for line in SAME.strip().splitlines())
    joined = {}
    for line in JOINED.strip().splitlines():
        key, *parts = line.split('|')
        joined[key] = [(name, float(weight)) for name, weight in (p.rsplit('=', 1) for p in parts)]
    used = list(same.values()) + [name for parts in joined.values() for name, _ in parts]
    if len(set(used)) != len(used) or set(same) & set(joined):
        raise SystemExit('An item is used twice')
    first = page(1)
    rows = list(first['data'])
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for body in pool.map(page, range(2, first['meta_data']['totalPages'] + 1)):
            rows += body['data']
    if len(rows) != first['meta_data']['totalRecords']:
        raise SystemExit(f"Got {len(rows)} rows, expected {first['meta_data']['totalRecords']}")
    found = {}
    for r in rows:
        index = r['index'] and float(r['index'])  # seasonal items have no index outside their season
        found[r['item'], int(r['year']), MONTHS.index(r['month'])] = index or None
    if len(found) != len(rows):
        raise SystemExit('Repeated rows')
    lost = set(used) - {k[0] for k in found}
    if lost:
        raise SystemExit(f'Not in the 2012-base series: {sorted(lost)}')
    wholes = {code: (name, whole(old, name)) for code, (old, name) in WHOLE.items()}
    years = range(min(k[0] for _, v in wholes.values() for k in v), max(k[1] for k in found) + 1)
    # A month without a row is null too: item indices were not published for March to May 2020.
    items = {code: {'n': name, 'v': [found.get((name, y, m)) for y in years for m in range(12)]} for code, name in same.items()}
    for key, parts in joined.items():
        total = sum(w for _, w in parts)
        v = []
        for y in years:
            for m in range(12):
                got = [found.get((name, y, m)) for name, _ in parts]
                v.append(None if None in got else round(sum(w * x for (_, w), x in zip(parts, got)) / total, 3))
        items[key] = {'n': [name for name, _ in parts] if len(parts) > 1 else parts[0][0], 'v': v}
    for code, (name, v) in wholes.items():
        items[code] = {'n': name, 'v': [v.get((y, m)) for y in years for m in range(12)]}
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump({'first': f'{years[0]}-01', 'items': items}, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(same)} items, {len(joined)} split or merged and {len(wholes)} subgroups, {years[0]} to {years[-1]}')


if __name__ == '__main__':
    main()
