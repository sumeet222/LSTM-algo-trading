"""Canonical full value-state comparison independent of pickle memo identity."""
from __future__ import annotations
from dataclasses import fields, is_dataclass
from datetime import date, datetime
from decimal import Decimal
import hashlib
import json
import pickle
import numpy as np


def canonical(value):
    if isinstance(value,np.ndarray):
        if value.dtype.hasobject:raise TypeError('OBJECT_ARRAY_RESTART_STATE_NOT_SUPPORTED')
        return ['array',value.dtype.str,list(value.shape),value.tobytes().hex()]
    if isinstance(value,np.generic):return canonical(value.item())
    if isinstance(value,Decimal):return ['Decimal',str(value)]
    if isinstance(value,(datetime,date)):return [type(value).__name__,value.isoformat()]
    if is_dataclass(value) and not isinstance(value,type):
        return [type(value).__qualname__,{f.name:canonical(getattr(value,f.name)) for f in fields(value)}]
    if isinstance(value,dict):
        items=[[canonical(k),canonical(v)] for k,v in value.items()]
        return ['dict',sorted(items,key=lambda row:json.dumps(row[0],sort_keys=True))]
    if isinstance(value,(list,tuple)):
        return [type(value).__name__,[canonical(v) for v in value]]
    if isinstance(value,(set,frozenset)):
        return ['set',sorted([canonical(v) for v in value],key=lambda v:json.dumps(v,sort_keys=True))]
    if isinstance(value,float):return ['float',value.hex()]
    if value is None or isinstance(value,(str,int,bool)):return value
    raise TypeError('UNSUPPORTED_CANONICAL_RESTART_VALUE: '+type(value).__qualname__)


def digest(payload: bytes) -> str:
    """Only hash-verified own/in-process pickle payloads; never third-party input."""
    return hashlib.sha256(json.dumps(canonical(pickle.loads(payload)),sort_keys=True,separators=(',',':')).encode()).hexdigest()
