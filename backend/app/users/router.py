from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.database.mongo import get_db
from app.users.models import UserCreate, UserOut
from app.auth.security import hash_password, verify_password
from app.auth.jwt import create_access_token
from app.auth.dependencies import get_current_user
from app.auth.roles import require_role
from bson import ObjectId

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/register",
    response_model=UserOut,
    summary="User registration",
    description="Self-service registration endpoint. Passwords are hashed server-side.",
    responses={
        200: {
            "description": "New user created",
            "content": {
                "application/json": {
                    "example": {
                        "_id": "65a1f2e3d4c5b6a7f8e9d0c1",
                        "email": "user@example.com",
                        "role": "public"
                    }
                }
            }
        },
        400: {"description": "Email already registered or invalid data"}
    }
)
def register_user(user: UserCreate):
    db = get_db()
    users = db.users

    if users.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")

    # Enforce server-side role assignment: default to public for self-registration
    new_user = {
        "email": user.email,
        "password": hash_password(user.password),
        "role": "public"
    }

    result = users.insert_one(new_user)

    return {
        "_id": str(result.inserted_id),
        "email": user.email,
        "role": "public"
    }


@router.post(
    "/login",
    summary="User login",
    description="Authenticate with email and password. Returns JWT access token.",
    responses={
        200: {
            "description": "Authentication successful",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "<jwt_token>",
                        "token_type": "bearer"
                    }
                }
            }
        },
        401: {"description": "Invalid credentials"}
    }
)
def login_user(form_data: OAuth2PasswordRequestForm = Depends()):
    db = get_db()
    users = db.users

    user = users.find_one({"email": form_data.username})

    if not user or not verify_password(form_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials 🔴")

    token = create_access_token({
        "sub": str(user["_id"]),
        "role": user["role"]
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# Admin: create user with role
@router.post("/", response_model=UserOut)
def create_user(user: UserCreate, admin=Depends(require_role(["admin"]))):
    db = get_db()
    users = db.users

    if users.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = {
        "email": user.email,
        "password": hash_password(user.password),
        "role": user.role or "public"
    }

    result = users.insert_one(new_user)
    created = users.find_one({"_id": result.inserted_id})
    return {"_id": str(created.get("_id")), "email": created.get("email"), "role": created.get("role")}


# Admin: delete a user
@router.delete("/{user_id}")
def delete_user(user_id: str, admin=Depends(require_role(["admin"]))):
    db = get_db()
    users = db.users

    try:
        oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user id")

    result = users.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")

    return {"status": "deleted", "user_id": user_id}

@router.get("/me")
def get_me(current_user = Depends(get_current_user)):
    return current_user

@router.get("/admin-only")
def admin_area(user = Depends(require_role(["admin"]))):
    return {"message": "Welcome admin 👑"}


@router.get("/", response_model=list[UserOut])
def list_users(admin=Depends(require_role(["admin"]))):
    db = get_db()
    users = db.users

    docs = users.find()
    result = []
    for d in docs:
        result.append({
            "_id": str(d.get("_id")),
            "email": d.get("email"),
            "role": d.get("role")
        })
    return result


@router.post("/{user_id}/role")
def set_user_role(user_id: str, payload: dict, admin=Depends(require_role(["admin"]))):
    """Admin-only: change a user's role. Expects JSON {"role": "admin|operator|public|analyst"}."""
    db = get_db()
    users = db.users

    role = payload.get("role")
    if role not in ("admin", "operator", "public", "analyst"):
        raise HTTPException(status_code=400, detail="Invalid role")

    try:
        oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user id")

    result = users.update_one({"_id": oid}, {"$set": {"role": role}})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")

    updated = users.find_one({"_id": oid})
    return {"_id": str(updated["_id"]), "email": updated["email"], "role": updated["role"]}