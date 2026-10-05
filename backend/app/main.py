# FastAPI Mock Endpoints - Week 1
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import PredictRequest, PredictResponse, HealthResponse, MetadataResponse, ModelMetricsResponse
from app.service import prediction_service

app = FastAPI(
    title="Real Estate Price Prediction API",
    description="Dịch vụ API dự đoán giá căn hộ TP.HCM - Nhóm 5",
    version="0.1.0-mock"
)

# Cấu hình CORS để SV4 kết nối giao diện Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", response_model=HealthResponse, tags=["System"])
def get_health():
    return prediction_service.get_health_status()

@app.get("/metadata", response_model=MetadataResponse, tags=["System"])
def get_metadata():
    return prediction_service.get_metadata()

@app.post("/predict", response_model=PredictResponse, tags=["Prediction"])
def predict_price(payload: PredictRequest):
    return prediction_service.predict(payload)

@app.get("/model-metrics", response_model=ModelMetricsResponse, tags=["Evaluation"])
def get_model_metrics():
    return prediction_service.get_metrics()