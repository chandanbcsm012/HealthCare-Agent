"use client";

import { useQuery } from "@tanstack/react-query";
import type { Page } from "@healthcare/shared-ts";

import { apiClient } from "@/lib/api-client";
import type { Doctor } from "@/types/doctor";

export interface UseDoctorsParams {
  page?: number;
  size?: number;
  specialty?: string;
  city?: string;
}

/**
 * React Query hook for the one real end-to-end data flow in this milestone: doctor-service's
 * paginated list endpoint, called through the Traefik gateway. Query state (loading/error/empty/
 * success) is derived from this in `src/app/doctors/page.tsx` per the per-screen state contract
 * in docs/architecture/07-frontend-architecture.md.
 */
export function useDoctors(params: UseDoctorsParams = {}) {
  return useQuery({
    queryKey: ["doctors", "list", params],
    queryFn: ({ signal }) =>
      apiClient.get<Page<Doctor>>("/doctor/api/v1/doctors", {
        signal,
        query: {
          page: params.page,
          size: params.size,
          specialty: params.specialty,
          city: params.city,
        },
      }),
  });
}
