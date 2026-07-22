import { ApiError, isErrorEnvelope } from "./errors";

const REQUEST_ID_HEADER = "X-Request-Id";
const IDEMPOTENT_METHODS = new Set(["GET", "HEAD", "OPTIONS"]);
const RETRYABLE_STATUS = new Set([502, 503, 504]);

export interface ApiClientOptions {
  baseUrl: string;
  /** Called per-request; return null/undefined to send no Authorization header. */
  getAuthToken?: () => string | null | undefined | Promise<string | null | undefined>;
  /** Called when a request comes back 401, e.g. to redirect to login. */
  onUnauthorized?: () => void;
  maxRetries?: number;
  retryBaseDelayMs?: number;
  fetchImpl?: typeof fetch;
}

export interface RequestOptions {
  query?: Record<string, string | number | boolean | undefined>;
  signal?: AbortSignal;
  headers?: Record<string, string>;
}

function buildUrl(baseUrl: string, path: string, query?: RequestOptions["query"]): string {
  const url = new URL(path.replace(/^\//, ""), baseUrl.endsWith("/") ? baseUrl : `${baseUrl}/`);
  if (query) {
    for (const [key, value] of Object.entries(query)) {
      if (value !== undefined) url.searchParams.set(key, String(value));
    }
  }
  return url.toString();
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export class ApiClient {
  private readonly options: Required<
    Pick<ApiClientOptions, "baseUrl" | "maxRetries" | "retryBaseDelayMs">
  > &
    ApiClientOptions;

  constructor(options: ApiClientOptions) {
    this.options = {
      maxRetries: 2,
      retryBaseDelayMs: 250,
      fetchImpl: globalThis.fetch?.bind(globalThis),
      ...options,
    };
  }

  get<T>(path: string, options?: RequestOptions): Promise<T> {
    return this.request<T>("GET", path, undefined, options);
  }

  post<T>(path: string, body?: unknown, options?: RequestOptions): Promise<T> {
    return this.request<T>("POST", path, body, options);
  }

  put<T>(path: string, body?: unknown, options?: RequestOptions): Promise<T> {
    return this.request<T>("PUT", path, body, options);
  }

  patch<T>(path: string, body?: unknown, options?: RequestOptions): Promise<T> {
    return this.request<T>("PATCH", path, body, options);
  }

  delete<T>(path: string, options?: RequestOptions): Promise<T> {
    return this.request<T>("DELETE", path, undefined, options);
  }

  private async request<T>(
    method: string,
    path: string,
    body: unknown,
    requestOptions?: RequestOptions,
  ): Promise<T> {
    const url = buildUrl(this.options.baseUrl, path, requestOptions?.query);
    const correlationId =
      globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random().toString(16).slice(2)}`;

    const headers: Record<string, string> = {
      Accept: "application/json",
      [REQUEST_ID_HEADER]: correlationId,
      ...requestOptions?.headers,
    };
    if (body !== undefined) headers["Content-Type"] = "application/json";

    const token = await this.options.getAuthToken?.();
    if (token) headers.Authorization = `Bearer ${token}`;

    const canRetry = IDEMPOTENT_METHODS.has(method);
    let attempt = 0;

    for (;;) {
      let response: Response;
      try {
        response = await this.options.fetchImpl!(url, {
          method,
          headers,
          body: body !== undefined ? JSON.stringify(body) : undefined,
          signal: requestOptions?.signal,
        });
      } catch (networkError) {
        if (canRetry && attempt < this.options.maxRetries) {
          await sleep(this.options.retryBaseDelayMs * 2 ** attempt);
          attempt += 1;
          continue;
        }
        throw new ApiError(0, null, (networkError as Error).message || "Network request failed");
      }

      if (!response.ok) {
        if (response.status === 401) this.options.onUnauthorized?.();

        if (canRetry && RETRYABLE_STATUS.has(response.status) && attempt < this.options.maxRetries) {
          await sleep(this.options.retryBaseDelayMs * 2 ** attempt);
          attempt += 1;
          continue;
        }

        const payload = await safeParseJson(response);
        throw new ApiError(
          response.status,
          isErrorEnvelope(payload) ? payload : null,
          `Request failed with status ${response.status}`,
        );
      }

      if (response.status === 204) return undefined as T;
      return (await response.json()) as T;
    }
  }
}

async function safeParseJson(response: Response): Promise<unknown> {
  try {
    return await response.json();
  } catch {
    return null;
  }
}

export function createApiClient(options: ApiClientOptions): ApiClient {
  return new ApiClient(options);
}
