/** Mirrors shared_py.pagination — keep in sync with each service's routers. */
export interface PageParams {
  page?: number;
  size?: number;
  sort?: string;
}

export interface Page<T> {
  items: T[];
  page: number;
  size: number;
  total: number;
  total_pages: number;
}

export function pageParamsToSearchParams(params: PageParams): URLSearchParams {
  const search = new URLSearchParams();
  if (params.page !== undefined) search.set("page", String(params.page));
  if (params.size !== undefined) search.set("size", String(params.size));
  if (params.sort) search.set("sort", params.sort);
  return search;
}
