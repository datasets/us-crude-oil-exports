#!/usr/bin/env python3
"""US crude oil exports by country of destination, every month since 1973, from the US Energy Information Administration.

pip install xlrd==2.0.1
python3 scripts/build.py            fetch, save in archive/, build data/
python3 scripts/build.py --offline  rebuild from archive/
Then python3 scripts/guard.py ... (see .github/workflows/update.yml) compares with the published version.
"""
import csv, datetime, gzip, re, sys, time, urllib.request
from pathlib import Path
import xlrd
ROOT = Path(__file__).resolve().parent.parent
live = "--offline" not in sys.argv
def workbook(url):
    raw_file = ROOT / "archive" / (url.rsplit("/", 1)[1].lower() + ".gz")
    if live:
        req = urllib.request.Request(url, headers={"User-Agent": "DataHub (+https://datahub.io)"})
        for i in range(5):
            try: raw = urllib.request.urlopen(req, timeout=180).read(); break
            except OSError:
                if i == 4: raise
                time.sleep(15 * (i + 1))
        raw_file.write_bytes(gzip.compress(raw, 9, mtime=0))
    book = xlrd.open_workbook(file_contents=gzip.decompress(raw_file.read_bytes())); s = book.sheet_by_name("Data 1")
    days = [xlrd.xldate_as_datetime(s.cell_value(r, 0), book.datemode).date().isoformat() for r in range(3, s.nrows)]
    out = {}
    for c in range(1, s.ncols):
        h = re.sub(r"\s+", " ", str(s.cell_value(2, c))).strip(); assert h not in out, ("heading twice", h)
        out[h] = {d: s.cell_value(r + 3, c) for r, d in enumerate(days) if s.cell_type(r + 3, c) == xlrd.XL_CELL_NUMBER}
    return days, out
def write(name, rows):
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as h:
        w = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)

URL = "https://www.eia.gov/dnav/pet/xls/PET_MOVE_EXPC_A_EPC0_EEX_MBBLPD_M.xls"
START, NAMED = "1973-01-01", "1993-01-01"   # first month kept, first month with countries
CODES = """Algeria DZA;Argentina ARG;Aruba ABW;Australia AUS;Bahama Islands BHS;Belarus BLR;Belgium BEL;Brazil BRA;British Indian Ocean Territory IOT;Bulgaria BGR;Bermuda BMU;Cameroon CMR;Canada CAN;Cayman Islands CYM;Chile CHL;China CHN;Colombia COL;Costa Rica CRI;Croatia HRV;Curacao CUW;Denmark DNK;Dominica DMA;Dominican Republic DOM;El Salvador SLV;Finland FIN;France FRA;Georgia GEO;Germany DEU;Gibraltar GIB;Greece GRC;Guatemala GTM;Honduras HND;Hong Kong HKG;India IND;Indonesia IDN;Ireland IRL;Israel ISR;Italy ITA;Jamaica JAM;Japan JPN;Korea KOR;Kuwait KWT;Liberia LBR;Lithuania LTU;Malaysia MYS;Malta MLT;Marshall Islands MHL;Martinique MTQ;Mexico MEX;Netherlands NLD;Netherlands Antilles ANT;New Zealand NZL;Nicaragua NIC;Nigeria NGA;Norway NOR;Pakistan PAK;Panama PAN;Peru PER;Philippines PHL;Poland POL;Portugal PRT;Puerto Rico PRI;Russia RUS;Saint Lucia LCA;Saudi Arabia SAU;Singapore SGP;South Africa ZAF;Spain ESP;Sri Lanka LKA;Sweden SWE;Switzerland CHE;Taiwan TWN;Thailand THA;Togo TGO;Trinidad and Tobago TTO;Turkiye TUR;Ukraine UKR;United Arab Emirates ARE;United Kingdom GBR;Uruguay URY;Venezuela VEN;Vietnam VNM;Virgin Islands VIR;South Korea KOR;Egypt EGY;Morocco MAR;Romania ROU;Estonia EST;Latvia LVA;Cyprus CYP;Bangladesh BGD;Brunei BRN;Ecuador ECU;Slovenia SVN;Oman OMN;Qatar QAT;Angola AGO;Ghana GHA;Ivory Coast (Cote d'Ivore) CIV;Senegal SEN;Tunisia TUN;Bahrain BHR;Mauritius MUS;Mozambique MOZ;Kenya KEN;Cuba CUB;Iceland ISL;Albania ALB;Austria AUT;Czech Republic CZE;Hungary HUN"""
ISO = dict(x.rsplit(" ", 1) for x in CODES.split(";"))
PLAIN = {"Bahama Islands": "Bahamas", "Ivory Coast (Cote d'Ivore)": "Ivory Coast", "Turkiye": "Türkiye", "Virgin Islands": "US Virgin Islands", "Korea": "South Korea", "Curacao": "Curaçao"}
MAIN = {"Netherlands": "netherlands", "South Korea": "south_korea", "Japan": "japan", "Canada": "canada", "China": "china", "India": "india"}
ALL = "U.S. Exports of Crude Oil (Thousand Barrels per Day)"
days, cols = workbook(URL)
month = lambda d: d[:7] + "-01"
total = {month(d): v for d, v in cols[ALL].items()}
countries = {}
for h, t in cols.items():
    if h == ALL: continue
    m = re.fullmatch(r"U\.S\. Exports to (.+) of Crude Oil \(Thousand Barrels per Day\)", h); assert m, ("heading or unit changed", h)
    assert m[1] in ISO, ("new country name: add its code", m[1]); c = PLAIN.get(m[1], m[1]); assert c not in countries, ("country twice", c)
    countries[c] = {month(d): v for d, v in t.items()}; ISO[c] = ISO[m[1]]
assert len(countries) >= 83 and set(MAIN) <= set(countries), len(countries)
months = [month(d) for d in days if month(d) >= START]; num = lambda m: int(m[:4]) * 12 + int(m[5:7])
assert months[0] == START and len(months) >= 645 and all(num(b) - num(a) == 1 for a, b in zip(months, months[1:])), "short file or a month missing"
if live: assert (datetime.date.today() - datetime.date.fromisoformat(months[-1])).days <= 150, ("source has stopped", months[-1])
rows, out, gap = [], [], {}
for m in months:
    assert m in total and 0 <= total[m] < 12000 and (m < "2018" or total[m] > 800), ("implausible", m, total.get(m))
    here = {c: t[m] for c, t in countries.items() if round(t.get(m, 0)) > 0}
    if m >= NAMED: gap[m] = total[m] - sum(t.get(m, 0) for t in countries.values()); assert abs(gap[m]) <= max(80, .02 * total[m]), ("countries do not add up to the total", m, gap[m])
    else: assert not here, ("countries before 1993", m)
    rows.append({"month": m, "total": f"{total[m]:.0f}", **{k: f"{countries[c].get(m, 0):.0f}" if m >= NAMED else "" for c, k in MAIN.items()}})
    out += [{"month": m, "country": c, "iso3": ISO[c], "thousand_barrels_a_day": f"{v:.0f}"} for c, v in sorted(here.items())]
f = ROOT / "data" / "by-country.csv"
if f.exists():   # countries mixed up: many published figures gone or very different
    key = lambda r: (r["month"], r["country"]); new = {key(r): int(r["thousand_barrels_a_day"]) for r in out}; old = {key(r): int(r["thousand_barrels_a_day"]) for r in csv.DictReader(open(f))}
    # neighbouring countries swapped in the newest months would show here only next month; the total and six main buyers are checked by guard.py
    odd = [k for k, v in old.items() if abs(new.get(k, 0) - v) > max(25, .25 * v)]; assert len(odd) <= 60, ("country history rewritten", len(odd), odd[:4])
write("monthly", rows); write("by-country", out)
print(len(rows), "months to", months[-1], "|", len(out), "country rows | largest gap", max(gap.values(), key=abs), "|", rows[-1])
