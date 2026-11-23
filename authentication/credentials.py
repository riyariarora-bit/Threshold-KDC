# In a real system, these would be hashed passwords or certificates.
# For simulation, we use secure tokens.
CREDENTIALS_DB = {
    1: {"token": "token-sub-a", "role": "SUBSTATION"},
    2: {"token": "token-sub-b", "role": "SUBSTATION"},
    3: {"token": "token-sub-c", "role": "SUBSTATION"},
    4: {"token": "token-sub-d", "role": "SUBSTATION"},
    5: {"token": "token-sub-e", "role": "SUBSTATION"},
}

def get_credential(controller_id: int) -> dict | None:
    """Retrieves the credential record for a controller."""
    return CREDENTIALS_DB.get(controller_id)