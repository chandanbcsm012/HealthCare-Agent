/**
 * Mirrors shared_py.errors.ErrorEnvelope (see shared/shared-py) — keep these in sync manually
 * until the OpenAPI-generated types cover error responses too.
 */
export interface ErrorDetail {
  code: string;
  message: string;
  details?: Record<string, unknown> | null;
  trace_id: string;
}

export interface ErrorEnvelope {
  error: ErrorDetail;
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: Record<string, unknown> | null;
  readonly traceId: string | null;

  constructor(status: number, envelope: ErrorEnvelope | null, fallbackMessage: string) {
    super(envelope?.error.message ?? fallbackMessage);
    this.name = "ApiError";
    this.status = status;
    this.code = envelope?.error.code ?? "UNKNOWN_ERROR";
    this.details = envelope?.error.details ?? null;
    this.traceId = envelope?.error.trace_id ?? null;
  }
}

export function isErrorEnvelope(value: unknown): value is ErrorEnvelope {
  if (typeof value !== "object" || value === null || !("error" in value)) return false;
  const err = (value as { error?: unknown }).error;
  return (
    typeof err === "object" &&
    err !== null &&
    "code" in err &&
    "message" in err &&
    "trace_id" in err
  );
}
