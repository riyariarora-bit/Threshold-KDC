# Threshold KDC — Independent Implementation

An educational implementation of a threshold-based Key Distribution Centre (KDC). A master secret is divided into five shares using Shamir Secret Sharing. Any three valid shares can reconstruct the secret; fewer than three cannot.

## Features implemented
- Prime-field arithmetic over `GF(p)` and modular inverse
- Shamir Secret Sharing and Lagrange interpolation
- In-memory controller registration and active/inactive status
- Share distribution to registered controllers
- Reconstruction using shares from active controllers
- FastAPI endpoints for controller and key operations
- Tests for cryptography, manager logic, and API routes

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
│   ├── test_manager.py
│   └── test_api.py
├── api.py
├── requirements.txt
└── README.md
```

## Install and run

Python 3.10 or newer is recommended.

```bash
python -m pip install -r requirements.txt
uvicorn api:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation.

Run the demo and tests in separate terminal commands:

```bash
python -m threshold_kdc.demo
python -m pytest -q
```

## API overview

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/controllers/register` | Register a controller |
| GET | `/controllers` | List controller status |
| PATCH | `/controllers/{controller_id}/status` | Activate/deactivate controller |
| POST | `/keys/generate` | Generate secret and distribute shares |
| POST | `/keys/reconstruct` | Reconstruct using active shares |

## Security and scope

This is an educational prototype, not a production key-management service. Controller records and shares are held in memory and are lost when the process restarts. There is no authentication, authorization, secure persistent storage, encrypted share delivery, audit logging, or production deployment configuration. The reconstruction endpoint returns the recovered value for local demonstration only. Do not expose this API to the public internet or use it to protect real secrets.

## Attribution and development

This repository is an independent implementation. It does not copy source files from the external KDC repository used as a learning reference. The implementation is based on standard Shamir Secret Sharing and finite-field interpolation concepts.
