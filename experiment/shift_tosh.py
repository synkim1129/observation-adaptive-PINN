import numpy as np                                                                                                                               
from netCDF4 import Dataset
import matplotlib.pyplot as plt

# Set input and output file paths
inputdir = 'data/expname/just/'
outputdir = inputdir
nc_file = inputdir + 'v_new_data.nc'
output_nc_file = outputdir + 'u_v_shifted_time.nc'

# Data settings
boxstart = 214
beforebox = boxstart
spongebuf = 25
spinup = 1000
forplot = 1700
phase_shift_value = shiftphase  # Phase shift value
target_freq = targetfreq  # Target specific wavenumber

#target_freq = 0.0067 # Target specific wavenumber
bandwidth=0.002

# Open NetCDF file
dataset = Dataset(nc_file, 'r')

# Read required variables (after spinup, only extract the specified region)
v_raw = dataset.variables['v_new'][:, 3 + spongebuf : -spongebuf - 3, 5 : beforebox]
u_raw = dataset.variables['u_new'][:, 3 + spongebuf : -spongebuf - 3, 5 : beforebox]
flow_mask = dataset.variables['flow_mask'][:, 3 + spongebuf : -spongebuf - 3, 5 : beforebox]
time_raw, height, width = v_raw.shape
u_new = u_raw[spinup:]
v_new = v_raw[spinup:]

# Check dimensions of time, height, and width
time, height, width = v_new.shape
def apply_phase_shift(data, phase_shift_value, target_freq, bandwidth):
    # Fourier transform along the time axis
    data_hat = np.fft.fft(data, axis=0)

    # Compute frequency components from Fourier transform
    k = np.fft.fftfreq(time, d=4)  # `d` is the sampling interval (here, 4)

    # Select frequency band (bandwidth)
    band_indices = np.where((k >= target_freq - bandwidth) & (k <= target_freq + bandwidth))[0]

    # Apply phase shift
    phase_shift = np.ones_like(data_hat, dtype=complex)  # No shift by default
    for idx in band_indices:
        phase_shift[idx, :, :] = np.exp(1j * phase_shift_value)  # Apply phase shift only to target band

    # Apply phase shift in the frequency domain
    data_hat_shifted = data_hat * phase_shift

    # Inverse Fourier transform
    data_shifted = np.fft.ifft(data_hat_shifted, axis=0)
    data_shifted = np.real(data_shifted)  # Use only the real part

    return data_shifted, data_hat, data_hat_shifted


# Apply phase shift to u_new and v_new
u_shifted = np.empty_like(u_new)
v_shifted = np.empty_like(v_new)

# For storing Fourier transformed results
print(u_shifted.shape)
print(u_shifted[0].shape)

u_shifted, u_hat, u_hat_shifted = apply_phase_shift(u_new, phase_shift_value, target_freq, bandwidth)

# Apply phase shift to v_new and compute energy
v_shifted, v_hat, v_hat_shifted = apply_phase_shift(v_new, phase_shift_value, target_freq, bandwidth)

u_raw[spinup:] = u_shifted[:]
v_raw[spinup:] = v_shifted[:]

# Create and save new NetCDF file
new_dataset = Dataset(output_nc_file, 'w', format='NETCDF4')

# Create dimensions (time, height, width)
new_dataset.createDimension('time', time_raw)
new_dataset.createDimension('height', height)
new_dataset.createDimension('width', width)

# Create variables
v_shifted_var = new_dataset.createVariable('v_shifted', np.float32, ('time', 'height', 'width'))
u_shifted_var = new_dataset.createVariable('u_shifted', np.float32, ('time', 'height', 'width'))
flow_mask_var = new_dataset.createVariable('flow_mask', np.float32, ('time', 'height', 'width'))

# Save data
v_shifted_var[:] = v_raw
u_shifted_var[:] = u_raw
flow_mask_var[:] = flow_mask


# Close files
dataset.close()
new_dataset.close()

print(f"Phase-shifted data for u_new and v_new has been saved to '{output_nc_file}'.")
