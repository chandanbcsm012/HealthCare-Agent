import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { PinIcon, StarIcon } from "@/components/icons";
import type { Doctor } from "@/types/doctor";

export function DoctorCard({ doctor }: { doctor: Doctor }) {
  return (
    <Card className="flex h-full flex-col">
      <CardHeader>
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <CardTitle className="truncate">{doctor.name}</CardTitle>
            <CardDescription className="truncate">{doctor.specialty}</CardDescription>
          </div>
          <span
            className="inline-flex shrink-0 items-center gap-1 rounded-full bg-warning/15 px-2 py-1 text-xs font-medium text-warning"
            aria-label={`Rated ${doctor.rating.toFixed(1)} out of 5`}
          >
            <StarIcon className="h-3.5 w-3.5" aria-hidden="true" />
            {doctor.rating.toFixed(1)}
          </span>
        </div>
      </CardHeader>
      <CardContent className="mt-auto flex items-center gap-1.5 text-sm text-foreground-muted">
        <PinIcon className="h-4 w-4 shrink-0" aria-hidden="true" />
        <span className="truncate">{doctor.city}</span>
      </CardContent>
    </Card>
  );
}
