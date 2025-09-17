# simple synthetic flux generator used for demo / replay
import numpy as np
def synthetic_flux_series(length_hours=72, seed=0):
    rng = np.random.RandomState(seed)
    base = 1e-8
    noise = rng.normal(scale=0.2e-8, size=length_hours)
    diurnal = 0.2e-8 * np.sin(np.linspace(0, 3*3.1415, length_hours))
    spikes = np.zeros(length_hours)
    num_spikes = rng.randint(0,3)
    for _ in range(num_spikes):
        center = rng.randint(6, length_hours-6)
        width = rng.randint(3,10)
        mag = rng.uniform(5e-6, 8e-5)

        span = np.arange(length_hours)
        spikes += mag * np.exp(-0.5*((span-center)/width)**2)
    flux = np.abs(base + noise + diurnal + spikes)
    return flux
