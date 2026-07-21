import { describe, expect, it, vi } from "vitest";

import { ApiError, createApiClient } from "../src/api-client";

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("ApiClient", () => {
  it("attaches a correlation id and auth token header", async () => {
    const fetchImpl = vi.fn().mockResolvedValue(jsonResponse(200, { id: "doc-1" }));
    const client = createApiClient({
      baseUrl: "http://localhost:8000",
      getAuthToken: () => "test-token",
      fetchImpl,
    });

    const result = await client.get<{ id: string }>("/api/v1/doctors/doc-1");

    expect(result).toEqual({ id: "doc-1" });
    const [, init] = fetchImpl.mock.calls[0] as [string, RequestInit & { headers: Record<string, string> }];
    expect(init.headers["Authorization"]).toBe("Bearer test-token");
    expect(init.headers["X-Request-Id"]).toBeTruthy();
  });

  it("builds query params from the query option", async () => {
    const fetchImpl = vi.fn().mockResolvedValue(jsonResponse(200, { items: [] }));
    const client = createApiClient({ baseUrl: "http://localhost:8000", fetchImpl });

    await client.get("/api/v1/doctors", { query: { page: 2, size: 10 } });

    const [url] = fetchImpl.mock.calls[0] as [string];
    expect(url).toBe("http://localhost:8000/api/v1/doctors?page=2&size=10");
  });

  it("throws ApiError with the parsed error envelope on non-2xx responses", async () => {
    const fetchImpl = vi.fn().mockResolvedValue(
      jsonResponse(404, {
        error: { code: "NOT_FOUND", message: "Doctor not found", details: null, trace_id: "abc" },
      }),
    );
    const client = createApiClient({ baseUrl: "http://localhost:8000", fetchImpl });

    await expect(client.get("/api/v1/doctors/missing")).rejects.toMatchObject({
      status: 404,
      code: "NOT_FOUND",
      message: "Doctor not found",
    });
  });

  it("retries idempotent GET requests on 503 then succeeds", async () => {
    const fetchImpl = vi
      .fn()
      .mockResolvedValueOnce(jsonResponse(503, { error: { code: "UNAVAILABLE", message: "down", trace_id: "x" } }))
      .mockResolvedValueOnce(jsonResponse(200, { ok: true }));
    const client = createApiClient({ baseUrl: "http://localhost:8000", fetchImpl, retryBaseDelayMs: 1 });

    const result = await client.get<{ ok: boolean }>("/api/v1/health");

    expect(result).toEqual({ ok: true });
    expect(fetchImpl).toHaveBeenCalledTimes(2);
  });

  it("does not retry non-idempotent POST requests on 503", async () => {
    const fetchImpl = vi
      .fn()
      .mockResolvedValue(jsonResponse(503, { error: { code: "UNAVAILABLE", message: "down", trace_id: "x" } }));
    const client = createApiClient({ baseUrl: "http://localhost:8000", fetchImpl, retryBaseDelayMs: 1 });

    await expect(client.post("/api/v1/appointments", { doctorId: "d1" })).rejects.toBeInstanceOf(ApiError);
    expect(fetchImpl).toHaveBeenCalledTimes(1);
  });

  it("calls onUnauthorized on a 401 response", async () => {
    const onUnauthorized = vi.fn();
    const fetchImpl = vi
      .fn()
      .mockResolvedValue(jsonResponse(401, { error: { code: "UNAUTHORIZED", message: "no", trace_id: "x" } }));
    const client = createApiClient({ baseUrl: "http://localhost:8000", fetchImpl, onUnauthorized });

    await expect(client.get("/api/v1/me")).rejects.toBeInstanceOf(ApiError);
    expect(onUnauthorized).toHaveBeenCalledOnce();
  });

  it("returns undefined for 204 No Content", async () => {
    const fetchImpl = vi.fn().mockResolvedValue(new Response(null, { status: 204 }));
    const client = createApiClient({ baseUrl: "http://localhost:8000", fetchImpl });

    const result = await client.delete("/api/v1/appointments/a1");

    expect(result).toBeUndefined();
  });
});
