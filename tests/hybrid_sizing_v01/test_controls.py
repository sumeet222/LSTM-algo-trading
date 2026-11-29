"""Causal risk and exact-storage fixtures; no research parameter search."""
from __future__ import annotations
from decimal import Decimal
from pathlib import Path
import numpy as np
import pyarrow as pa
import pytest
from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.inputs import estimate,history_window
from lstm_data.trading.track2.final_directional_slate.risk_inputs import factor,control
from lstm_data.trading.track2.hybrid_sizing_v01.storage import encode,Sink
from lstm_data.trading.track2.hybrid_sizing_v01.storage import money_pack,money_unpack,pack
from lstm_data.trading.track2.hybrid_screen_v02.report import MONEY
from lstm_data.trading.track2.hybrid_screen_v02.rules import whole_shares,distance
from lstm_data.trading.track2.hybrid_sizing_v01.state import digest as state_digest


@pytest.mark.parametrize('n',[0,39,40,59,60])
def test_finite_original_support(n: int) -> None:
    sample=np.full((60,1),np.nan);sample[:n]=.01
    state=estimate(sample)
    assert state['count'][0]==n
    assert np.isfinite(state['rolling'][0])==(n>=40)
    if n>=40:assert state['rolling'][0]==pytest.approx(.01) and state['ewma'][0]==pytest.approx(.01)


@pytest.mark.parametrize('gap',[0,17,59])
def test_elapsed_slot_not_missing_row_compression(gap: int) -> None:
    sample=np.linspace(.001,.06,60)[:,None];sample[gap]=np.nan
    result=estimate(sample);valid=np.flatnonzero(np.isfinite(sample[:,0]))
    w=.06*.94**(59-valid);w[0]=.94**(59-valid[0])
    assert result['ewma'][0]==pytest.approx(np.sqrt(np.dot(w,sample[valid,0]**2)/w.sum()))
    assert result['mass'][0]==pytest.approx(w.sum())


def test_dense_control_exact_legacy_and_clips() -> None:
    a=np.linspace(-.05,.08,60)[:,None]
    old=control(a);new=estimate(a)
    assert np.allclose(old[0],new['rolling'],rtol=0,atol=1e-14)
    assert np.allclose(old[1],new['ewma'],rtol=0,atol=1e-14)
    assert np.array_equal(factor(np.ones(3),np.full(3,.01),np.array([0.,1.,10.])),[1.5,1.,.5])


def test_maturity_strict_future_and_same_slot() -> None:
    origins=np.arange(100);available=origins+240;slots=np.where(origins%2,'10:30','13:30')
    use=history_window(origins,available,slots,'10:30',300)
    assert (available[use]<300).all() and (slots[use]=='10:30').all()
    changed=np.arange(100,dtype=float);mutated=changed.copy();mutated[available>=300]=1e9
    assert np.array_equal(changed[use],mutated[use])
    with pytest.raises(ValueError):history_window(np.array([1,1]),np.array([241,241]),np.array(['10:30','10:30']),'10:30',300)


def test_equal_six_percent_no_side_normalization() -> None:
    assert whole_shares(100000*min(.10,.06*1),100)==60
    assert 3*.06!=.30


def test_exact_money_encoding_preserves_float_and_all_digits() -> None:
    values=['100000.0000000000000000000123','-0.0000000000000000000001234','0.000']
    table=pa.table({'nav':values,'date':['a','b','c'],'gross_fraction_minutes':[1.23456789012345,0.,2.]})
    result=encode(table)
    assert result['nav'].to_pylist()==[Decimal(x) for x in values]
    assert table['gross_fraction_minutes'].equals(result['gross_fraction_minutes'])
    assert result['date'].equals(table['date'])


@pytest.mark.parametrize('method',['B','C'])
def test_exit_rank_independent_of_classical_q(method: str) -> None:
    ranks=np.linspace(-1,1,3)
    outcomes=[distance(1,3.,1.,100.,110.,float(r),method)[0] for r in ranks]
    if method=='B':assert len(set(outcomes))==1
    else:assert len(set(outcomes))==3


def test_unsupported_exact_precision_fails_closed() -> None:
    with pytest.raises(pa.ArrowInvalid):encode(pa.table({'nav':['0.'+'0'*45+'1']}))


def test_canonical_restart_checks_values_not_pickle_memo_aliasing() -> None:
    import pickle
    a=np.arange(20).reshape(2,10);view=a[0]
    first={'Q':a,'book':[view,view]}
    second={'Q':a.copy(),'book':[a[0].copy(),a[0].copy()]}
    assert pickle.dumps(first,protocol=5)!=pickle.dumps(second,protocol=5)
    assert state_digest(pickle.dumps(first,protocol=5))==state_digest(pickle.dumps(second,protocol=5))
    second['book'][0][0]=123
    assert state_digest(pickle.dumps(first,protocol=5))!=state_digest(pickle.dumps(second,protocol=5))


def test_residual_codec_recovers_every_money_digit_without_rounding() -> None:
    row: dict[str,Decimal | str | float]={k:Decimal('100.0000000000000000000123456789')+i for i,k in enumerate(MONEY)}
    row['nav']=Decimal('100001.12345678901234567890123456789')
    row['borrow']=Decimal('0.00000000000000000000000123456789')
    row['account_id']='SYNTHETIC_ONLY';row['gross_fraction_minutes']=1.2345678901234567
    encoded=money_pack(row);decoded=money_unpack(encoded)
    assert 'nav' not in encoded and 'encoded__nav' in encoded
    assert all(row[k]==decoded[k] for k in MONEY)
    assert row['gross_fraction_minutes']==decoded['gross_fraction_minutes']
    table=pack(pa.Table.from_pylist([row]))
    assert table.schema.metadata is not None and b'hf20_money_codec' in table.schema.metadata


@pytest.mark.parametrize('value',[0.,-0.,1.2345678901234567,np.nextafter(1.,2.)])
def test_float_xor_relation_is_bit_exact(value: float) -> None:
    from lstm_data.trading.track2.hybrid_sizing_v01.storage import float_bits
    row: dict={k:Decimal('0') for k in MONEY}
    row.update(account_id='SYNTHETIC',date='2021-01-04',gross_fraction_minutes=value,
        net_fraction_minutes=-value,long_fraction_minutes=1.,short_fraction_minutes=.5,
        held_name_minutes=value,long_names_minutes=100.,short_names_minutes=200.)
    decoded=money_unpack(money_pack(row))
    for name in ('gross_fraction_minutes','net_fraction_minutes','held_name_minutes'):
        assert float_bits(row[name])==float_bits(decoded[name])
