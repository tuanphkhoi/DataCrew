from pydantic import BaseModel, Field
from typing import Optional, List, Dict

# Dữ liệu Frontend (SV4) gửi lên khi muốn dự đoán
class PredictRequest(BaseModel):
    area_name: str = Field(..., description="Tên khu vực/quận huyện tại TP.HCM", example="Quận 7")
    area_m2: float = Field(..., gt=0, description="Diện tích căn hộ (m²), phải > 0", example=68.5)
    bedrooms: int = Field(..., ge=0, description="Số phòng ngủ (>= 0)", example=2)
    bathrooms: Optional[int] = Field(None, ge=0, description="Số phòng vệ sinh (tùy chọn)", example=2)
    floor: Optional[int] = Field(None, description="Số tầng (tùy chọn)", example=8)
    furnishing: Optional[str] = Field(None, description="Tình trạng nội thất", example="Đầy đủ")

# Kết quả Backend trả về cho Frontend
class PredictResponse(BaseModel):
    price_vnd: float = Field(..., description="Tổng giá rao bán ước tính (VNĐ)")
    price_per_m2: float = Field(..., description="Đơn giá ước tính (Triệu VNĐ/m²)")
    model_version: str = Field(..., description="Phiên bản mô hình")
    warnings: List[str] = Field(default=[], description="Danh sách cảnh báo ngoài phạm vi")
    is_mock: bool = Field(default=True, description="Cờ đánh dấu dữ liệu giả lập Tuần 1")

# Trả về cho GET /health
class HealthResponse(BaseModel):
    status: str = Field(..., example="ok")
    model_loaded: bool = Field(..., example=False)

# Trả về cho GET /metadata
class MetadataResponse(BaseModel):
    features: List[str]
    categories: Dict[str, List[str]]
    supported_ranges: Dict[str, Dict[str, float]]

# Trả về cho GET /model-metrics
class ModelMetricsResponse(BaseModel):
    MAE: float
    RMSE: float
    R2: float
    test_size: float
    split_method: str