"use client";

import { ApiError } from "@healthcare/shared-ts";

import { Button } from "@/components/ui/button";
import { DoctorCard } from "@/components/domain/doctor-card";
import { DoctorCardSkeleton } from "@/components/domain/doctor-card-skeleton";
import { RefreshIcon } from "@/components/icons";
import { useDoctors } from "@/hooks/use-doctors";

const SKELETON_COUNT = 6;

/**
 * The one real end-to-end data flow for this milestone: a live GET to doctor-service through the
 * Traefik gateway (`/api/doctor/api/v1/doctors`, see src/lib/api-client.ts), rendered with all
 * four states the frontend architecture doc requires of every screen — loading (skeleton cards),
 * empty, error (retry wired to React Query's `refetch`), and success.
 */
export default function DoctorsPage() {
  const { data, error, isLoading, isError, isFetching, refetch } = useDoctors({ page: 1, size: 20 });

  return (
    <section className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
      <header className="mb-8 flex flex-col gap-2">
        <h1 className="text-2xl font-semibold tracking-tight text-foreground sm:text-3xl">
          Find a doctor
        </h1>
        <p className="text-sm text-foreground-muted">
          Live from doctor-service via the Traefik gateway.
        </p>
      </header>

      {isLoading ? (
        <ul
          className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3"
          aria-busy="true"
          aria-label="Loading doctors"
        >
          {Array.from({ length: SKELETON_COUNT }).map((_, index) => (
            <li key={index}>
              <DoctorCardSkeleton />
            </li>
          ))}
        </ul>
      ) : isError ? (
        <div
          role="alert"
          className="flex flex-col items-start gap-4 rounded-xl border border-danger/30 bg-danger/5 p-6"
        >
          <div>
            <p className="font-medium text-foreground">Couldn&apos;t load doctors</p>
            <p className="mt-1 text-sm text-foreground-muted">
              {error instanceof ApiError
                ? error.message
                : "Something went wrong while reaching doctor-service. Check that the local stack (Traefik + doctor-service) is running."}
            </p>
          </div>
          <Button variant="secondary" onClick={() => refetch()} disabled={isFetching}>
            <RefreshIcon className={isFetching ? "h-4 w-4 motion-safe:animate-spin" : "h-4 w-4"} />
            {isFetching ? "Retrying..." : "Retry"}
          </Button>
        </div>
      ) : !data || data.items.length === 0 ? (
        <div className="flex flex-col items-center gap-2 rounded-xl border border-dashed border-border p-12 text-center">
          <p className="font-medium text-foreground">No doctors yet</p>
          <p className="max-w-sm text-sm text-foreground-muted">
            doctor-service hasn&apos;t onboarded any doctors in this environment. Seed the local
            database (see <code className="font-mono">infra/scripts/seed-db.sh</code>) or check
            back once onboarding lands.
          </p>
        </div>
      ) : (
        <ul className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {data.items.map((doctor) => (
            <li key={doctor.id}>
              <DoctorCard doctor={doctor} />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
