from fastapi import Depends, HTTPException
from app.auth.dependencies import get_current_user

def require_role(required_roles: list):
    def role_checker(user = Depends(get_current_user)):
        if user["role"] not in required_roles:
            raise HTTPException(
                status_code=403,
                detail="Not enough permissions"
            )
        return user
    return role_checker