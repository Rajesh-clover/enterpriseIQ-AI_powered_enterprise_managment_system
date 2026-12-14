# from fastapi import Depends, HTTPException
# from sqlalchemy.orm import Session


# from app.core.security import get_current_user, require_admin

# from app.database.session import get_db
# from app.models.user import User


# # Authentication
# def get_current_user(
#     credentials = Depends(security),
#     db: Session = Depends(get_db)
# ):
#     token = credentials.credentials

#     user_id = verify_token(token)

#     user = db.get(User, user_id)

#     if not user or not user.is_active:
#         raise HTTPException(
#             status_code=401,
#             detail="User not authenticated"
#         )

#     return user


# # Authorization - Admin only
# def require_admin(
#     current_user: User = Depends(get_current_user)
# ):
#     if current_user.role != "ADMIN":
#         raise HTTPException(
#             status_code=403,
#             detail="Admin access required"
#         )

#     return current_user


# # Authorization - Admin or Employee
# def require_authenticated_user(
#     current_user: User = Depends(get_current_user)
# ):
#     return current_user



from fastapi import Depends

from app.core.security import get_current_user, require_admin
from app.models.user import User


# Allow any authenticated user
def require_authenticated_user(
    current_user: User = Depends(get_current_user)
) -> User:
    return current_user