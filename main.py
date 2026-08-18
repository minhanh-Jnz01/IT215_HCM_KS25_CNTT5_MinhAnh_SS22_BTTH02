from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from auth import create_access_token, hash_password, verify_password
from database import Base, engine, get_db
from dependencies import get_current_user, require_doctor
from models import MedicalStaff
from schemas import (
    MedicalLogin,
    MedicalRegister,
    PrescriptionCreate,
    TokenResponse
)


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="MedCare E-Prescription API",
    description="Doctor Authentication & E-Prescription Authorization",
    version="1.0.0"
)


@app.get("/")
def root():

    return {
        "message": "MedCare E-Prescription API"
    }


# =========================================================
# REGISTER
# =========================================================

@app.post("/api/v1/medical/register")
def register(
    data: MedicalRegister,
    db: Session = Depends(get_db)
):

    existing_user = (
        db.query(MedicalStaff)
        .filter(
            MedicalStaff.username == data.username
        )
        .first()
    )

    if existing_user:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )

    hashed_password = hash_password(
        data.password
    )

    new_staff = MedicalStaff(
        username=data.username,
        hashed_password=hashed_password,
        role=data.role
    )

    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)

    return {
        "message": "Đăng ký thành công",
        "username": new_staff.username,
        "role": new_staff.role
    }


# =========================================================
# LOGIN
# =========================================================

@app.post(
    "/api/v1/medical/login",
    response_model=TokenResponse
)
def login(
    data: MedicalLogin,
    db: Session = Depends(get_db)
):

    user = (
        db.query(MedicalStaff)
        .filter(
            MedicalStaff.username == data.username
        )
        .first()
    )

    if not user:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thông tin đăng nhập không chính xác"
        )

    password_valid = verify_password(
        data.password,
        user.hashed_password
    )

    if not password_valid:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thông tin đăng nhập không chính xác"
        )

    access_token = create_access_token(
        user.username,
        user.role
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# =========================================================
# CREATE PRESCRIPTION
# ONLY DOCTOR
# =========================================================

@app.post("/api/v1/prescriptions")
def create_prescription(
    prescription: PrescriptionCreate,
    current_user: dict = Depends(require_doctor)
):

    return {
        "message": "Tạo đơn thuốc thành công",
        "doctor": current_user["username"],
        "patient_name": prescription.patient_name,
        "medicine": prescription.medicine,
        "dosage": prescription.dosage
    }


# =========================================================
# VIEW PRESCRIPTIONS
# DOCTOR + PHARMACIST
# =========================================================

@app.get("/api/v1/prescriptions/view")
def view_prescriptions(
    current_user: dict = Depends(get_current_user)
):

    return {
        "message": "Xem đơn thuốc thành công",
        "user": current_user["username"],
        "role": current_user["role"],
        "prescriptions": [
            {
                "id": 1,
                "patient_name": "Nguyen Van A",
                "medicine": "Paracetamol",
                "dosage": "500mg"
            }
        ]
    }