"""
Global configuration for the Threshold KDC.
"""

# A standard 256-bit safe prime.
# This guarantees our finite field GF(P) is large enough to hold a 256-bit key.
PRIME_P = 2**256 - 2**224 + 2**192 + 2**96 - 1

# The total number of controllers (substations) in the microgrid
NUM_CONTROLLERS = 5

# The minimum number of shares required to reconstruct the master key
THRESHOLD = 3
