/**
 * Milestone-0 stopgap type.
 *
 * Per CONTRIBUTING.md / docs/architecture/05-api-conventions.md, response types should come from
 * `@healthcare/shared-ts/types` (generated from each service's OpenAPI spec via
 * `pnpm generate:types` / `make generate-types`) — never hand-declared. As of this milestone,
 * `shared/shared-ts/src/types/generated/` only contains a `.gitkeep` (no service has published a
 * spec yet), so there is nothing to generate from.
 *
 * This mirrors doctor-service's `DoctorOut` response schema
 * (services/doctor-service/src/doctor_service/api/v1/schemas.py) by hand as a temporary measure.
 * Delete this file and switch `src/hooks/use-doctors.ts` to the generated type the first time
 * `make generate-types` produces one — do not let this drift silently.
 */
export interface Doctor {
  id: string;
  name: string;
  specialty: string;
  gender: string;
  city: string;
  rating: number;
}
