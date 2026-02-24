import math, time, random, statistics
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from concurrent.futures import ProcessPoolExecutor

router = APIRouter()


def _primes(rng):
    lo, hi = rng
    sieve = bytearray([1]) * (hi + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, int(hi**0.5) + 1):
        if sieve[i]:
            sieve[i*i::i] = bytearray(len(sieve[i*i::i]))
    return [i for i in range(max(2, lo), hi + 1) if sieve[i]]

class Req(BaseModel):
    operation: str          
    n: Optional[int] = None
    start: Optional[int] = 2
    end: Optional[int] = 1000
    size: Optional[int] = 4
    data: Optional[List[float]] = None

@router.post("/calculate")
def calculate(req: Req):
    t = time.perf_counter()

    if req.operation == "factorial":
        if not (0 <= (req.n or 0) <= 1000):
            raise HTTPException(400, "n must be 0–1000")
        r = str(math.factorial(req.n))
        return {"result": r[:80] + "…" if len(r) > 80 else r, "digits": len(r), "time": _t(t)}

    elif req.operation == "primes":
        if req.end > 1_000_000:
            raise HTTPException(400, "end ≤ 1 000 000")
        import multiprocessing; w = multiprocessing.cpu_count()
        step = max(1, (req.end - req.start) // w)
        ranges = [(req.start + i*step, min(req.start + (i+1)*step - 1, req.end)) for i in range(w)]
        primes = []
        with ProcessPoolExecutor(max_workers=w) as ex:
            for part in ex.map(_primes, ranges):
                primes.extend(part)
        return {"count": len(primes), "sample": primes[:20], "time": _t(t)}

    elif req.operation == "matrix":
        n = min(req.size, 100)
        A = [[random.uniform(-10, 10) for _ in range(n)] for _ in range(n)]
        B = [[random.uniform(-10, 10) for _ in range(n)] for _ in range(n)]
        C = [[sum(A[i][k]*B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        return {"size": f"{n}x{n}", "corner": [[round(C[i][j],2) for j in range(min(3,n))] for i in range(min(3,n))], "time": _t(t)}

    elif req.operation == "stats":
        d = req.data or [random.gauss(50, 15) for _ in range(10_000)]
        return {"count": len(d), "mean": round(statistics.mean(d),4),
                "median": round(statistics.median(d),4),
                "stdev": round(statistics.stdev(d),4) if len(d)>1 else 0,
                "time": _t(t)}

    raise HTTPException(400, "operation: factorial | primes | matrix | stats")

def _t(start): return round(time.perf_counter() - start, 4)