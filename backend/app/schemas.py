from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator


class AreaNameEnum(str, Enum):
    BINH_THANH = "Bình Thạnh"
    BINH_TAN = "Bình Tân"
    GO_VAP = "Gò Vấp"
    QUAN_10 = "Quận 10"
    QUAN_2 = "Quận 2"
    QUAN_4 = "Quận 4"
    QUAN_7 = "Quận 7"
    THU_DUC = "Thủ Đức"
    TAN_BINH = "Tân Bình"


class PredictionRequest(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "examples": [
                {
                    "area_name": "Quận 7",
                    "area_m2": 65.0,
                    "bedrooms": 2,
                    "bathrooms": 2,
                    "furnishing": "Đầy đủ",
                }
            ]
        },
    )

    area_name: AreaNameEnum = Field(
        ...,
        validation_alias=AliasChoices("area_name", "district"),
        serialization_alias="area_name",
        description=(
            "Tên khu vực/quận thuộc danh mục cho phép (chuẩn: area_name; "
            "hỗ trợ tương thích ngược alias: district)."
        ),
    )
    area_m2: float = Field(
        ..., description="Diện tích căn hộ tính bằng m² (bắt buộc, > 0 và <= 5000)"
    )
    bedrooms: int = Field(
        ..., description="Số phòng ngủ (bắt buộc, số nguyên từ 0 đến 30)"
    )
    bathrooms: Optional[int] = Field(
        default=1, ge=0, le=30, description="Số phòng vệ sinh (tùy chọn, >= 0)"
    )
    furnishing: Optional[str] = Field(
        default=None, description="Tình trạng nội thất (tùy chọn)"
    )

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
    model_version: str = Field(..., description="Phiên bản mô hình đang phục vụ")
    warnings: List[str] = Field(
        default_factory=list, description="Danh sách cảnh báo ngoài phạm vi"
    )


class HealthResponse(BaseModel):
    status: str = Field(..., description="Trạng thái dịch vụ ('ok' hoặc 'degraded')")
    model_loaded: bool = Field(..., description="Cờ cho biết pipeline.joblib đã nạp hay chưa")
    model_version: str = Field(..., description="Phiên bản mô hình hiện tại")
    error: Optional[str] = Field(default=None, description="Chi tiết lỗi nếu chưa nạp được mô hình")


class MetadataResponse(BaseModel):
    model_name: str
    model_version: str
    features: List[str]
    features_numeric: List[str]
    features_categorical: List[str]
    field_aliases: Dict[str, List[str]]
    target: str
    target_unit: str
    categories: Dict[str, List[str]]
    supported_ranges: Dict[str, Dict[str, float]]
    row_count: Optional[int] = None
    train_rows: Optional[int] = None
    validation_rows: Optional[int] = None
    test_rows: Optional[int] = None
    data_file: Optional[str] = None
    created_at: Optional[str] = None
    note: Optional[str] = None
    source_file: str


class ModelComparisonItem(BaseModel):
    model: str
    MAE_VND: float
    RMSE_VND: float
    R2: float
    test_rows: Optional[int] = None
    split_method: Optional[str] = None
    target_unit: str = "VND"


class ModelMetricsResponse(BaseModel):
    model_name: str
    model_version: str
    MAE_VND: Optional[float] = None
    RMSE_VND: Optional[float] = None
    R2: Optional[float] = None
    target_unit: str = "VND"
    baseline_median_train_vnd: Optional[float] = None
    baseline: Optional[ModelComparisonItem] = None
    models: List[ModelComparisonItem] = Field(default_factory=list)
    split_method: Optional[str] = None
    split_ratio: Optional[Dict[str, float]] = None
    train_rows: Optional[int] = None
    validation_rows: Optional[int] = None
    test_rows: Optional[int] = None
    created_at: Optional[str] = None
    source_files: List[str] = Field(default_factory=list)


class ErrorDetail(BaseModel):
    field: str = Field(..., description="Tên trường dữ liệu bị lỗi")
    message: str = Field(..., description="Thông báo lỗi tiếng Việt hiển thị cho người dùng")


class ErrorResponse(BaseModel):
    success: bool = False
    error_type: str = Field(..., description="Mã loại lỗi (ValidationError, HTTPException, InternalServerError)")
    message: str = Field(..., description="Thông báo tóm tắt lỗi")
    details: List[ErrorDetail] = Field(default_factory=list, description="Danh sách chi tiết lỗi theo từng trường")
