"""
Global configuration for the Threshold KDC.
"""

# A standard 521-bit Mersenne prime.

# massive room for 256-bit AES keys and beyond.
PRIME_P = 2**521 - 1

# The total number of controllers (substations) in the microgrid
NUM_CONTROLLERS = 5

# The minimum number of shares required to reconstruct the master key
THRESHOLD = 3