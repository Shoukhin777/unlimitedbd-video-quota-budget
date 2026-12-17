"""Pure, offline audit logic. No external service calls."""
from datetime import datetime, timezone
import math

def integer(v, low=0, high=10**12):
    if type(v) is not int or not low<=v<=high: raise ValueError("invalid integer")
    return v

def number(v, low, high):
    if type(v) not in (int,float) or not low<=v<=high or not math.isfinite(v): raise ValueError("invalid number")
    return v

def sequence(v, limit=10000):
    if not isinstance(v,list) or len(v)>limit: raise ValueError("invalid list")
    return v

def label(v):
    if not isinstance(v,str) or not v.strip() or len(v)>256: raise ValueError("invalid identifier")
    return v

def digest(v):
    if not isinstance(v,str) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v): raise ValueError("invalid SHA256")
    return v

def instant(v):
    if not isinstance(v,str): raise ValueError("invalid timestamp")
    t=datetime.fromisoformat(v.replace("Z","+00:00"))
    if t.tzinfo is None: raise ValueError("timezone required")
    return t.astimezone(timezone.utc)

def audit(d):
    limit=integer(d["limit"],0); used=integer(d["used"],0); reserve=integer(d["reserve"],0)
    capacity=max(0,limit-used-reserve)
    remaining=capacity; accepted=[]; deferred=[]; seen=set(); blocked=False
    for op in sequence(d["operations"]):
        ident=label(op["id"]); cost=integer(op["cost"],1)
        if ident in seen: raise ValueError("duplicate operation")
        seen.add(ident)
        if blocked or cost>remaining:
            deferred.append(ident); blocked=True
        else:
            accepted.append(ident); remaining-=cost
    return {"accepted":accepted,"deferred":deferred,"remaining":remaining,"available":capacity}
