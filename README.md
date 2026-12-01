# Threshold KDC — Independent Implementation

An educational implementation of a threshold-based Key Distribution Centre (KDC). A master secret is divided into five shares using Shamir Secret Sharing. Any three valid shares can reconstruct the secret; fewer than three cannot.

## Current features
- Prime-field arithmetic over `GF(p)`
- Modular multiplicative inverse using the Extended Euclidean Algorithm
- Shamir Secret Sharing (configurable total shares and threshold)
- Lagrange interpolation to reconstruct the secret
- A local 3-of-5 demonstration and automated tests

## Project structure

```text
threshold-kdc/
├── threshold_kdc/
│   ├── __init__.py
│   ├── field.py
│   ├── shamir.py
│   ├── reconstruct.py
│   └── demo.py
├── tests/
│   └── test_threshold.py
└── README.md
```

## Run locally
Python 3.10 or newer is recommended.

```bash
python -m threshold_kdc.demo
python -m pip install pytest
python -m pytest -q
```

## Important scope note
This is an educational prototype. It currently demonstrates the core threshold cryptography only; it does not yet implement network transport, persistent key storage, controller authentication, production-grade key protection, or a web dashboard. Those are planned extensions, not completed features.

## Attribution and development
This repository is an independent implementation. It does not copy source files from the external KDC repository used as a learning reference. The design uses standard, publicly documented Shamir Secret Sharing and finite-field interpolation concepts.