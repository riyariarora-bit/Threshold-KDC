from authentication.credentials import get_credential

class Authorizer:
    @staticmethod
    def is_allowed(controller_id: int, action: str) -> bool:
        """
        Determines if a controller has the right to perform a specific action.
        """
        record = get_credential(controller_id)
        if not record:
            return False
            
        role = record["role"]
        
        # Define permissions based on role
        if role == "SUBSTATION":
            allowed_actions = ["PROVIDE_SHARE", "REQUEST_RECONSTRUCTION"]
            return action in allowed_actions
            
        return False