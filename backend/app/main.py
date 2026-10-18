from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.schemas import PredictionRequest, PredictionResponse

app = FastAPI(
    title="Real Estate Price Prediction API",
    description="Backend API phục vụ dự đoán giá căn hộ - SV3 Phụ trách",
    version="1.0.0",
)


# Bộ xử lý lỗi Validation trả về định dạng chuẩn tiếng Việt cho Frontend UI
@app.exception_handler(RequestValidationError)
async def custom_validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    formatted_errors = []

    for error in exc.errors():
        field_path = [str(loc) for loc in error["loc"] if loc != "body"]
        field_name = " -> ".join(field_path) if field_path else "dữ liệu"

        msg = error["msg"]

        # Tự động dịch các câu thông báo lỗi mặc định sang tiếng Việt
        if "Input should be greater than 0" in msg:
            msg = "Diện tích căn hộ phải lớn hơn 0 m²."
        elif "Input should be greater than or equal to 0" in msg:
            msg = "Số phòng ngủ phải lớn hơn hoặc bằng 0."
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
    )


@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    return {"status": "ready", "model_loaded": False}


@app.post(
    "/predict", response_model=PredictionResponse, status_code=status.HTTP_200_OK
)
async def predict_endpoint(payload: PredictionRequest):
    price_vnd = payload.area_m2 * 50_000_000
    price_per_m2 = 50_000_000.0

    warnings = []
    if payload.area_m2 > 300:
        warnings.append(
            "Diện tích lớn hơn 300 m² thuộc phân khúc diện tích rủi ro cao."
        )

    return PredictionResponse(
        price_vnd=price_vnd,
        price_per_m2=price_per_m2,
        model_version="v1.0.0-mock",
        warnings=warnings,
    )
