"""Nine fixed CPU convex fits at most; original LSTM is never evaluated/refitted."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit,logsumexp,softmax
from scipy.stats import rankdata

NAMES=('SIGN-ONLY','SIGN+MAG','FOUR-CLASS')


def classes(returns: np.ndarray,threshold: float) -> np.ndarray:
    if threshold<=0 or not np.isfinite(threshold):raise ValueError('HOLD_CLASS_THRESHOLD')
    return np.where(returns>=threshold,0,np.where(returns>0,1,np.where(returns<=-threshold,3,2)))


def objective(theta: np.ndarray,x: np.ndarray,y: np.ndarray,k: int) -> tuple[float,np.ndarray]:
    d=x.shape[1];b=theta.reshape(1 if k==2 else k,d+1);logit=x@b[:,:d].T+b[:,d]
    if k==2:
        z=logit[:,0];value=np.logaddexp(0,z).sum()-np.dot(y,z);error=(expit(z)-y)[:,None]
    else:
        value=float(np.asarray(logsumexp(logit,axis=1,return_sign=False),dtype=float).sum())-float(logit[np.arange(len(y)),y].sum());error=np.asarray(softmax(logit,axis=1),dtype=float);error[np.arange(len(y)),y]-=1
    value+=.5*float((b[:,:d]**2).sum());gradient=np.column_stack([error.T@x+b[:,:d],error.sum(axis=0)])
    return float(value),gradient.ravel()


@dataclass
class Fit:
    mean: np.ndarray
    scale: np.ndarray
    coef: np.ndarray
    intercept: np.ndarray
    columns: list[int]
    k: int
    threshold: float | None
    card: dict

    def probabilities(self,features: np.ndarray) -> np.ndarray:
        x=(features[:,self.columns]-self.mean)/self.scale;logits=x@self.coef.T+self.intercept
        if self.k==2:
            p=expit(logits[:,0]);return np.column_stack([1-p,p])
        return np.asarray(softmax(logits,axis=1),dtype=float)

    def score(self,features: np.ndarray) -> np.ndarray:
        p=self.probabilities(features)
        return 2*p[:,1]-1 if self.k==2 else p[:,0]-p[:,3]+.25*(p[:,1]-p[:,2])


def fit(features: np.ndarray,returns: np.ndarray,columns: list[int],k: int,card: dict) -> Fit:
    if len(features)<500:raise ValueError('HOLD_HONEST_TRAIN_PAIRS_LT500')
    a=float(np.quantile(abs(returns),.75)) if k==4 else None
    y=classes(returns,float(a)) if a is not None else (returns>0).astype(int)
    count=np.bincount(y,minlength=k)
    if (count<40).any():raise ValueError('HOLD_SPARSE_CLASSES '+str(count.tolist()))
    raw=features[:,columns];mean=raw.mean(axis=0);scale=raw.std(axis=0);scale=np.where(scale>1e-12,scale,1.);x=(raw-mean)/scale
    if not np.isfinite(x).all():raise ValueError('NONFINITE_TRAIN_FEATURE')
    result=minimize(objective,np.zeros((1 if k==2 else k)*(len(columns)+1)),args=(x,y,k),method='L-BFGS-B',jac=True,options={'maxiter':500,'gtol':1e-7,'ftol':1e-12,'maxls':40})
    if not result.success:raise ValueError('HOLD_CONVEX_FIT '+str(result.message))
    b=result.x.reshape(1 if k==2 else k,len(columns)+1)
    details={**card,'rows':len(x),'classes':count.tolist(),'columns':columns,'mean':mean,'scale':scale,'coefficients':b[:,:-1],'intercept':b[:,-1],'threshold_train_abs75':a,'objective':float(result.fun),'iterations':int(result.nit),'success':True,'C':1,'scaler':'training only','replication':'HF20 adaptation, not joint copula or original Lohrmann strategies'}
    return Fit(mean,scale,b[:,:-1],b[:,-1],columns,k,a,details)


def rank_correlation(x: np.ndarray,y: np.ndarray) -> float:
    """Spearman correlation as Pearson correlation of average tied ranks."""
    return float(np.corrcoef(rankdata(x),rankdata(y))[0,1])


def auc(y: np.ndarray,p: np.ndarray) -> float | None:
    n=int(y.sum());m=len(y)-n
    return float((rankdata(p)[y==1].sum()-n*(n+1)/2)/(n*m)) if n and m else None


def diagnostics(f: Fit,features: np.ndarray,returns: np.ndarray,origins: np.ndarray,year: int,name: str,mhat: np.ndarray) -> list[dict]:
    p=f.probabilities(features)
    if f.k==4:
        assert f.threshold is not None
        y=classes(returns,f.threshold)
    else:y=(returns>0).astype(int)
    clipped=np.clip(p,1e-15,1-1e-15);one=np.eye(f.k)[y]
    rows=[{'year':year,'model':name,'scope':'PROPER_SCORE_COMMON_SCORABLE_KEYS','rows':len(y),'logloss':float(-np.log(clipped[np.arange(len(y)),y]).mean()),'Brier':float(((p[:,1]-y)**2).mean()) if f.k==2 else float(((p-one)**2).sum(axis=1).mean()),'AUC':auc(y,p[:,1]) if f.k==2 else None,'target':'RAW_UNIT_ENTRY_TO_NOMINAL_4H_ENDPOINT; not original C3 label','fit_rows':f.card['rows']}]
    for klass in range(f.k):
        for low in [0.,.2,.4,.6,.8]:
            mask=(p[:,klass]>=low)&(p[:,klass]<(low+.2) if low<.8 else p[:,klass]<=1)
            rows.append({'year':year,'model':name,'scope':'CLASS_CALIBRATION','class':klass,'bin_low':low,'rows':int(mask.sum()),'mean_probability':float(p[mask,klass].mean()) if mask.any() else None,'event_fraction':float((y[mask]==klass).mean()) if mask.any() else None})
    scores=[(name,f.score(features))]
    if f.k==2:scores.append((name+'_MU_IND_APPROX',(2*p[:,1]-1)*mhat))
    for label,score in scores:
        ics=[];longs=[];shorts=[]
        for origin in np.unique(origins):
            ix=np.flatnonzero(origins==origin)
            if len(ix)<10:continue
            if np.ptp(score[ix])>0 and np.ptp(returns[ix])>0:ics.append(rank_correlation(score[ix],returns[ix]))
            order=ix[np.argsort(-score[ix],kind='stable')];longs.extend(returns[order[:5]]);shorts.extend(returns[order[-5:]])
        rows.append({'year':year,'model':label,'scope':'POSTHOC_RANK_RETRIEVAL_NO_NEW_TRADING_ARM','rows':len(y),'origins':len(np.unique(origins)),'mean_rank_IC':float(np.mean(ics)) if ics else None,'top5_raw_markout':float(np.mean(longs)) if longs else None,'bottom5_raw_markout':float(np.mean(shorts)) if shorts else None,'factorization':'(2p-1)mhat assumes unproven conditional sign-magnitude independence' if label.endswith('APPROX') else None})
    return rows
