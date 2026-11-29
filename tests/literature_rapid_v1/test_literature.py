from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest
from scipy.optimize import check_grad

from lstm_data.trading.track2.literature_rapid_v1.engine import is_low
from lstm_data.trading.track2.literature_rapid_v1.risk import ewma_side,covariance,variance
from lstm_data.trading.track2.literature_rapid_v1.models import objective,classes,fit
from lstm_data.trading.track2.literature_rapid_v1.supervision import unit_entry,unit_label
from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.inputs import estimate,history_window
from lstm_data.trading.track2.rapid_v1.sources import valid_ohlcv
from lstm_data.trading.track2.high_exposure_v1.book import Book,D
from lstm_data.trading.track2.stage012.calendar_schedule import MarketClock


def day(n=390):
    return SimpleNamespace(date='2021-01-04',starts=np.arange(n),valid=np.ones((n,20),bool),opens=np.full((n,20),100.),closes=np.full((n,20),100.),volumes=np.full((n,20),1000.))


@pytest.mark.parametrize('x,low',[(.9,True),(1.,False),(1.1,False),(np.nan,False)])
def test_T1_threshold_equality(x,low):assert is_low(x)==low


@pytest.mark.parametrize('gap',[0,1,20,21])
def test_side_risk_uses_elapsed_observed_support(gap):
    x=np.arange(60,dtype=float)[:,None]/1000-.03;x[:gap]=np.nan
    d=ewma_side(x)
    if gap>20:assert np.isnan(d).all();return
    good=np.flatnonzero(np.isfinite(x[:,0]));w=.06*.94**(59-good);w[0]=.94**(59-good[0])
    assert np.allclose(d[0,0],np.sqrt(np.dot(w,np.minimum(x[good,0],0)**2)/w.sum()))
    assert np.allclose(d[0,1],np.sqrt(np.dot(w,np.maximum(x[good,0],0)**2)/w.sum()))
    assert np.allclose((d*d).sum(axis=1),estimate(x)['ewma']**2)


def test_positive_jump_is_adverse_only_to_short():
    x=np.full((60,1),.001);x[-1]=.1;d=ewma_side(x)
    assert d[0,0]==0 and d[0,1]>.02


def test_stationary_correlated_covariance_is_psd():
    rng=np.random.default_rng(123);x=rng.normal(size=(60,10))*.01;x+=rng.normal(size=(60,1))*.02
    c,n=covariance(x);assert c is not None and n==60 and np.linalg.eigvalsh(c).min()>=.25-1e-12
    value=variance(c,np.full(10,.01),np.array([1]*5+[-1]*5));assert value>0
    x[:21,0]=np.nan;assert covariance(x)[0] is None


def test_source_maturity_and_no_slot_or_origin_substitution():
    origins=np.arange(100);available=origins+10;slots=np.array(['10:30']*100)
    h=history_window(origins,available,slots,'10:30',80);assert h[-1]==69 and len(h)==60
    assert len(history_window(origins,available,slots,'13:30',80))==0
    with pytest.raises(ValueError):history_window(np.zeros(100),available,slots,'10:30',80)


def test_executable_labels_never_change_entry_when_future_endpoint_absent():
    x=day();entry=unit_entry(x,0);assert entry==(66,100.)
    label,first,last,_=unit_label(x,0);assert label==0 and first==66 and last==300
    x.valid[300,0]=False
    assert unit_entry(x,0)==entry and np.isnan(unit_label(x,0)[0])
    x.valid[66,0]=False;assert unit_entry(x,0)==(67,100.)
    x.valid[66:76,0]=False;assert unit_entry(x,0) is None


def test_receipt_volume_zero_halfday_and_bad_prices():
    x=day();x.volumes[:63,0]=0
    entry=unit_entry(x,0);assert entry is not None and entry[0]>=67
    assert np.isnan(unit_label(day(210),0)[0])
    op=np.array([0.,-1.,100.]);assert valid_ohlcv(op,np.full(3,101.),np.full(3,99.),np.full(3,100.),np.ones(3)).tolist()==[False,False,True]


@pytest.mark.parametrize('k',[2,4])
def test_logistic_objective_independent_gradient(k):
    rng=np.random.default_rng(91);x=rng.normal(size=(30,4));y=np.arange(30)%k;theta=rng.normal(size=(1 if k==2 else k)*5)*.1
    error=check_grad(lambda b:objective(b,x,y,k)[0],lambda b:objective(b,x,y,k)[1],theta)
    assert error<2e-5


def test_class_boundary_zero_and_no_future_scaler():
    assert classes(np.array([-.2,-.1,0.,.1,.2]),.2).tolist()==[3,2,2,1,0]
    rng=np.random.default_rng(17);x=rng.normal(size=(600,5));r=x[:,0]*.01+rng.normal(size=600)*.01
    f=fit(x,r,[0,1,2,3],2,{'train_years':[2021]});before=f.mean.copy();f.probabilities(np.full((5,5),1000.));assert np.array_equal(f.mean,before)
    assert f.card['rows']==600 and f.card['C']==1


def test_actual_xnys_dst_and_halfday():
    c=MarketClock('2021-03-01','2022-12-31').calendar
    assert pd.Timestamp(str(c.loc['2021-03-12','open'])).hour==14 and pd.Timestamp(str(c.loc['2021-03-15','open'])).hour==13
    r=c.loc['2022-11-25'];assert (r['close']-r['open']).total_seconds()==210*60


def test_signed_dividend_cash_and_split_inventory():
    b=Book('BN-M02','fixture');b.quantity[0]=-10;b.cash=D(101000);b.basis[0]=D(100)
    b.dividend('event',0,D(1),100);assert b.claim_value()==-10
    b.pay('event');assert b.cash==100990
    b.split(0,D(2));assert b.quantity[0]==-20 and b.basis[0]==50


def test_strict_previous_year_and_label_maturity_purge():
    from lstm_data.trading.track2.literature_rapid_v1.cli import training_mask
    cutoff=int(pd.Timestamp('2022-01-01',tz='UTC').timestamp()//60)
    data={'years':np.array([2021,2021,2022,2021]),'returns':np.array([.01,.01,.01,np.nan]),'available':np.array([cutoff-1,cutoff,cutoff-1,cutoff-1])}
    assert training_mask(data,2022).tolist()==[True,False,False,False]


@pytest.mark.parametrize('state,expected',[(.5,'DEFERRED_DISCRETIONARY'),(1.,'REVIEW_PERMITTED'),(np.nan,'HOLD_STATE_REFERENCE')])
def test_T1_action_permission_preserves_inventory_and_records_shadow(state,expected,monkeypatch):
    from collections import Counter
    from lstm_data.trading.track2.literature_rapid_v1.engine import Engine,Arm
    e=Engine.__new__(Engine);origin=1000;t=1005
    e.policies=('BN-M02',);e.arms=[Arm('BN-M02','T1-S2C-HOLD','T1','S2C')]
    from lstm_data.trading.track2.stage_b_60pct_source_repair_v1.inputs import Inputs
    from lstm_data.trading.track2.literature_rapid_v1.risk import Risk
    from lstm_data.trading.track2.incremental_s2c_screen_v1.engine import Book as NativeBook
    inputs=Inputs.__new__(Inputs);inputs.index={origin:0};inputs.data={'available':np.full((1,20),1002)}
    monkeypatch.setattr(inputs,'values',lambda origin,t:np.ones((20,4)));e.inputs=inputs
    e.intent={('BN-M02',origin):{'status':'READY','decision':t,'signal_available':1002,'selected':'|'.join(f'{s}:{1 if i<5 else -1}' for i,s in enumerate(__import__('lstm_data.trading.track2.stage012.model_registry',fromlist=['SYMBOLS']).SYMBOLS[:10]))}}
    e.books=[NativeBook('BN-M02','test')];e.books[0].quantity[15]=100;e.cover=np.full((1,20),-1);e.endpoints={origin:1240};e.marks=np.full(20,100.);e.review_target=np.full(1,.6)
    e.risk_context=Risk.__new__(Risk);monkeypatch.setattr(e.risk_context,'state',lambda origin,js,kind:state);e.ledger=[];e.review_counts=Counter();e.current_year='2021'
    orders=[];flushes=[]
    monkeypatch.setattr(e,'value',lambda n,t:(100000.,10000.,0.,90000.,0.));monkeypatch.setattr(e,'flush',lambda n:flushes.append(n));monkeypatch.setattr(e,'ticket',lambda *args:orders.append(args))
    before=e.books[0].quantity.copy();e.refresh(0,day(),origin,t,0,False)
    assert np.array_equal(before,e.books[0].quantity) and e.ledger[-1]['status']==expected
    if state<1:
        assert not orders and e.ledger[-1]['shadow_intent_NONEXECUTED'] and flushes
    elif np.isfinite(state):assert orders


def test_JSON_null_warmup_remains_missing_not_filled():
    from lstm_data.trading.track2.literature_rapid_v1.supervision import Collector
    inputs=SimpleNamespace(index={60:0},data={'b':np.ones((1,20)),'magnitude':np.ones((1,20)),'available':np.zeros((1,20))},values=lambda origin,t:np.ones((20,4)))
    c=Collector(inputs,np.zeros((1,20,20)),[{'r60':[None]*20,'volume60':[None]*20} for _ in range(20)],np.ones(20))
    d=day();d.highs=np.full((390,20),101.);d.lows=np.full((390,20),99.)
    c.begin(d)
    assert c.pending is not None and not c.pending[3].any()
    c.finish(d);assert len(c.features)==0


def test_nested_Decimal_claim_serialization_is_exact(tmp_path):
    import json
    from lstm_data.trading.track2.literature_rapid_v1.common import write_json
    p=tmp_path/'claims.json';value=D('0.12345678901234567890123456789')
    write_json(p,{'claims':{'event':(value,100,0)}})
    assert json.loads(p.read_text())['claims']['event'][0]==str(value)


def test_duplicate_raw_minute_is_fatal(tmp_path):
    from lstm_data.trading.track2.rapid_v1.sources import RawMarket
    from lstm_data.trading.track2.rapid_v1.paths import digest
    from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
    p=tmp_path/'synthetic_duplicate.parquet';row={'ticker':SYMBOLS[0],'timestamp':pd.Timestamp('2021-01-04T14:30:00Z'),'is_rth':True,'open':100.,'high':101.,'low':99.,'close':100.,'volume':1000.}
    pd.DataFrame([row,row]).to_parquet(p,index=False)
    m=RawMarket.__new__(RawMarket);m.first='2021-01-04';m.last='2021-01-04';m.parts={'2021-01':{'path':str(p),'sha256':digest(p)}}
    try:
        with pytest.raises(ValueError,match='DUPLICATE_RAW_MINUTE'):list(m.days())
    finally:p.unlink()


def test_diagnostic_rank_correlation_average_ties():
    from lstm_data.trading.track2.literature_rapid_v1.models import rank_correlation
    assert np.isclose(rank_correlation(np.array([1,2,2,3]),np.array([4,2,3,1])),-4.5/np.sqrt(22.5),atol=1e-15)
    assert np.isclose(rank_correlation(np.arange(8),np.arange(8)),1.)
