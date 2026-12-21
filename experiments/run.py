"""Compare HH integration, approximate LIF dynamics and a small LIF network."""
import json
from pathlib import Path
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from neuraldynamics import crossings,hh_trace,lif_network


def main():
    rows=[]
    for current in (6.,10.,14.):
        for step in (.025,.05,.1,.2):
            t,baseline=hh_trace(current,step,"DOP853")
            for method in ("Euler","RK4"):
                start=time.perf_counter()
                _,values=hh_trace(current,step,method)
                elapsed=1000*(time.perf_counter()-start)
                stable=bool(np.isfinite(values).all())
                valid=np.isfinite(values[:,0])
                rows.append({"current":current,"step":step,"method":method,"stable":stable,
                             "rmse_mv":float(np.sqrt(np.mean((values[:,0]-baseline[:,0])**2))) if stable else None,
                             "spikes":crossings(t,values[:,0]).tolist(),"ms":elapsed,
                             "time":t[valid][::2].tolist(),"voltage":values[valid,0][::2].tolist()})
    t,ref=hh_trace(10,.025,"DOP853")
    _,spikes=lif_network(t,[26.,18.,13.],[[0,0,0],[3,0,0],[0,4,0]])
    for name in ("frontend","figures","results"):
        (ROOT/name).mkdir(exist_ok=True)
    data={"states":rows,"reference":{"time":t[::2].tolist(),"voltage":ref[::2,0].tolist(),
                                   "spikes":crossings(t,ref[:,0]).tolist()},
          "network_spike_times":[t[spikes[:,i]].tolist() for i in range(3)]}
    for file in ("frontend/results.json","results/summary.json"):
        (ROOT/file).write_text(json.dumps(data,separators=(",",":"))+"\n")
    fig,ax=plt.subplots(1,3,figsize=(11.4,3.6),layout="constrained")
    ax[0].plot(t,ref[:,0],label="DOP853")
    for r in rows:
        if r["current"]==10 and r["step"]==.1:
            ax[0].plot(r["time"],r["voltage"],label=r["method"],alpha=.8)
    ax[0].set(xlim=(0,30),xlabel="Time (ms)",ylabel="Voltage (mV)")
    ax[0].legend(fontsize=8)
    for method in ("Euler","RK4"):
        rr=[r for r in rows if r["current"]==10 and r["method"]==method and r["stable"]]
        ax[1].loglog([r["step"] for r in rr],[r["rmse_mv"] for r in rr],"o-",label=method)
    ax[1].set(xlabel="Step (ms)",ylabel="Trace RMSE (mV)")
    ax[1].legend(fontsize=8)
    ax[2].eventplot(data["network_spike_times"])
    ax[2].set(xlabel="Time (ms)",ylabel="LIF neuron index",yticks=[0,1,2])
    fig.savefig(ROOT/"figures"/"integrator-comparison.png",dpi=180)
    plt.close(fig)
    print([(r["method"],r["step"],r["rmse_mv"]) for r in rows if r["current"]==10])


if __name__=="__main__":
    main()
