# Fact sheet (excluded from DataHub sync)
Print everything below with one paste, from the dataset folder:

```
python3 - <<'E'
import csv
L=lambda n:list(csv.DictReader(open('data/'+n)))
Y=L('network-yearly.csv')
for g in ('All TGVs','East','International'): print(g,'Jan-Sep late %',[(r['year'],r['late_pct_jan_sep']) for r in Y if r['group']==g])
print('all TGVs, whole 2018:',[r['late_pct'] for r in Y if r['group']=='All TGVs' and r['year']=='2018'],'; 2026 Jan-Sep by group:',[(r['group'],r['late_pct_jan_sep']) for r in Y if r['year']=='2026'])
m=sorted(((float(r['late_pct']),r['month']) for r in L('network-monthly.csv') if r['group']=='All TGVs'),reverse=True); print(len(m),'months; worst',m[:6])
h=[a for a,b in m if '2026-01'<=b<='2026-06']; print('Jan-Jun 2026 on time',round(100-sum(h)/6,1))
S=sorted(L('route-summary.csv'),key=lambda r:-float(r['late_pct'])); d={(r['from'],r['to']):r for r in S}
print(len(S),'routes,',S[0]['first_month'],'to',S[0]['last_month'],'; worse than the year before:',sum(float(r['late_pct'])>float(r['late_pct_year_before']) for r in S))
for r in S[:12]+S[-5:]: print(r['from'],'>',r['to'],r['late_pct'],r['late_pct_year_before'])
s=d["Paris Gare de l'Est",'Stuttgart']; print('Stuttgart external causes %',s['cause_external_pct'],'; back',d['Stuttgart',"Paris Gare de l'Est"]['late_pct'],'; Paris > Macon',d['Paris Gare de Lyon','Mâcon Loché TGV']['late_pct'])
R=L('routes.csv'); print('Oct 2025 Paris > Stuttgart',[r['late_pct'] for r in R if r['from']=="Paris Gare de l'Est" and r['to']=='Stuttgart' and r['month']=='2025-10'])
q=[r for r in R if r['month'][:4]=='2018']; print('2018 routes added up',round(100*sum(int(r['trains_late']) for r in q)/sum(int(r['trains_run']) for r in q),1))
print('minutes Paris > Lyon, Nice',[(r['to'],r['scheduled_minutes']) for r in R if r['month']=='2026-09' and r['from']=='Paris Gare de Lyon' and r['to'] in ('Lyon Part-Dieu','Nice Ville')])
q=sorted((float(r['late_over_15_min_pct']),r['from'],r['to']) for r in S); print('over 15 minutes, lowest',q[:4],'highest',q[-2:])
print('withheld',{k:sum(k in r['note'] for r in R) for k in ('journey time withheld','late count withheld','counts over 30 and 60','count over 15','average delay')})
E
```

Printed on 23 December 2026:

```
All TGVs Jan-Sep late % [('2015', '10.14'), ('2016', '10.00'), ('2017', '11.12'), ('2018', '12.43'), ('2019', '9.35'), ('2020', '9.80'), ('2021', '8.71'), ('2022', '12.01'), ('2023', '12.08'), ('2024', '11.79'), ('2025', '12.98'), ('2026', '16.67')]
East Jan-Sep late % [('2015', '5.94'), ('2016', '5.85'), ('2017', '6.94'), ('2018', '9.43'), ('2019', '7.80'), ('2020', '8.36'), ('2021', '7.54'), ('2022', '8.74'), ('2023', '11.45'), ('2024', '10.99'), ('2025', '11.89'), ('2026', '16.84')]
International Jan-Sep late % [('2015', '10.62'), ('2016', '9.88'), ('2017', '10.63'), ('2018', '13.33'), ('2019', '8.98'), ('2020', '9.85'), ('2021', '9.32'), ('2022', '16.63'), ('2023', '14.41'), ('2024', '12.24'), ('2025', '17.39'), ('2026', '23.56')]
all TGVs, whole 2018: ['12.26'] ; 2026 Jan-Sep by group: [('All TGVs', '16.67'), ('Atlantic', '13.52'), ('East', '16.84'), ('North', '18.38'), ('South-East', '16.95'), ('International', '23.56'), ('Ouigo', '16.71')]
141 months; worst [(22.15, '2026-06'), (20.94, '2026-07'), (20.29, '2022-07'), (19.99, '2026-01'), (18.3, '2018-07'), (17.07, '2026-08')]
Jan-Jun 2026 on time 83.8
121 routes, 2025-10 to 2026-09 ; worse than the year before: 117
Paris Gare de l'Est > Stuttgart 58.4 42.1
Italy > Paris Gare de Lyon 36.9 31.1
Mâcon Loché TGV > Paris Gare de Lyon 33.9 28.4
Paris Gare de l'Est > Frankfurt 33.4 27.6
Chambéry Challes-les-Eaux > Paris Gare de Lyon 32.6 27.1
Lyon Part-Dieu > Marne-la-Vallée 31.7 25.2
Douai > Paris Gare du Nord 28.0 20.3
Lyon Part-Dieu > Marseille Saint-Charles 27.8 22.2
Arras > Paris Gare du Nord 27.6 21.7
Lyon Part-Dieu > Lille 27.3 25.9
Marne-la-Vallée > Marseille Saint-Charles 25.8 19.8
Lyon Part-Dieu > Montpellier 25.5 23.5
Paris Gare de l'Est > Reims 10.5 10.4
Paris Gare Montparnasse > Brest 10.4 7.9
Lausanne > Paris Gare de Lyon 10.1 7.7
Paris Gare Montparnasse > Saint-Malo 10.1 10.5
Zurich > Paris Gare de Lyon 8.3 8.8
Stuttgart external causes % 81.1 ; back 22.9 ; Paris > Macon 15.0
Oct 2025 Paris > Stuttgart ['87.92']
2018 routes added up 17.8
minutes Paris > Lyon, Nice [('Lyon Part-Dieu', '119'), ('Nice Ville', '351')]
over 15 minutes, lowest [(5.4, 'Reims', "Paris Gare de l'Est"), (6.2, "Paris Gare de l'Est", 'Reims'), (6.2, 'Tours', 'Paris Gare Montparnasse'), (6.5, 'Paris Gare de Lyon', 'Le Creusot Montceau Montchanin TGV')] highest [(36.9, 'Italy', 'Paris Gare de Lyon'), (58.4, "Paris Gare de l'Est", 'Stuttgart')]
withheld {'journey time withheld': 147, 'late count withheld': 1, 'counts over 30 and 60': 365, 'count over 15': 31, 'average delay': 49}
```
