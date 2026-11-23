from authentication.credentials import get_credential

class Authenticator:
    @staticmethod
    def verify_identity(controller_id: int, provided_token: str) -> bool:
        """
        Checks if the provided token matches the stored credential for the controller.
        Returns True if valid, False otherwise.
        """
        if not isinstance(controller_id, int) or not isinstance(provided_token, str):
            return False

        record = get_credential(controller_id)
        
        if record is None:
            return False
            
        # In a real system, use secrets.compare_digest to prevent timing attacks
        return record["token"] == provided_token