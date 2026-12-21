"""Run a short diagnostic benchmark. Wall times are machine-specific."""
from pathlib import Path
import sys
from time import perf_counter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from neuraldynamics import hh_trace

from statistics import median
for method in ("Euler","RK4","DOP853"):
    elapsed=[]
    for _ in range(3):
        start=perf_counter()
        hh_trace(10,.025,method,duration=20)
        elapsed.append(perf_counter()-start)
    print(method,median(elapsed),min(elapsed),max(elapsed))
