One in six of France's high-speed trains arrived late in the first nine months of 2026. That is the worst January to September since SNCF's figures begin in 2015, when it was one in ten. The dataset covers the whole network by month since 2015 and each route since 2018, with cancellations, delays and their causes.

Updated monthly: a job checks SNCF's files each month, and SNCF adds new months a few times a year. The newest is September 2026.

## What stands out

- **2026 has had three of the four worst months since 2015.** In June 22% of TGVs arrived late, the highest share of all; July and January were close behind at 21% and 20%. SNCF [points to](https://www.groupe-sncf.com/medias-publics/2026-07/cp-resultats-semestriels-2026-groupe-sncf.pdf) winter storms and the heatwaves of May and June for the first half of the year.
- **Almost every route got worse.** In the twelve months to September 2026, 117 of the 121 routes had a larger share of late trains than in the twelve months before.
- **Paris to Stuttgart is late more often than not.** 58% of its trains arrived late in those twelve months; coming back, it was 23%. SNCF puts four in five of the late trains to Stuttgart down to "external causes".
- **Direction matters.** From Mâcon to Paris, 34% of trains arrived late; from Paris to Mâcon, 15%.
- **Short routes do best on a single limit.** Count only trains more than 15 minutes late, and Reims to Paris is lowest at 5%. By SNCF's own rule, which allows long trips more time, Zurich to Paris is lowest at 8%.

## Data

- `data/network-yearly.csv`: share of trains late, for all TGVs and six groups of lines, by year. Start here, and use `late_pct_jan_sep` to compare 2026 with earlier years.
- `data/network-monthly.csv`: the same by month.
- `data/route-summary.csv`: the latest twelve months for each route and direction.
- `data/routes.csv`: each route and direction by month. `note` says why a value is blank.
- `data/stations.csv`: station names, countries and SNCF's own spellings.

## Caveats

- **"Late" depends on the length of the trip:** 5 minutes for trips under an hour and a half, 10 minutes up to three hours, 15 minutes beyond that. To compare short routes with long ones, use `late_over_15_min_pct`.
- **Don't add up the routes to get a national rate.** One train can count on several routes, and SNCF says not to. The network files are SNCF's own. AQST, the transport quality watchdog, does add up routes and gets higher rates: [17.8% for 2018](https://www.vie-publique.fr/files/rapport/pdf/194000370.pdf), against 12.3% here.
- **Yearly rates average the monthly ones,** because SNCF gives no train numbers for the network. Cancelled trains don't count as late.
- **International routes are shaky before 2021.** Many of SNCF's journey times there are far too short, such as Barcelona to Paris in 35 minutes, and some months use a shorter limit for "late". Journey times under 0.8 or over 1.4 times the route's median are left blank.
- **Other impossible figures are blank too,** chiefly the counts over 30 and 60 minutes for January to March 2025, and Bordeaux to Tourcoing in September 2019, when every train was marked late but none by 15 minutes.
- **Not every high-speed train is here.** SNCF leaves out other companies' trains, such as Eurostar. It lists Italy as one destination, with no station.
- **Causes are SNCF's own labels.** "External" covers weather, obstacles, suspicious packages, vandalism and strikes.

## Source and licence

Source: SNCF Voyageurs and the Autorité de la qualité de service dans les transports (AQST), on SNCF Open Data: [by route](https://ressources.data.sncf.com/explore/dataset/regularite-mensuelle-tgv-aqst/), [whole network](https://ressources.data.sncf.com/explore/dataset/reglarite-mensuelle-tgv-nationale/) and [by group of lines](https://ressources.data.sncf.com/explore/dataset/regularite-mensuelle-tgv-axes/), downloaded on 23 December 2026. The [archived files](https://github.com/datasets/france-tgv-punctuality/tree/main/archive) leave out SNCF's free-text comments.

Licence: Open Database License 1.0 (ODbL). SNCF's page for each file says "Open Database License (ODbL)", and its [terms of use](https://data.sncf.com/pages/cgu/) offer the data "sous réserve du respect des conditions de l'Open Database License (licence OdbL)", that is, subject to that licence. If you publish a database built from this one, credit SNCF and share it under the same licence ([SNCF's guide](https://data.sncf.com/pages/licence)). This copy is under the ODbL too. DataHub translated and reshaped it, and worked out the yearly averages and the route summary.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/france-tgv-punctuality/blob/main/.github/workflows/update.yml) checks SNCF's files on the 9th of each month; they last changed on 2 October 2026. The build stops if columns, stations or the licence change, or a month is missing. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
