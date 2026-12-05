"""
Physical constants used throughout the simulation.

Keeping these in one place means every module derives numbers from the
same assumptions, and you only have to change a value (e.g. ambient
temperature on launch day) in one spot.
"""

# --- Universal / environmental ---
G = 9.80665                 # m/s^2, standard gravity
P_ATM = 101_325.0           # Pa, standard atmospheric pressure
T_ATM = 293.15              # K, ambient/reservoir temperature; used as the trapped-air starting temperature
RHO_AIR_AMBIENT = 1.225     # kg/m^3, ambient air density 

# --- Water ---
RHO_WATER = 1000.0          # kg/m^3

# --- Air (treated as an ideal diatomic gas) ---
GAMMA_AIR = 1.4                      # Cp/Cv for air 
R_AIR = 287.05                       # J/(kg*K), specific gas constant for dry air (R_universal / molar_mass_air)
CV_AIR = R_AIR / (GAMMA_AIR - 1.0)   # J/(kg*K)
CP_AIR = GAMMA_AIR * CV_AIR          # J/(kg*K)

CRITICAL_PRESSURE_RATIO = (2.0 / (GAMMA_AIR + 1.0)) ** (GAMMA_AIR / (GAMMA_AIR - 1.0))
