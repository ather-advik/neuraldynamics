export const filters=[["current", "Current (µA/cm²)"], ["method", "Fixed-step method"], ["step", "Step (ms)"]];
export function makeStates(data) {
return data.states;
}
export function describe(state,data,fmt) {
const points=state.time.map((t,i)=>[t,state.voltage[i]]);
const ref=state.current===10 ? [{label:"DOP853 (reference)",color:"alt",points:data.reference.time.map((t,i)=>[t,data.reference.voltage[i]])}] : [];
return {series:[...ref,{label:state.method,points}],xLabel:"Time (ms)",yLabel:"Voltage (mV)",
items:[["Completed trace",state.stable?"Yes":"Unstable"],["RMSE versus DOP853",state.stable?fmt(state.rmse_mv,4)+" mV":"—"],["Upward crossings",state.spikes.length]],
headers:["LIF neuron","Spike times (ms)"],rows:data.network_spike_times.map((times,i)=>[i,times.map(x=>fmt(x,2)).join(", ")]),
note:state.stable?"The model uses classical squid-axon parameters. The small LIF network is a separate demonstration with discrete synaptic events.":"The integrator left its allowed numerical state range. The display terminates at the last finite state."};
}
