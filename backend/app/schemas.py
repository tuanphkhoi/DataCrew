from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class AreaNameEnum(str, Enum):
    BINH_THANH = "Bình Thạnh"
    GO_VAP = "Gò Vấp"
    QUAN_10 = "Quận 10"
    QUAN_2 = "Quận 2"
    QUAN_4 = "Quận 4"
    QUAN_7 = "Quận 7"
    QUAN_B = "Quận B"
    THU_DUC = "Thủ Đức"
    TAN_BINH = "Tân Bình"


class PredictionRequest(BaseModel):
    area_name: AreaNameEnum = Field(
        ..., description="Tên khu vực/quận thuộc danh mục cho phép"
    )
    area_m2: float = Field(
        ..., description="Diện tích căn hộ tính bằng m² (bắt buộc, > 0)"
    )
    bedrooms: int = Field(
        ..., description="Số phòng ngủ (bắt buộc, >= 0)"
    )
    bathrooms: Optional[int] = Field(
        default=1, description="Số phòng vệ sinh (tùy chọn, >= 0)"
    )
    furnishing: Optional[str] = Field(
        default=None, description="Tình trạng nội thất (tùy chọn)"
    )

    # Kiểm tra giới hạn diện tích > 0 và <= 5000 m²
    @field_validator("area_m2")
    @classmethod
    def validate_area_m2(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Diện tích căn hộ phải lớn hơn 0 m².")
        if v > 5000:
            raise ValueError(
                "Diện tích vượt quá giới hạn mô hình hỗ trợ (tối đa 5,000 m²)."
            )
        return v

    # Kiểm tra giới hạn số phòng ngủ >= 0 và <= 30
    @field_validator("bedrooms")
    @classmethod
    def validate_bedrooms(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Số phòng ngủ không được là số âm.")
        if v > 30:
            raise ValueError(
                "Số phòng ngủ vượt quá giới hạn mô hình hỗ trợ (tối đa 30 phòng)."
            )
        return v


class PredictionResponse(BaseModel):
    price_vnd: float = Field(..., description="Tổng giá rao bán ước tính (VNĐ)")
    price_per_m2: float = Field(..., description="Giá ước tính trên mỗi m² (VNĐ/m²)")
    model_version: str = Field(default="v1.0.0-mock", description="Phiên bản mô hình")
    warnings: List[str] = Field(
        default_factory=list, description="Danh sách cảnh báo ngoài phạm vi"
    )
