"""
Пидантические модели для проверки запросов/ответов.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional


class PhoneAddressCreate(BaseModel):
    """Модель для создания нового сопоставления телефонного адреса."""
    phone: str = Field(..., description="Phone number (e.g., +1234567890)", min_length=1)
    address: str = Field(..., description="Physical address", min_length=1)

    @validator('phone')
    def validate_phone(cls, v):
        """Базовая проверка номера телефона — удаление пробелов."""
        return v.strip().replace(' ', '').replace('-', '')

    class Config:
        schema_extra = {
            "example": {
                "phone": "+1234567890",
                "address": "123 Main St, City, State 12345"
            }
        }


class PhoneAddressUpdate(BaseModel):
    """Модель для обновления существующего адреса."""
    address: str = Field(..., description="New physical address", min_length=1)

    class Config:
        schema_extra = {
            "example": {
                "address": "456 Oak Ave, City, State 67890"
            }
        }


class PhoneAddressResponse(BaseModel):
    """Модель для ответа на вопрос «телефон-адрес»."""
    phone: str = Field(..., description="Phone number")
    address: str = Field(..., description="Associated address")

    class Config:
        schema_extra = {
            "example": {
                "phone": "+1234567890",
                "address": "123 Main St, City, State 12345"
            }
        }

