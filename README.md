# Threshold KDC — Independent Implementation

An educational implementation of a threshold-based Key Distribution Centre (KDC). A master secret is divided into five shares using Shamir Secret Sharing. Any three valid shares can reconstruct the secret; fewer than three cannot.

## Current features
- Prime-field arithmetic over `GF(p)`
- Modular multiplicative inverse using the Extended Euclidean Algorithm
- Shamir Secret Sharing with configurable share count and threshold
- Lagrange interpolation to reconstruct the secret
- In-memory controller registration and active/inactive status
- Share distribution to registered controllers
- Reconstruction using shares from active controllers
- Automated tests for core cryptography and controller management

## Project structure

```text
threshold-kdc/
├── threshold_kdc/
│   ├── __init__.py
│   ├── field.py
│   ├── shamir.py
│   ├── reconstruct.py
│   ├── manager.py
│   └── demo.py
├── tests/
│   ├── test_threshold.py
│   └── test_manager.py
├── requirements.txt
└── README.md
```

## Run locally
Python 3.10 or newer is recommended.

```bash
python -m threshold_kdc.demo
python -m pip install -r requirements.txt
python -m pytest -q
```

## Manager example

```python
from threshold_kdc.manager import KDCManager

kdc = KDCManager(total_controllers=5, threshold=3)
for number in range(1, 6):
    kdc.register_controller(f"controller-{number}")

kdc.generate_and_distribute()
recovered_secret = kdc.reconstruct_from_active()
print("Recovered:", recovered_secret)
```

## Security and scope
This is an educational prototype, not a production key-management service. Controller records and shares are held in memory. There is no network transport, persistent secure storage, controller authentication, encrypted share delivery, audit logging, or web dashboard yet. The demo API exposes shares within the local process and should not be deployed as-is.

## Attribution and development
This repository is an independent implementation. It does not copy source files from the external KDC repository used as a learning reference. The implementation is based on standard Shamir Secret Sharing and finite-field interpolation concepts.
