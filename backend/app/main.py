from contextlib import asynccontextmanager
import logging
import os

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.schemas import (
    ErrorResponse,
    HealthResponse,
    MetadataResponse,
    ModelMetricsResponse,
    PredictionRequest,
    PredictionResponse,
)
from app.service import prediction_service

logger = logging.getLogger("datacrew.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    prediction_service.load_model()
    yield


app = FastAPI(
    title="Real Estate Price Prediction API",
    description=(
        "Backend API phục vụ dự đoán giá căn hộ tại TP.HCM - Dự án DataCrew (SV3).\n\n"
        "- Trường khu vực chuẩn: `area_name` (hỗ trợ tương thích ngược alias `district`).\n"
        "- Chuẩn hóa phản hồi lỗi HTTP `422` và `500` theo cấu trúc `ErrorResponse`."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Cấu hình CORS linh hoạt qua biến môi trường CORS_ORIGINS (mặc định '*' cho dev/preview)
_raw_origins = os.getenv("CORS_ORIGINS", "*").strip()
_allow_origins = (
    ["*"]
    if _raw_origins == "*"
    else [o.strip() for o in _raw_origins.split(",") if o.strip()]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


def _cors_headers_for_error(request: Request) -> dict:
    origin = request.headers.get("origin")
    if not origin:
        return {}
    if "*" in _allow_origins:
        return {"Access-Control-Allow-Origin": "*"}
    if origin in _allow_origins:
        return {"Access-Control-Allow-Origin": origin, "Vary": "Origin"}
    return {}


# Chuẩn hóa lỗi Validation (HTTP 422) trả về tiếng Việt cho Frontend UI
@app.exception_handler(RequestValidationError)
async def custom_validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    formatted_errors = []
    seen_fields = set()

    for error in exc.errors():
        field_path = [str(loc) for loc in error["loc"] if loc != "body"]
        # Chuẩn hóa alias district -> area_name để Frontend ánh xạ đúng ô nhập
        if field_path and field_path[-1] == "district":
            field_path[-1] = "area_name"
        field_name = " -> ".join(field_path) if field_path else "dữ liệu"

        if field_name in seen_fields:
            continue
        seen_fields.add(field_name)

        msg = error["msg"]
        if "Input should be greater than 0" in msg:
            msg = "Diện tích căn hộ phải lớn hơn 0 m²."
        elif "Input should be greater than or equal to 0" in msg:
            msg = "Giá trị phải lớn hơn hoặc bằng 0."
        elif "Input should be a valid integer" in msg:
            msg = "Giá trị phải là số nguyên hợp lệ."
        elif "Input should be a valid number" in msg:
            msg = "Giá trị phải là số hợp lệ."
        elif "Field required" in msg:
            msg = "Trường này là bắt buộc, không được bỏ trống."
        elif msg.startswith("Input should be "):
            msg = "Khu vực không nằm trong danh sách hỗ trợ."
        elif msg.startswith("Value error, "):
            msg = msg.replace("Value error, ", "")

        formatted_errors.append({"field": field_name, "message": msg})

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error_type": "ValidationError",
            "message": "Dữ liệu nhập vào không hợp lệ. Vui lòng kiểm tra lại thông tin.",
            "details": formatted_errors,
        },
        headers=_cors_headers_for_error(request),
    )


# Chuẩn hóa HTTPException (404, 405, 503, ...)
@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(
    request: Request, exc: StarletteHTTPException
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error_type": "HTTPException",
            "message": str(exc.detail),
            "details": [],
        },
        headers=_cors_headers_for_error(request),
    )


# Chuẩn hóa lỗi nội bộ không lường trước (HTTP 500) để không làm sập API / lộ traceback
@app.exception_handler(Exception)
async def custom_internal_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error_type": "InternalServerError",
            "message": "Đã xảy ra lỗi hệ thống nội bộ. Vui lòng thử lại sau.",
            "details": [],
        },
        headers=_cors_headers_for_error(request),
    )


@app.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Kiểm tra tình trạng máy chủ và mô hình",
)
async def health_check():
    return prediction_service.get_health_status()


@app.get(
    "/metadata",
    response_model=MetadataResponse,
    status_code=status.HTTP_200_OK,
    summary="Lấy metadata mô hình, danh mục khu vực và phạm vi hỗ trợ",
    responses={500: {"model": ErrorResponse}},
)
async def get_metadata():
    return prediction_service.get_metadata()


@app.get(
    "/model-metrics",
    response_model=ModelMetricsResponse,
    status_code=status.HTTP_200_OK,
    summary="Lấy chỉ số đánh giá mô hình và so sánh Baseline trên tập Test",
    responses={500: {"model": ErrorResponse}},
)
async def get_model_metrics():
    return prediction_service.get_metrics()


@app.post(
    "/predict",
    response_model=PredictionResponse,
    status_code=status.HTTP_200_OK,
    summary="Dự đoán giá rao bán căn hộ tại TP.HCM",
    responses={
        422: {"model": ErrorResponse, "description": "Dữ liệu đầu vào không hợp lệ"},
        500: {"model": ErrorResponse, "description": "Lỗi hệ thống nội bộ"},
        503: {"model": ErrorResponse, "description": "Mô hình chưa sẵn sàng"},
    },
)
async def predict_endpoint(payload: PredictionRequest):
    try:
        return prediction_service.predict(payload)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        )
