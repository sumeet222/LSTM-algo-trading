"""Shared lossless exact-money sink and bounded streaming reconciliation."""
from __future__ import annotations
from collections import defaultdict
from decimal import Decimal,localcontext
from pathlib import Path
import hashlib
import struct
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from ..hybrid_screen_v02.report import MONEY

MONEY_TYPE=pa.decimal256(76,40)
CODEC='HF20_EXACT_MONEY_RESIDUAL_FLOAT_XOR_V2'
COST=('commission','spread','impact','borrow','funding')
FLOAT_RELATIONS={'gross_fraction_minutes':('long_fraction_minutes','short_fraction_minutes',1),
    'net_fraction_minutes':('long_fraction_minutes','short_fraction_minutes',-1),
    'held_name_minutes':('long_names_minutes','short_names_minutes',1)}


def float_bits(value: float) -> int:
    return struct.unpack('>Q',struct.pack('>d',value))[0]


def bits_float(value: int) -> float:
    return struct.unpack('>d',struct.pack('>Q',value))[0]


def money_pack(row: dict) -> dict:
    """Invertible linear residuals remove redundant digits, never book rounding."""
    with localcontext() as ctx:
        ctx.prec=100
        a={k:Decimal(str(row[k])) for k in MONEY}
        v=a.copy();cost=sum((a[k] for k in COST),Decimal(0))
        v['nav']=a['nav']-(100000+a['price_pnl']+a['action_pnl']-cost)
        v['cash']=a['cash']-a['nav']
        v['physical_value']=a['physical_value']-a['long_value']+a['short_value']
        v['restricted']=a['restricted']-Decimal('1.5')*a['short_value']
        v['price_pnl']=a['price_pnl']-a['LONG_price']
        v['SHORT_price']=a['SHORT_price']-a['price_pnl']+a['LONG_price']
        v['SHORT_actions']=a['SHORT_actions']-a['action_pnl']+a['LONG_actions']
        v['SHORT_cost']=a['SHORT_cost']-cost+a['LONG_cost']
        v['impact']=a['impact']-a['spread']
        v['residual']=a['residual']-v['nav']
        extra={k:x for k,x in row.items() if k not in MONEY}
        for name,(left,right,sign) in FLOAT_RELATIONS.items():
            if name in row and left in row and right in row:
                prediction=float(row[left])+sign*float(row[right])
                xor=float_bits(float(row[name]))^float_bits(prediction)
                extra['encoded_f64__'+name]=xor-(1<<64) if xor>=(1<<63) else xor
                del extra[name]
        return {**extra,'encoded__codec_version':2,
                **{'encoded__'+k:format(x.normalize(),'f') for k,x in v.items()}}


def money_unpack(row: dict) -> dict:
    if 'encoded__nav' not in row:return row
    with localcontext() as ctx:
        ctx.prec=100
        v={k:Decimal(row['encoded__'+k]) for k in MONEY}
        if row.get('encoded__codec_version',1)>=2:
            v['impact']+=v['spread']
            v['residual']+=v['nav']
        cost=sum((v[k] for k in COST),Decimal(0))
        v['price_pnl']+=v['LONG_price']
        v['nav']+=100000+v['price_pnl']+v['action_pnl']-cost
        v['cash']+=v['nav']
        v['physical_value']+=v['long_value']-v['short_value']
        v['restricted']+=Decimal('1.5')*v['short_value']
        v['SHORT_price']+=v['price_pnl']-v['LONG_price']
        v['SHORT_actions']+=v['action_pnl']-v['LONG_actions']
        v['SHORT_cost']+=cost-v['LONG_cost']
        result={**{k:x for k,x in row.items() if not k.startswith(('encoded__','encoded_f64__'))},**v}
        for name,(left,right,sign) in FLOAT_RELATIONS.items():
            if 'encoded_f64__'+name in row:
                prediction=float(row[left])+sign*float(row[right])
                result[name]=bits_float((int(row['encoded_f64__'+name])&((1<<64)-1))^float_bits(prediction))
        return result


def pack(table: pa.Table) -> pa.Table:
    table=table.sort_by([('account_id','ascending'),('date','ascending')]) if 'date' in table.column_names else table
    original=table.to_pylist()
    result=pa.Table.from_pylist([money_pack(row) for row in original])
    decoded=[money_unpack(row) for row in result.to_pylist()]
    for before,after in zip(original,decoded):
        for k in MONEY:assert Decimal(str(before[k]))==after[k],('EXACT_MONEY_CODEC_HOLD',k)
    for k in table.column_names:
        if k not in MONEY:
            recovered=pa.array([r[k] for r in decoded],type=table[k].type)
            assert table[k].combine_chunks().equals(recovered),('NONMONEY_CODEC_HOLD',k)
    return result.replace_schema_metadata({b'hf20_money_codec':CODEC.encode(),
        b'original_columns':__import__('json').dumps(table.column_names).encode(),
        b'decode':'lstm_data.trading.track2.hybrid_sizing_v01.storage.money_unpack'.encode()})


def parquet_encodings(table: pa.Table) -> dict[str,str]:
    return {field.name:('DELTA_BYTE_ARRAY' if pa.types.is_string(field.type) else 'BYTE_STREAM_SPLIT') for field in table.schema}


def encode(table: pa.Table) -> pa.Table:
    """Numeric equality, not rounding/string formatting, defines money parity."""
    for name in MONEY:
        j=table.schema.get_field_index(name)
        if j<0: continue
        values=[Decimal(str(x)) for x in table.column(j).to_pylist()]
        column=pa.array(values,type=MONEY_TYPE)
        assert values==column.to_pylist(),('LOSSLESS_MONEY_HOLD',name)
        table=table.set_column(j,name,column)
    return table


class Sink(pq.ParquetWriter):
    def __init__(self,path: Path,dates: list[str]):
        self.is_open=False  # base destructor must not own the shared writer
        self.path=path;self.dates=dates;self.arm='';self.writer=None;self.rows=0
        self.max_residual=Decimal(0)
        self.nav: dict[str,list[float]]=defaultdict(list)
        self.last: dict[str,dict]={}
        self.year_last: dict[tuple[str,str],dict]={}
        self.sums: dict[tuple[str,str],dict]=defaultdict(dict)
        self.money_input_digest=hashlib.sha256();self.money_encoded_digest=hashlib.sha256()

    def write_table(self,table: pa.Table) -> None:
        original=table
        original=original.sort_by([('account_id','ascending'),('date','ascending')])
        table=pack(original)
        recovered=[money_unpack(row) for row in table.to_pylist()]
        for name in original.column_names:
            if name not in MONEY: assert original[name].combine_chunks().equals(pa.array([r[name] for r in recovered],type=original[name].type))
        for row in original.to_pylist():
            aid=str(row['account_id']);day=str(row['date']);year=day[:4]
            assert day==self.dates[len(self.nav[aid])],('ACCOUNT_CALENDAR_ORDER',aid,day)
            money={k:Decimal(str(row[k])) for k in MONEY if k in row}
            cash=money['cash']+money['claims']+money['physical_value']+money['special_value']-money['nav']
            bridge=money['nav']-100000-money['price_pnl']-money['action_pnl']+sum((money[k] for k in ('commission','spread','impact','borrow','funding')),Decimal(0))
            self.max_residual=max(self.max_residual,abs(cash),abs(bridge))
            assert self.max_residual<Decimal('1e-7'),'FINANCIAL_STREAMING_HOLD'
            self.nav[aid].append(float(money['nav']))
            self.last[aid]=row;self.year_last[aid,year]=row
            for period in ('2021-2024',year):
                sums=self.sums[aid,period]
                for k,v in row.items():
                    if k in MONEY or k in ('account_id','algorithm_id','lane','date','status'):continue
                    if isinstance(v,(int,float)):
                        sums[k]=max(sums.get(k,0.),v) if k.startswith('peak_') else sums.get(k,0.)+v
                sums['invested_sessions']=sums.get('invested_sessions',0)+int(row['invested_minutes']>0)
                sums['sessions']=sums.get('sessions',0)+1
            with localcontext() as ctx:
                ctx.prec=100
                token='|'.join(str(money[k].normalize()) for k in MONEY if k in money).encode()
            self.money_input_digest.update(token)
        decoded=[money_unpack(row) for row in table.to_pylist()]
        for row in decoded:
            # Numeric decimal canonicalization is identical on both sides.
            with localcontext() as ctx:
                ctx.prec=100
                token='|'.join(str(Decimal(str(row[k])).normalize()) for k in MONEY if k in row).encode()
            self.money_encoded_digest.update(token)
        table=table.append_column('sizing',pa.array([self.arm]*len(table)))
        if self.writer is None:self.writer=pq.ParquetWriter(self.path,table.schema,compression='zstd',compression_level=9,use_dictionary=False,column_encoding=parquet_encodings(table))
        self.writer.write_table(table)
        self.rows+=len(table)
        # Bounded group-size margin before the cumulative100MB hard limit.
        existing=sum(p.stat().st_size for folder in self.path.parent.parent.glob('hf20_hybrid_36x6_3classical_weight_controls_*') for p in folder.rglob('*') if p.is_file())
        if existing>95000000:raise RuntimeError('RESOURCE_WATERMARK_95MB_BEFORE_HARD_CAP')

    def close(self) -> None:
        """An arm ends; the one shared file remains open until all arms finish."""

    def finalize(self) -> dict:
        if self.writer is not None:self.writer.close()
        assert all(len(v)==len(self.dates) for v in self.nav.values())
        assert self.money_input_digest.digest()==self.money_encoded_digest.digest()
        return {'status':'PASS','rows':self.rows,'accounts':len(self.nav),'max_Decimal_residual_USD':str(self.max_residual),
            'monetary_encoding':CODEC+'; highprecision100 exact reversible residuals; every original value checked; no quantization',
            'nonmonetary_columns_exact_arrow_equal':True,'bytes':self.path.stat().st_size}


def verify_file(path: Path) -> dict:
    maximum=Decimal(0);counts=defaultdict(int);last={}
    for batch in pq.ParquetFile(path).iter_batches(batch_size=4096):
        for stored in batch.to_pylist():
            row=money_unpack(stored)
            cash=sum((row[k] for k in ('cash','claims','physical_value','special_value')),Decimal(0))-row['nav']
            bridge=row['nav']-100000-row['price_pnl']-row['action_pnl']+sum((row[k] for k in ('commission','spread','impact','borrow','funding')),Decimal(0))
            maximum=max(maximum,abs(cash),abs(bridge));aid=row['account_id']
            assert aid not in last or row['date']>last[aid],'DUPLICATE_OR_REVERSED_DAILY'
            last[aid]=row['date'];counts[aid]+=1
    assert maximum<Decimal('1e-7') and all(v==1005 for v in counts.values())
    return {'status':'PASS','accounts':len(counts),'rows':sum(counts.values()),'sessions_per_book':1005,'max_saved_Decimal_residual_USD':str(maximum)}
