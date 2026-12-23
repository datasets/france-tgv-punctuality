"""Build data/*.csv from SNCF's punctuality files in archive/.
    python3 scripts/build.py        (standard library only)

network-yearly.csv   all TGVs and each group of lines, by year: mean of the monthly rates
network-monthly.csv  the same by month, as SNCF publishes them
route-summary.csv    one row per route and direction: the latest 12 months against the 12 before
routes.csv           one row per route, direction and month
stations.csv         station names, countries and the names SNCF's file uses

SNCF says the route file must not be added up into a rate for the whole network, because one train can
count on several routes, so the network figures come from SNCF's own network files.
scripts/stations.csv maps SNCF's station names, so a new or renamed station stops the build until someone
adds it. Also stops if columns change, a key repeats, a month is missing or history shrinks.
"""
import csv, pathlib
from collections import defaultdict
from statistics import mean, median

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAUSES = {"prct_cause_externe": "cause_external_pct", "prct_cause_infra": "cause_track_pct",
          "prct_cause_gestion_trafic": "cause_traffic_pct", "prct_cause_materiel_roulant": "cause_train_fault_pct",
          "prct_cause_gestion_gare": "cause_station_pct", "prct_cause_prise_en_charge_voyageurs": "cause_passengers_pct"}
ROUTE_HEAD = ["date", "service", "gare_depart", "gare_arrivee", "duree_moyenne", "nb_train_prevu", "nb_annulation",
              "nb_train_depart_retard", "nb_train_retard_arrivee", "retard_moyen_arrivee", "retard_moyen_tous_trains_arrivee",
              "nb_train_retard_sup_15", "nb_train_retard_sup_30", "nb_train_retard_sup_60", *CAUSES]
GROUPS = {"Atlantique": "Atlantic", "Est": "East", "Nord": "North", "Sud-Est": "South-East", "Europe": "International", "OUIGO": "Ouigo"}
ALL = "All TGVs"
# SNCF's over-30 and over-60 counts for these months are wrong: over-30 is negative or below over-60 on almost every route
BAD_30_60 = {"2025-01", "2025-02", "2025-03"}
# A planned journey time under 0.8 or over 1.4 times the route's own median is withheld as wrong. Most are international
# routes in 2018 to 2020, where SNCF seems to have timed only part of the trip (Barcelona to Paris in 35 minutes)
TIME_LOW, TIME_HIGH = 0.8, 1.4


def stop(msg):
    raise SystemExit(f"build: {msg}")


def read(name, head):
    with open(ROOT / "archive" / name, newline="", encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        if r.fieldnames != head:
            stop(f"{name}: columns changed: {r.fieldnames}")
        return list(r)


def months(first, last):
    y, m = map(int, first.split("-"))
    out = []
    while f"{y}-{m:02d}" <= last:
        out.append(f"{y}-{m:02d}")
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return out


def fmt(v, d=1):
    return "" if v is None else f"{v:.{d}f}"


def write(name, header, rows, key):
    keys = [tuple(r[:key]) for r in rows]
    if len(set(keys)) != len(keys):
        stop(f"{name}: repeated key")
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"data/{name}: {len(rows)} rows")


# --- whole network and groups of lines
rate = defaultdict(dict)  # group -> month -> (late arrivals %, late departures %)
for r in read("national.csv", ["date", "regularite_composite", "ponctualite_origine"]):
    if r["date"] in rate[ALL]:
        stop(f"national.csv: {r['date']} repeats")
    rate[ALL][r["date"]] = (100 - float(r["regularite_composite"]), 100 - float(r["ponctualite_origine"]))
for r in read("lines.csv", ["date", "axe", "regularite_composite", "ponctualite_origine"]):
    if r["axe"] not in GROUPS:
        stop(f"new group of lines: {r['axe']}")
    g = GROUPS[r["axe"]]
    if r["date"] in rate[g]:
        stop(f"lines.csv: {g} {r['date']} repeats")
    if not r["regularite_composite"]:
        if (g, r["date"]) != ("Ouigo", "2020-04"):  # no Ouigo trains ran in the first lockdown
            stop(f"lines.csv: {g} {r['date']} is blank")
        rate[g][r["date"]] = (None, None)
        continue
    rate[g][r["date"]] = (100 - float(r["regularite_composite"]), 100 - float(r["ponctualite_origine"]))
last = max(rate[ALL])
if set(rate) != {ALL, *GROUPS.values()}:
    stop(f"groups of lines gone: {set(GROUPS.values()) - set(rate)}")
for g in rate:
    if sorted(rate[g]) != months("2015-12" if g == "Ouigo" else "2015-01", last):
        stop(f"{g}: months missing")
    for m, v in rate[g].items():
        if v[0] is not None and not (0 <= v[0] < 60 and 0 <= v[1] < 80):
            stop(f"{g} {m}: implausible {v}")
order = [ALL, *GROUPS.values()]
write("network-monthly.csv", ["group", "month", "late_pct", "late_departures_pct"],
      [[g, m, fmt(rate[g][m][0], 2), fmt(rate[g][m][1], 2)] for g in order for m in sorted(rate[g])], 2)
yearly = []
for g in order:
    for y in sorted({m[:4] for m in rate[g]}):
        v = {m[5:]: x for m, x in rate[g].items() if m[:4] == y and x[0] is not None}
        jan_sep = [v[k][0] for k in v if k <= "09"]
        yearly.append([g, y, len(v), fmt(mean(x[0] for x in v.values()), 2),
                       fmt(mean(jan_sep), 2) if len(jan_sep) == 9 else "", fmt(mean(x[1] for x in v.values()), 2)])
write("network-yearly.csv", ["group", "year", "months", "late_pct", "late_pct_jan_sep", "late_departures_pct"], yearly, 2)

# --- routes
with open(ROOT / "scripts" / "stations.csv", newline="", encoding="utf-8") as f:
    stations = {r["source_name"]: r for r in csv.DictReader(f)}
parts, seen = defaultdict(list), set()
for r in read("routes.csv", ROUTE_HEAD):
    for k in ("gare_depart", "gare_arrivee"):
        if r[k] not in stations:
            stop(f"station not in scripts/stations.csv: {r[k]}")
    if r["service"] not in ("National", "International"):
        stop(f"new service: {r['service']}")
    key = (r["date"], r["gare_depart"], r["gare_arrivee"])
    if (key, r["service"]) in seen:
        stop(f"repeated key {key} {r['service']}")
    seen.add((key, r["service"]))
    x = {"minutes": int(r["duree_moyenne"]), "planned": int(r["nb_train_prevu"]), "cancelled": int(r["nb_annulation"]),
         "late_dep": int(r["nb_train_depart_retard"]), "late": int(r["nb_train_retard_arrivee"]),
         "avg_late": float(r["retard_moyen_arrivee"]), "avg_all": float(r["retard_moyen_tous_trains_arrivee"]),
         "o15": int(r["nb_train_retard_sup_15"]), "o30": int(r["nb_train_retard_sup_30"]), "o60": int(r["nb_train_retard_sup_60"]),
         "causes": [float(r[c]) for c in CAUSES]}
    x["run"] = max(0, x["planned"] - x["cancelled"])
    if x["late"] > x["run"] or min(x["planned"], x["cancelled"], x["late"], x["late_dep"], x["o15"], x["o60"]) < 0:
        stop(f"impossible counts: {r}")
    parts[key].append(x)
used = {s for k in parts for s in k[1:]}
if used != set(stations):
    stop(f"stations gone from the file: {set(stations) - used}")
all_months = months("2018-01", max(k[0] for k in parts))
if sorted({k[0] for k in parts}) != all_months or all_months[-1] != last:
    stop(f"route months have gaps, or end at {all_months[-1]} when the network file ends at {last}")
for m in all_months:
    n = sum(k[0] == m for k in parts)
    if not 115 <= n <= 135:
        stop(f"{m}: {n} routes")


def weighted(rows, field, by):
    w = sum(x[by] for x in rows)
    return sum(x[field] * x[by] for x in rows) / w if w else None


def causes(rows):
    """Shares of late trains by cause, weighted by late trains; None where SNCF gives none."""
    rows = [x for x in rows if x["late"] and sum(x["causes"]) > 50]
    w = sum(x["late"] for x in rows)
    return [sum(x["causes"][i] * x["late"] for x in rows) / w if w else None for i in range(6)]


times = defaultdict(list)
for key, rows in parts.items():
    m = weighted(rows, "minutes", "run")
    if m:
        times[key[1:]].append(m)
usual = {k: median(v) for k, v in times.items()}

merged, out, notes_n = {}, [], defaultdict(int)
for key in sorted(parts, key=lambda k: (stations[k[1]]["station"], stations[k[2]]["station"], k[0])):
    rows, notes = parts[key], []  # July to September 2025 split some routes into national and international trains: added up
    t = {f: sum(x[f] for x in rows) for f in ("planned", "cancelled", "run", "late", "late_dep", "o15", "o30", "o60")}
    minutes = weighted(rows, "minutes", "run") or None
    avg_late, avg_all = weighted(rows, "avg_late", "late"), weighted(rows, "avg_all", "run")
    if not t["run"]:
        notes.append("no trains ran")
        t["late"] = t["late_dep"] = t["o15"] = t["o30"] = t["o60"] = None
        minutes = None
    else:
        if avg_late is not None and avg_late < 5 or avg_all < -15:
            notes.append("average delay withheld")
            avg_late = avg_all = None
        if minutes and not TIME_LOW * usual[key[1:]] <= minutes <= TIME_HIGH * usual[key[1:]]:
            notes.append("journey time withheld")
            minutes = None
        if usual[key[1:]] > 180 and t["run"] >= 10 and t["late"] == t["run"] and not t["o15"]:
            # every train late, yet none by the 15 minutes that counts as late on a trip this long
            if key[0] >= all_months[-24]:
                stop(f"late count can't be right in the summary months: {key}")
            notes.append("late count withheld")
            t["late"] = t["o15"] = t["o30"] = t["o60"] = None
        elif key[0] in BAD_30_60 or not t["o60"] <= t["o30"] <= max(t["o15"], t["late"]):
            notes.append("counts over 30 and 60 minutes withheld")
            t["o30"] = t["o60"] = None
        if t["o15"] is not None and (t["o15"] > t["late"] or t["o30"] is not None and t["o30"] > t["o15"]):
            notes.append("count over 15 minutes withheld")
            t["o15"] = None
        if t["late"] and causes(rows)[0] is None:
            notes.append("no causes given")
    for n in notes:
        notes_n[n] += 1
    a, b = stations[key[1]], stations[key[2]]
    merged[key] = {"run": t["run"], "planned": t["planned"], "cancelled": t["cancelled"], "late": t["late"] or 0,
                   "o15": t["o15"], "o60": t["o60"], "causes": rows}
    out.append([a["station"], b["station"], key[0], a["iso2"], b["iso2"], fmt(minutes, 0), t["planned"], t["cancelled"], t["run"],
                *("" if t[f] is None else t[f] for f in ("late",)), fmt(100 * t["late"] / t["run"], 2) if t["late"] is not None else "",
                *("" if t[f] is None else t[f] for f in ("o15", "o30", "o60")), fmt(avg_late), fmt(avg_all),
                "" if t["late_dep"] is None else t["late_dep"], *(fmt(c) for c in causes(rows)), "; ".join(notes)])
write("routes.csv", ["from", "to", "month", "from_iso2", "to_iso2", "scheduled_minutes", "trains_planned", "trains_cancelled", "trains_run",
                     "trains_late", "late_pct", "late_over_15_min", "late_over_30_min", "late_over_60_min", "average_delay_late_trains",
                     "average_delay_all_trains", "trains_departing_late", *CAUSES.values(), "note"], out, 3)
print("notes:", dict(notes_n))

now, before = all_months[-12:], all_months[-24:-12]
summary = []
for a, b in sorted({k[1:] for k in merged if k[0] in now}, key=lambda k: (stations[k[0]]["station"], stations[k[1]]["station"])):
    def total(ms):
        rows = [merged[m, a, b] for m in ms if (m, a, b) in merged]
        t = {f: sum(x[f] for x in rows) for f in ("run", "planned", "cancelled", "late")}
        t["n"], t["rows"] = sum(x["run"] > 0 for x in rows), rows
        return t
    t, p = total(now), total(before)
    o15, o60 = (None if any(x[f] is None and x["run"] for x in t["rows"]) else sum(x[f] or 0 for x in t["rows"]) for f in ("o15", "o60"))
    sa, sb = stations[a], stations[b]
    summary.append([sa["station"], sb["station"], sa["country"], sb["country"], now[0], now[-1], t["n"], t["run"], t["late"],
                    fmt(100 * t["late"] / t["run"]), fmt(100 * p["late"] / p["run"]) if p["n"] == 12 else "",
                    fmt(100 * o15 / t["run"]) if o15 is not None else "",
                    fmt(100 * o60 / t["run"]) if o60 is not None else "", fmt(100 * t["cancelled"] / t["planned"]),
                    *(fmt(c) for c in causes([y for x in t["rows"] for y in x["causes"]]))])
write("route-summary.csv", ["from", "to", "from_country", "to_country", "first_month", "last_month", "months_with_trains", "trains_run", "trains_late",
                            "late_pct", "late_pct_year_before", "late_over_15_min_pct", "late_over_60_min_pct", "cancelled_pct", *CAUSES.values()], summary, 2)
write("stations.csv", ["station", "country", "iso2", "source_name"],
      sorted([s["station"], s["country"], s["iso2"], s["source_name"]] for s in stations.values()), 1)
