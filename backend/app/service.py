import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import pandas as pd

from app.schemas import (
    AreaNameEnum,
    HealthResponse,
    MetadataResponse,
    ModelComparisonItem,
    ModelMetricsResponse,
    PredictionRequest,
    PredictionResponse,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "models" / "pipeline.joblib"
METADATA_PATH = PROJECT_ROOT / "models" / "metadata.json"
MODEL_METRICS_JSON_PATH = PROJECT_ROOT / "reports" / "model_metrics.json"
METRICS_CSV_PATH = PROJECT_ROOT / "reports" / "metrics.csv"


class PredictionService:
    def __init__(self) -> None:
        self.model: Any = None
        self.metadata: Dict[str, Any] = {}
        self.metrics_json: Optional[Dict[str, Any]] = None
        self.metrics_csv_rows: List[ModelComparisonItem] = []
        self.is_model_loaded: bool = False
        self.model_version: str = "unloaded"
        self.load_error: Optional[str] = None

    def _load_metadata_file(self) -> Dict[str, Any]:
        if not METADATA_PATH.exists():
            return {}
        with open(METADATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    def _load_metrics_sources(self) -> None:
        self.metrics_json = None
        self.metrics_csv_rows = []

        if MODEL_METRICS_JSON_PATH.exists():
            try:
                with open(MODEL_METRICS_JSON_PATH, "r", encoding="utf-8") as f:
                    self.metrics_json = json.load(f)
            except Exception:
                self.metrics_json = None

        if METRICS_CSV_PATH.exists():
            try:
                rows: List[ModelComparisonItem] = []
                with open(METRICS_CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
                    for row in csv.DictReader(f):
                        rows.append(
                            ModelComparisonItem(
                                model=row["model"],
                                MAE_VND=float(row["MAE_VND"]),
                                RMSE_VND=float(row["RMSE_VND"]),
                                R2=float(row["R2"]),
                                test_rows=int(row["test_rows"]) if row.get("test_rows") else None,
                                split_method=row.get("split_method") or None,
                                target_unit=row.get("target_unit") or "VND",
                            )
                        )
                self.metrics_csv_rows = rows
            except Exception:
                self.metrics_csv_rows = []

    def load_model(self) -> None:
        self.load_error = None
        try:
            self.metadata = self._load_metadata_file()
        except Exception as exc:
            self.metadata = {}
            self.load_error = f"Không đọc được metadata.json: {exc}"

        self._load_metrics_sources()

        if not MODEL_PATH.exists():
            self.is_model_loaded = False
            self.load_error = f"Không tìm thấy file mô hình tại {MODEL_PATH}"
            return

        try:
            self.model = joblib.load(MODEL_PATH)
            self.is_model_loaded = True
            model_name = self.metadata.get("model_name", "Pipeline")
            ver = self.metadata.get("model_version", "1.0")
            self.model_version = f"{model_name}-v{ver}"
        except Exception as exc:
            self.model = None
            self.is_model_loaded = False
            self.load_error = f"Lỗi khi nạp mô hình pipeline.joblib: {exc}"

    def get_health_status(self) -> HealthResponse:
        return HealthResponse(
            status="ok" if self.is_model_loaded else "degraded",
            model_loaded=self.is_model_loaded,
            model_version=self.model_version,
            error=self.load_error,
        )

    def get_metadata(self) -> MetadataResponse:
        features_num = self.metadata.get("features_numeric", ["area_m2", "bedrooms"])
        features_cat = self.metadata.get("features_categorical", ["area_name"])
        ranges = self.metadata.get("data_ranges", {})
        area_range = ranges.get("area_m2", {"min": 25.0, "max": 115.0})
        bed_range = ranges.get("bedrooms", {"min": 0, "max": 3})
        return MetadataResponse(
            model_name=self.metadata.get("model_name", "RandomForest"),
            model_version=self.model_version,
            features=features_cat + features_num,
            features_numeric=features_num,
            features_categorical=features_cat,
            field_aliases={"area_name": ["area_name", "district"]},
            target=self.metadata.get("target", "price_vnd"),
            target_unit=self.metadata.get("target_unit", "VND"),
            categories={
                "area_name": [area.value for area in AreaNameEnum],
            },
            supported_ranges={
                "area_m2": {
                    "min": float(area_range.get("min", 25.0)),
                    "max": float(area_range.get("max", 115.0)),
                    "hard_min": 0.0,
                    "hard_max": 5000.0,
                },
                "bedrooms": {
                    "min": float(bed_range.get("min", 0)),
                    "max": float(bed_range.get("max", 3)),
                    "hard_min": 0.0,
                    "hard_max": 30.0,
                },
            },
            row_count=self.metadata.get("row_count_after_basic_checks"),
            train_rows=self.metadata.get("train_rows"),
            validation_rows=self.metadata.get("validation_rows"),
            test_rows=self.metadata.get("test_rows"),
            data_file=self.metadata.get("data_file"),
            created_at=self.metadata.get("created_at"),
            note=self.metadata.get("note"),
            source_file="models/metadata.json" if METADATA_PATH.exists() else "fallback",
        )

    def get_metrics(self) -> ModelMetricsResponse:
        # Đọc lại nhẹ nếu file báo cáo mới được bổ sung sau khi khởi động
        if self.metrics_json is None and MODEL_METRICS_JSON_PATH.exists():
            self._load_metrics_sources()
        elif not self.metrics_csv_rows and METRICS_CSV_PATH.exists():
            self._load_metrics_sources()

        source_files: List[str] = []
        meta_metrics = self.metadata.get("test_metrics", {})
        model_name = self.metadata.get("model_name", "Ridge")

        mae = meta_metrics.get("MAE_VND")
        rmse = meta_metrics.get("RMSE_VND")
        r2 = meta_metrics.get("R2")
        split_method = None
        baseline_item: Optional[ModelComparisonItem] = None

        if METADATA_PATH.exists():
            source_files.append("models/metadata.json")

        if self.metrics_json:
            source_files.append("reports/model_metrics.json")
            mae = self.metrics_json.get("MAE_VND", self.metrics_json.get("MAE", mae))
            rmse = self.metrics_json.get("RMSE_VND", self.metrics_json.get("RMSE", rmse))
            r2 = self.metrics_json.get("R2", r2)
            split_method = self.metrics_json.get("split_method", split_method)

        if self.metrics_csv_rows:
            source_files.append("reports/metrics.csv")
            for item in self.metrics_csv_rows:
                if item.model.lower().startswith("baseline"):
                    baseline_item = item
                elif item.model.lower() == model_name.lower():
                    if self.metrics_json is None:
                        mae = item.MAE_VND
                        rmse = item.RMSE_VND
                        r2 = item.R2
                    if split_method is None:
                        split_method = item.split_method

        return ModelMetricsResponse(
            model_name=model_name,
            model_version=self.model_version,
            MAE_VND=mae,
            RMSE_VND=rmse,
            R2=r2,
            target_unit=self.metadata.get("target_unit", "VND"),
            baseline_median_train_vnd=self.metadata.get("baseline_median_train_vnd"),
            baseline=baseline_item,
            models=self.metrics_csv_rows,
            split_method=split_method or "random 70/15/15, seed=42",
            split_ratio=self.metadata.get("split_ratio"),
            train_rows=self.metadata.get("train_rows"),
            validation_rows=self.metadata.get("validation_rows"),
            test_rows=self.metadata.get("test_rows"),
            created_at=self.metadata.get("created_at"),
            source_files=source_files,
        )

    def predict(self, payload: PredictionRequest) -> PredictionResponse:
        if not self.is_model_loaded or self.model is None:
            raise RuntimeError(
                self.load_error or "Mô hình dự đoán chưa được nạp vào máy chủ."
            )

        input_df = pd.DataFrame(
            [
                {
                    "area_m2": float(payload.area_m2),
                    "bedrooms": int(payload.bedrooms),
                    "area_name": payload.area_name.value,
                }
            ]
        )
        raw_pred = float(self.model.predict(input_df)[0])
        price_vnd = max(raw_pred, 0.0)
        price_per_m2 = round(price_vnd / payload.area_m2, 2)

        warnings = []
        if payload.area_m2 > 300:
            warnings.append(
                "Diện tích lớn hơn 300 m² vượt ngoài phạm vi phổ biến mô hình hỗ trợ, kết quả chỉ mang tính tham khảo."
            )
        if payload.bedrooms > 10:
            warnings.append(
                "Số phòng ngủ lớn hơn 10 vượt ngoài phạm vi dữ liệu huấn luyện (0–3 phòng ngủ), kết quả chỉ mang tính tham khảo."
            )

        return PredictionResponse(
            price_vnd=price_vnd,
            price_per_m2=price_per_m2,
            model_version=self.model_version,
            warnings=warnings,
        )


prediction_service = PredictionService()
