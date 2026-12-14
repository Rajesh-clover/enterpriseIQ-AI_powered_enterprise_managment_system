
from app.database.session import SessionLocal
from app.services.auth_service import create_admin_user

db = SessionLocal()

try:
    admin = create_admin_user(
        db=db,
        full_name="System Admin",
        email="admin@example.com",
        password="Admin@123"
    )

    print(f"Admin created successfully: {admin.email}")

except Exception as e:
    print(f"Error: {e}")

finally:
    db.close()
