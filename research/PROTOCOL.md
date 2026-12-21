# Protocol

How do membrane model complexity and integration choice affect simulated voltage traces and spike timing?

## Hypothesis

An explicit fourth-order method will improve voltage accuracy under step refinement but will still fail at coarse steps during spikes.

## Methods

Drive a classical Hodgkin–Huxley membrane at three constant currents and integrate with Euler, RK4 and adaptive DOP853. Record trace RMSE, spike times and failures under timestep sweeps. Compare with the exact passive step in a separate three-unit integrate-and-fire network.

## Results

At current 10 and step 0.025 ms, Euler had 0.82546 mV trace RMSE while RK4 had 0.000334 mV. At 0.10 ms and 0.20 ms both fixed-step methods failed the numerical safety bounds for that current.
