from app.schemas import PredictRequest, PredictResponse, MetadataResponse, ModelMetricsResponse

class PredictionService:
    def __init__(self):
        self.is_model_loaded = False
        self.model_version = "v0.0-mock-baseline"

    def get_health_status(self):
        return {"status": "ok", "model_loaded": self.is_model_loaded}

    def get_metadata(self) -> MetadataResponse:
        return MetadataResponse(
            features=["area_name", "area_m2", "bedrooms", "bathrooms", "floor", "furnishing"],
            categories={
                "area_name": ["Quận 1", "Quận 2", "Quận 7", "Bình Thạnh", "Thủ Đức"],
                "furnishing": ["Cao cấp", "Đầy đủ", "Cơ bản", "Bàn giao thô"]
            },
            supported_ranges={
                "area_m2": {"min": 15.0, "max": 300.0},
                "bedrooms": {"min": 0, "max": 10}
            }
        )

    def get_metrics(self) -> ModelMetricsResponse:
        return ModelMetricsResponse(
            MAE=250.0,
            RMSE=380.0,
            R2=0.65,
            test_size=0.15,
            split_method="Chia theo nhóm/thời gian cố định seed"
        )

    def predict(self, payload: PredictRequest) -> PredictResponse:
        # Tính giá giả lập làm mẫu (45 triệu VNĐ/m²)
        mock_price_per_m2 = 45.0
        total_price_vnd = payload.area_m2 * mock_price_per_m2 * 1_000_000

        warnings_list = []
        if payload.area_m2 > 200.0:
            warnings_list.append("Diện tích lớn hơn phạm vi phổ biến trong tập huấn luyện.")

        return PredictResponse(
            price_vnd=total_price_vnd,
            price_per_m2=mock_price_per_m2,
            model_version=self.model_version,
            warnings=warnings_list,
            is_mock=True
        )

prediction_service = PredictionService()