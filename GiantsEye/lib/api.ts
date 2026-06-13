// =============================================================================
// pcmEngine API client
// =============================================================================
//
// All calls go through the Next.js rewrite proxy (/api/v1/* → pcmEngine).
// This avoids CORS issues during development.

import type {
  BuildRequest,
  BuildResponse,
  ExportRequest,
  FilterOptionsResponse,
  HealthResponse,
  ParameterRangesResponse,
  ParseWorkbookResponse,
  PreviewRequest,
  PreviewResponse,
  WorkbookInspection,
} from "./types";

const API_BASE = "/api/v1";

class ApiError extends Error {
  status: number;
  detail: string;

  constructor(status: number, detail: string) {
    super(`API error ${status}: ${detail}`);
    this.status = status;
    this.detail = detail;
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      // ignore parse errors
    }
    throw new ApiError(res.status, detail);
  }
  return res.json() as Promise<T>;
}

// --- Health ---

export async function checkHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/health`);
  return handleResponse<HealthResponse>(res);
}

// --- Workbook ---

export async function inspectWorkbook(
  file: File
): Promise<WorkbookInspection> {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch(`${API_BASE}/workbooks/inspect`, {
    method: "POST",
    body: form,
  });
  return handleResponse<WorkbookInspection>(res);
}

export async function parseWorkbook(
  file: File
): Promise<ParseWorkbookResponse> {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch(`${API_BASE}/workbooks/parse`, {
    method: "POST",
    body: form,
  });
  return handleResponse<ParseWorkbookResponse>(res);
}

// --- Portfolios ---

export async function previewPortfolio(
  req: PreviewRequest
): Promise<PreviewResponse> {
  const res = await fetch(`${API_BASE}/portfolios/preview`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  return handleResponse<PreviewResponse>(res);
}

export async function buildPortfolio(
  req: BuildRequest
): Promise<BuildResponse> {
  const res = await fetch(`${API_BASE}/portfolios/build`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  return handleResponse<BuildResponse>(res);
}

export async function exportPortfolio(req: ExportRequest): Promise<Blob> {
  const res = await fetch(`${API_BASE}/portfolios/export`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      // ignore
    }
    throw new ApiError(res.status, detail);
  }

  return res.blob();
}

// --- V2 Filter metadata ---

export async function fetchParameterRanges(
  workbookId: string
): Promise<ParameterRangesResponse> {
  const res = await fetch(
    `${API_BASE}/workbooks/${encodeURIComponent(workbookId)}/parameter-ranges`
  );
  return handleResponse<ParameterRangesResponse>(res);
}

export async function fetchFilterOptions(
  workbookId: string,
  fieldId: string,
  search?: string,
  page?: number
): Promise<FilterOptionsResponse> {
  const params = new URLSearchParams();
  if (search) params.set("search", search);
  if (page !== undefined) params.set("page", String(page));
  const qs = params.toString() ? `?${params}` : "";
  const res = await fetch(
    `${API_BASE}/workbooks/${encodeURIComponent(workbookId)}/filter-options/${encodeURIComponent(fieldId)}${qs}`
  );
  return handleResponse<FilterOptionsResponse>(res);
}

// --- Utility ---

export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

export { ApiError };
