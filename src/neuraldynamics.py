"""Educational membrane dynamics in mV, ms, and microampere/cm²."""
import numpy as np
from scipy.integrate import solve_ivp


def vtrap(x, width):
    return width if abs(x) < 1e-8 else x / -np.expm1(-x/width)


def rates(v):
    return np.array([[.1*vtrap(v+40,10),4*np.exp(-(v+65)/18)],
                     [.07*np.exp(-(v+65)/20),1/(1+np.exp(-(v+35)/10))],
                     [.01*vtrap(v+55,10),.125*np.exp(-(v+65)/80)]])


def initial():
    ab=rates(-65.)
    return np.r_[-65.,ab[:,0]/ab.sum(axis=1)]


def hh(_t, state, current):
    v,m,h,n = state
    gating = state[1:]
    alpha,beta = rates(v).T
    sodium = 120*m**3*h*(v-50)
    potassium = 36*n**4*(v+77)
    leak = .3*(v+54.387)
    return np.r_[current-sodium-potassium-leak,alpha*(1-gating)-beta*gating]


def hh_trace(current, step, method, duration=80):
    segments = round(duration/step)
    if not 1 <= segments <= 40000 or not np.isclose(segments*step,duration):
        raise ValueError("step must evenly divide duration")
    time=np.linspace(0,duration,segments+1)
    y0=initial()
    if method=="DOP853":
        sol=solve_ivp(hh,(0,duration),y0,args=(current,),method=method,
                      rtol=1e-10,atol=1e-11,t_eval=time)
        if not sol.success:
            raise RuntimeError(sol.message)
        return time,sol.y.T
    if method not in ("Euler","RK4"):
        raise ValueError("unsupported method")
    y=np.full((len(time),4),np.nan)
    y[0]=y0
    with np.errstate(over="ignore",invalid="ignore"):
        for i in range(segments):
            a=y[i]
            k1=hh(time[i],a,current)
            if method=="Euler":
                updated=a+step*k1
            else:
                k2=hh(time[i]+step/2,a+step*k1/2,current)
                k3=hh(time[i]+step/2,a+step*k2/2,current)
                k4=hh(time[i]+step,a+step*k3,current)
                updated=a+step/6*(k1+2*k2+2*k3+k4)
            if not np.isfinite(updated).all() or abs(updated[0])>250 or np.any(
                    (updated[1:]<-.08)|(updated[1:]>1.08)):
                break
            y[i+1]=updated
    return time,y


def lif_network(time, drive, weights, tau=18, refractory=2):
    """Exact passive step with discrete grid-based spikes and a one-step synapse."""
    if len(time) < 2 or not np.allclose(np.diff(time), time[1]-time[0]):
        raise ValueError("LIF requires a uniform time grid")
    step=time[1]-time[0]
    drives=np.asarray(drive)
    weights=np.asarray(weights)
    if step<=0 or tau<=0 or weights.shape!=(len(drives),len(drives)):
        raise ValueError("invalid step, membrane constant or weights")
    z=np.empty((len(time),len(drives)))
    spikes=np.zeros_like(z,dtype=bool)
    z[0]=-65
    left=np.zeros(len(drives))
    f=np.exp(-step/tau)
    for i in range(1,len(time)):
        active=left<=0
        v=-65 + drives + (z[i-1]+65-drives)*f + weights@spikes[i-1]
        spikes[i]=active & (v>=-50)
        z[i]=np.where(active & ~spikes[i],v,-65)
        left=np.maximum(left-step,0)
        left[spikes[i]]=refractory
    return z,spikes


def crossings(time, voltage):
    idx=np.flatnonzero((voltage[:-1]<0)&(voltage[1:]>=0))
    return time[idx] - voltage[idx]*(time[idx+1]-time[idx])/(voltage[idx+1]-voltage[idx])
