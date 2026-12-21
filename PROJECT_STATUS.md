# Project status

Local pilot with measured results. Public deployment, independent reproduction and external review remain pending.

At current 10 and step 0.025 ms, Euler had 0.82546 mV trace RMSE while RK4 had 0.000334 mV. At 0.10 ms and 0.20 ms both fixed-step methods failed the numerical safety bounds for that current.

Uses a classical parameterization and a separately chosen LIF drive. A subthreshold LIF update is exact within its model. Grid-constrained spikes and synapses still have temporal discretization error. No recordings, medical application or in vivo fidelity was evaluated.
