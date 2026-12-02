import modelBundle from "./model_bundle.json";

interface TreeData {
  cl: number[];
  cr: number[];
  f: number[];
  t: number[];
  v: number[];
}

interface ModelBundle {
  scaler_mean: number[];
  scaler_scale: number[];
  categories: string[];
  trees: TreeData[];
  metadata: Record<string, any>;
  metrics: Record<string, any>;
}

const bundle = modelBundle as ModelBundle;
const VALID_AREAS = new Set(bundle.categories);
const MODEL_NAME = String(bundle.metadata?.model_name ?? "RandomForest");
const MODEL_VER_RAW = String(bundle.metadata?.model_version ?? "1.1");
const MODEL_VERSION = `${MODEL_NAME}-v${MODEL_VER_RAW}`;

const CORS_HEADERS: Record<string, string> = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      ...CORS_HEADERS,
    },
  });
}

function predictWithForest(areaName: string, areaM2: number, bedrooms: number): number {
  const x = new Float64Array(2 + bundle.categories.length);
  x[0] = (areaM2 - bundle.scaler_mean[0]) / bundle.scaler_scale[0];
  x[1] = (bedrooms - bundle.scaler_mean[1]) / bundle.scaler_scale[1];
  for (let i = 0; i < bundle.categories.length; i++) {
    x[2 + i] = bundle.categories[i] === areaName ? 1.0 : 0.0;
  }

  let total = 0.0;
  const trees = bundle.trees;
  for (let tIdx = 0; tIdx < trees.length; tIdx++) {
    const tree = trees[tIdx];
    let node = 0;
    while (tree.cl[node] !== -1) {
      const featVal = Math.fround(x[tree.f[node]]);
      node = featVal <= tree.t[node] ? tree.cl[node] : tree.cr[node];
    }
    total += tree.v[node];
  }
  return Math.max(0.0, total / trees.length);
}

function handlePredict(rawBody: any): Response {
  const details: Array<{ field: string; message: string }> = [];

  if (!rawBody || typeof rawBody !== "object" || Array.isArray(rawBody)) {
    return jsonResponse(
      {
        success: false,
        error_type: "ValidationError",
        message: "Dữ liệu nhập vào không hợp lệ. Vui lòng kiểm tra lại thông tin.",
        details: [{ field: "dữ liệu", message: "Body yêu cầu phải là đối tượng JSON hợp lệ." }],
      },
      422,
    );
  }

  const areaRaw = rawBody.area_name ?? rawBody.district;
  if (areaRaw === undefined || areaRaw === null || String(areaRaw).trim() === "") {
    details.push({ field: "area_name", message: "Trường này là bắt buộc, không được bỏ trống." });
  } else if (typeof areaRaw !== "string" || !VALID_AREAS.has(areaRaw)) {
    details.push({ field: "area_name", message: "Khu vực không nằm trong danh sách hỗ trợ." });
  }

  let areaM2 = NaN;
  if (rawBody.area_m2 === undefined || rawBody.area_m2 === null || rawBody.area_m2 === "") {
    details.push({ field: "area_m2", message: "Trường này là bắt buộc, không được bỏ trống." });
  } else {
    areaM2 = typeof rawBody.area_m2 === "number" ? rawBody.area_m2 : Number(rawBody.area_m2);
    if (!Number.isFinite(areaM2)) {
      details.push({ field: "area_m2", message: "Giá trị phải là số hợp lệ." });
    } else if (areaM2 <= 0) {
      details.push({ field: "area_m2", message: "Diện tích căn hộ phải lớn hơn 0 m²." });
    } else if (areaM2 > 5000) {
      details.push({
        field: "area_m2",
        message: "Diện tích vượt quá giới hạn mô hình hỗ trợ (tối đa 5,000 m²).",
      });
    }
  }

  let bedrooms = NaN;
  if (rawBody.bedrooms === undefined || rawBody.bedrooms === null || rawBody.bedrooms === "") {
    details.push({ field: "bedrooms", message: "Trường này là bắt buộc, không được bỏ trống." });
  } else if (typeof rawBody.bedrooms === "boolean") {
    details.push({ field: "bedrooms", message: "Giá trị phải là số nguyên hợp lệ." });
  } else {
    const parsed = typeof rawBody.bedrooms === "number" ? rawBody.bedrooms : Number(rawBody.bedrooms);
    if (!Number.isFinite(parsed) || !Number.isInteger(parsed)) {
      details.push({ field: "bedrooms", message: "Giá trị phải là số nguyên hợp lệ." });
    } else if (parsed < 0) {
      details.push({ field: "bedrooms", message: "Số phòng ngủ không được là số âm." });
    } else if (parsed > 30) {
      details.push({
        field: "bedrooms",
        message: "Số phòng ngủ vượt quá giới hạn mô hình hỗ trợ (tối đa 30 phòng).",
      });
    } else {
      bedrooms = parsed;
    }
  }

  if (details.length > 0) {
    return jsonResponse(
      {
        success: false,
        error_type: "ValidationError",
        message: "Dữ liệu nhập vào không hợp lệ. Vui lòng kiểm tra lại thông tin.",
        details,
      },
      422,
    );
  }

  const priceVnd = predictWithForest(String(areaRaw), areaM2, bedrooms);
  const pricePerM2 = Math.round((priceVnd / areaM2) * 100) / 100;

  const warnings: string[] = [];
  if (areaM2 > 300) {
    warnings.push(
      "Diện tích lớn hơn 300 m² vượt ngoài phạm vi phổ biến mô hình hỗ trợ, kết quả chỉ mang tính tham khảo.",
    );
  }
  if (bedrooms > 10) {
    warnings.push(
      "Số phòng ngủ lớn hơn 10 vượt ngoài phạm vi dữ liệu huấn luyện (0–3 phòng ngủ), kết quả chỉ mang tính tham khảo.",
    );
  }

  return jsonResponse({
    price_vnd: priceVnd,
    price_per_m2: pricePerM2,
    model_version: MODEL_VERSION,
    warnings,
  });
}

export default async (req: Request): Promise<Response> => {
  if (req.method === "OPTIONS") {
    return new Response(null, { status: 200, headers: CORS_HEADERS });
  }

  try {
    const url = new URL(req.url);
    const route = url.pathname.replace(/^\/api(?=\/|$)/, "") || "/";

    if (req.method === "GET" && route === "/health") {
      return jsonResponse({
        status: "ok",
        model_loaded: true,
        model_version: MODEL_VERSION,
        error: null,
      });
    }

    if (req.method === "GET" && route === "/metadata") {
      const m = bundle.metadata;
      const ranges = m.data_ranges ?? {};
      const areaRange = ranges.area_m2 ?? { min: 25.0, max: 115.0 };
      const bedRange = ranges.bedrooms ?? { min: 0, max: 3 };
      const numFeats = m.features_numeric ?? ["area_m2", "bedrooms"];
      const catFeats = m.features_categorical ?? ["area_name"];
      return jsonResponse({
        model_name: MODEL_NAME,
        model_version: MODEL_VERSION,
        features: [...catFeats, ...numFeats],
        features_numeric: numFeats,
        features_categorical: catFeats,
        field_aliases: { area_name: ["area_name", "district"] },
        target: m.target ?? "price_vnd",
        target_unit: m.target_unit ?? "VND",
        categories: { area_name: bundle.categories },
        supported_ranges: {
          area_m2: { min: areaRange.min, max: areaRange.max, hard_min: 0.0, hard_max: 5000.0 },
          bedrooms: { min: bedRange.min, max: bedRange.max, hard_min: 0.0, hard_max: 30.0 },
        },
        row_count: m.row_count_after_basic_checks,
        train_rows: m.train_rows,
        validation_rows: m.validation_rows,
        test_rows: m.test_rows,
        data_file: m.data_file,
        created_at: m.created_at,
        note: m.note,
        source_file: "models/metadata.json",
      });
    }

    if (req.method === "GET" && (route === "/model-metrics" || route === "/model_metrics")) {
      const met = bundle.metrics;
      const m = bundle.metadata;
      return jsonResponse({
        model_name: MODEL_NAME,
        model_version: MODEL_VERSION,
        MAE_VND: met.MAE_VND,
        RMSE_VND: met.RMSE_VND,
        R2: met.R2,
        target_unit: met.target_unit ?? "VND",
        baseline_median_train_vnd: met.baseline_median_train_vnd,
        baseline: met.baseline,
        models: met.models ?? [],
        split_method: met.split_method,
        split_ratio: m.split_ratio,
        train_rows: met.train_rows,
        validation_rows: met.validation_rows,
        test_rows: met.test_rows,
        created_at: m.created_at,
        source_files: ["models/metadata.json", "reports/model_metrics.json", "reports/metrics.csv"],
      });
    }

    if (req.method === "POST" && route === "/predict") {
      let body: any;
      try {
        body = await req.json();
      } catch {
        return jsonResponse(
          {
            success: false,
            error_type: "ValidationError",
            message: "Dữ liệu nhập vào không hợp lệ. Vui lòng kiểm tra lại thông tin.",
            details: [{ field: "dữ liệu", message: "JSON không hợp lệ." }],
          },
          422,
        );
      }
      return handlePredict(body);
    }

    return jsonResponse(
      {
        success: false,
        error_type: "HTTPException",
        message: "Not Found",
        details: [],
      },
      404,
    );
  } catch (err) {
    console.error("Unhandled error in Netlify Function:", err);
    return jsonResponse(
      {
        success: false,
        error_type: "InternalServerError",
        message: "Đã xảy ra lỗi hệ thống nội bộ. Vui lòng thử lại sau.",
        details: [],
      },
      500,
    );
  }
};

export const config = {
  path: ["/api/*", "/health", "/metadata", "/model-metrics", "/predict"],
};
