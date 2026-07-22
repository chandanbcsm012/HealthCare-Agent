"use client";

import { useQuery } from "@tanstack/react-query";
import type { Page } from "@healthcare/shared-ts";

import { apiClient } from "@/lib/api-client";

export interface LabCenter {
  id: string;
  name: string;
  city: string;
  home_collection_available: boolean;
}

export interface UseLabsParams {
  page?: number;
  size?: number;
  city?: string;
}

export function useLabs(params: UseLabsParams = {}) {
  return useQuery({
    queryKey: ["labs", "list", params],
    queryFn: ({ signal }) =>
      apiClient.get<Page<LabCenter>>("/lab/api/v1/labs", {
        signal,
        query: {
          page: params.page,
          size: params.size,
          city: params.city,
        },
      }),
  });
}
