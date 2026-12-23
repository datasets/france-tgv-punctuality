"""Download SNCF's three TGV punctuality files into archive/.
    python3 scripts/fetch.py        (standard library only)

Writes routes.csv (by route and month, without SNCF's free-text comments), national.csv and
lines.csv (all TGVs, and by group of lines, by month), and sources.json (URL, bytes, sha256, date,
the licence SNCF states for each file).
"""
import datetime, hashlib, json, pathlib, time, urllib.parse, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
API = "https://ressources.data.sncf.com/api/explore/v2.1/catalog/datasets/"
ROUTE_COLUMNS = ["date", "service", "gare_depart", "gare_arrivee", "duree_moyenne", "nb_train_prevu", "nb_annulation",
                 "nb_train_depart_retard", "nb_train_retard_arrivee", "retard_moyen_arrivee", "retard_moyen_tous_trains_arrivee",
                 "nb_train_retard_sup_15", "nb_train_retard_sup_30", "nb_train_retard_sup_60", "prct_cause_externe",
                 "prct_cause_infra", "prct_cause_gestion_trafic", "prct_cause_materiel_roulant", "prct_cause_gestion_gare",
                 "prct_cause_prise_en_charge_voyageurs"]
FILES = [("routes.csv", "regularite-mensuelle-tgv-aqst", ROUTE_COLUMNS, "date,gare_depart,gare_arrivee,service"),
         ("national.csv", "reglarite-mensuelle-tgv-nationale", ["date", "regularite_composite", "ponctualite_origine"], "date"),
         ("lines.csv", "regularite-mensuelle-tgv-axes", ["date", "axe", "regularite_composite", "ponctualite_origine"], "date,axe")]


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)


ARCHIVE.mkdir(exist_ok=True)
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": []}
for name, dataset, columns, order in FILES:
    about = json.loads(get(API + dataset))["metas"]["default"]
    if "ODbL" not in (about["license"] or ""):
        raise SystemExit(f"fetch: {dataset}: the licence is now {about['license']!r}")
    url = API + dataset + "/exports/csv?" + urllib.parse.urlencode({"select": ",".join(columns), "order_by": order, "delimiter": ","})
    body = get(url)
    if not body.decode("utf-8-sig").startswith(",".join(columns)):
        raise SystemExit(f"fetch: {dataset}: columns changed: {body[:300]!r}")
    (ARCHIVE / name).write_bytes(body)
    print(f"{name}: {len(body)} bytes")
    meta["files"].append({"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                          "modified": about["modified"], "license": about["license"], "licenseUrl": about["license_url"]})
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
