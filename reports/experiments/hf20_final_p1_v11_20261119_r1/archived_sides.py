"""Describe prior funded books using only authenticated 2021–2024 CSV summaries."""
import csv
from itertools import product
from decimal import Decimal
from .verify_archive import OUT, REF, ROSTER


def describe() -> None:
    for name,source in [('SIDE_COSTS_AND_EXPOSURE','ALL_ACCOUNT_SCORES'),('ARCHIVED_ANNUAL_SIDES','ANNUAL_RESULTS')]:
        rows=[]
        with (REF/(source+'.csv')).open() as stream:
            for record in csv.DictReader(stream):
                if not record['net_USD'] or record.get('status','COMPLETE_EXPLORATORY')!='COMPLETE_EXPLORATORY':
                    continue
                fields=['algorithm_id','account_id','lane','net_USD','Sharpe','max_drawdown','mean_RTH_gross','commission','spread','impact','borrow']
                row={k:record[k] for k in fields}
                for key in ('year','mean_RTH_long','mean_RTH_short','turnover_raw_USD','top_contributor','open_positions_2024'):
                    if key in record:
                        row[key]=record[key]
                for side in ('LONG','SHORT'):
                    price,actions,cost=(Decimal(record[side+'_'+k]) for k in ('price','actions','cost'))
                    row.update({side+'_price':str(price),side+'_actions':str(actions),side+'_cost':str(cost),side+'_net':str(price+actions-cost)})
                rows.append(row)
        with (OUT/(name+'.csv')).open('x') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    with (OUT/'NEW_VARIANT_ACCOUNT_SCORES.csv').open('x') as stream:
        writer=csv.writer(stream)
        writer.writerow(['algorithm_id','cadence','method','arm','status','net_USD'])
        for (sid,cadence),method,arm in product(ROSTER.items(),('B','C'),('H1','H2','L1','L2','S1','J1')):
            writer.writerow([sid,cadence,method,arm,'NOT_FUNDED_G0_BOUNDARY_HOLD',None])


if __name__=='__main__':
    describe()
