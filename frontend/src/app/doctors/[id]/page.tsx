"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { StarIcon, PinIcon, SpinnerIcon } from "@/components/icons";
import { useDoctors } from "@/hooks/use-doctors";

const TIME_SLOTS = ["10:00 AM", "11:30 AM", "02:00 PM", "03:30 PM", "05:00 PM"];

interface Appointment {
  id: string;
  providerName: string;
  specialty: string;
  type: "doctor" | "lab";
  time: string;
  status: "Confirmed" | "Pending Payment";
  city: string;
}

export default function DoctorProfilePage() {
  const { id } = useParams();
  const router = useRouter();
  const { data: doctorsData, isLoading } = useDoctors({ page: 1, size: 50 });
  
  const [selectedDay, setSelectedDay] = useState<number>(0); // 0 to 4 (Monday to Friday)
  const [selectedTime, setSelectedTime] = useState<string | null>(null);
  const [isBooking, setIsBooking] = useState(false);
  const [success, setSuccess] = useState(false);

  // Generate next 5 weekdays
  const days: { dateLabel: string; dayName: string; isoDate: string }[] = [];
  const current = new Date();
  while (days.length < 5) {
    current.setDate(current.getDate() + 1);
    const dayOfWeek = current.getDay();
    if (dayOfWeek !== 0 && dayOfWeek !== 6) { // Exclude weekends
      days.push({
        dateLabel: current.toLocaleDateString("en-US", { day: "numeric", month: "short" }),
        dayName: current.toLocaleDateString("en-US", { weekday: "short" }),
        isoDate: current.toISOString().split("T")[0] || "",
      });
    }
  }

  const doctor = doctorsData?.items.find((d) => d.id === id);

  if (isLoading) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <SpinnerIcon className="h-8 w-8 animate-spin mx-auto text-primary" />
        <p className="mt-4 text-foreground-muted">Loading doctor profile...</p>
      </div>
    );
  }

  if (!doctor) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <h2 className="text-2xl font-bold">Doctor not found</h2>
        <p className="mt-2 text-foreground-muted">The requested doctor does not exist or has been removed.</p>
        <Button className="mt-6" onClick={() => router.push("/doctors")}>
          Back to list
        </Button>
      </div>
    );
  }

  const handleBooking = () => {
    if (!selectedTime) return;
    setIsBooking(true);

    const bookingDate = days[selectedDay];
    if (!bookingDate) return;
    const appointmentTime = `${bookingDate.dateLabel} (${bookingDate.dayName}) at ${selectedTime}`;

    setTimeout(() => {
      // Save appointment to sessionStorage
      const existingStr = sessionStorage.getItem("aarogya_appointments");
      const appointments: Appointment[] = existingStr ? JSON.parse(existingStr) : [];
      
      const newAppointment: Appointment = {
        id: crypto.randomUUID(),
        providerName: doctor.name,
        specialty: doctor.specialty,
        type: "doctor",
        time: appointmentTime,
        status: "Confirmed",
        city: doctor.city
      };

      appointments.unshift(newAppointment);
      sessionStorage.setItem("aarogya_appointments", JSON.stringify(appointments));

      // Trigger a notification item
      const notificationsStr = sessionStorage.getItem("aarogya_notifications");
      const notifications = notificationsStr ? JSON.parse(notificationsStr) : [];
      notifications.unshift({
        id: crypto.randomUUID(),
        title: "Appointment Confirmed",
        description: `Your appointment with ${doctor.name} on ${appointmentTime} is confirmed.`,
        created_at: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        read: false
      });
      sessionStorage.setItem("aarogya_notifications", JSON.stringify(notifications));

      setIsBooking(false);
      setSuccess(true);

      setTimeout(() => {
        router.push("/dashboard");
      }, 1500);
    }, 1200);
  };

  return (
    <section className="mx-auto max-w-3xl px-4 py-10 sm:px-6">
      {success ? (
        <div className="flex flex-col items-center justify-center text-center py-16 space-y-4">
          <div className="h-16 w-16 bg-success/20 text-success rounded-full flex items-center justify-center text-2xl font-bold">
            ✓
          </div>
          <h2 className="text-2xl font-semibold text-foreground">Appointment Confirmed!</h2>
          <p className="text-foreground-muted text-sm max-w-sm">
            Redirecting to your dashboard timeline to view details...
          </p>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Header Profile Hero */}
          <div className="flex flex-col sm:flex-row justify-between items-start gap-4 border-b border-border pb-6">
            <div>
              <h1 className="text-2xl font-bold text-foreground sm:text-3xl">{doctor.name}</h1>
              <p className="text-lg text-primary font-medium mt-1">{doctor.specialty}</p>
              <div className="flex items-center gap-4 text-sm text-foreground-muted mt-3">
                <span className="flex items-center gap-1">
                  <PinIcon className="h-4 w-4" />
                  {doctor.city}
                </span>
                <span className="flex items-center gap-1 bg-warning/10 text-warning px-2 py-0.5 rounded-full text-xs font-semibold">
                  <StarIcon className="h-3 w-3" />
                  {doctor.rating.toFixed(1)} Rating
                </span>
              </div>
            </div>
            <div className="hidden sm:block text-right">
              <span className="inline-block text-xs font-semibold px-3 py-1 bg-success/15 text-success rounded-full">
                Accepting New Patients
              </span>
            </div>
          </div>

          {/* Availability Scheduler */}
          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-semibold text-foreground">Select Appointment Slot</h3>
              <p className="text-sm text-foreground-muted">Select a date and time slot for booking</p>
            </div>

            {/* Date Selectors */}
            <div className="grid grid-cols-5 gap-2">
              {days.map((day, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => {
                    setSelectedDay(idx);
                    setSelectedTime(null);
                  }}
                  className={`flex flex-col items-center justify-center p-3 rounded-xl border text-center transition-all ${
                    selectedDay === idx
                      ? "border-primary bg-primary/10 text-primary ring-2 ring-primary/20"
                      : "border-border bg-surface hover:border-foreground-muted"
                  }`}
                >
                  <span className="text-xs text-foreground-muted uppercase font-semibold">
                    {day.dayName}
                  </span>
                  <span className="text-base font-bold text-foreground mt-1">
                    {day.dateLabel.split(" ")[0]}
                  </span>
                  <span className="text-[10px] text-foreground-muted uppercase">
                    {day.dateLabel.split(" ")[1]}
                  </span>
                </button>
              ))}
            </div>

            {/* Time Slot Selectors */}
            <div className="space-y-3">
              <p className="text-sm font-semibold text-foreground">Available Times</p>
              <div className="flex flex-wrap gap-2">
                {TIME_SLOTS.map((time, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => setSelectedTime(time)}
                    className={`px-4 py-2 text-sm font-medium rounded-lg border transition-all ${
                      selectedTime === time
                        ? "border-primary bg-primary text-primary-foreground"
                        : "border-border bg-surface hover:border-foreground-muted text-foreground-muted"
                    }`}
                  >
                    {time}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Confirm Footer Card */}
          <Card className="border border-border bg-surface/50 shadow-sm mt-8">
            <CardHeader className="pb-3">
              <CardTitle className="text-base font-semibold">Booking Summary</CardTitle>
              <CardDescription>
                Review your appointment details before confirming
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-2 text-sm text-foreground">
              <div className="flex justify-between">
                <span className="text-foreground-muted">Doctor:</span>
                <span className="font-semibold">{doctor.name}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-foreground-muted">Specialty:</span>
                <span>{doctor.specialty}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-foreground-muted">Date:</span>
                <span>{days[selectedDay]?.dateLabel} ({days[selectedDay]?.dayName})</span>
              </div>
              <div className="flex justify-between">
                <span className="text-foreground-muted">Time:</span>
                <span className="font-semibold text-primary">
                  {selectedTime || "Please select a time slot"}
                </span>
              </div>
            </CardContent>
            <CardFooter className="pt-2">
              <Button
                type="button"
                variant="primary"
                disabled={!selectedTime || isBooking}
                onClick={handleBooking}
                className="w-full flex items-center justify-center gap-2"
              >
                {isBooking ? (
                  <>
                    <SpinnerIcon className="h-4 w-4 animate-spin" />
                    Confirming Slot...
                  </>
                ) : (
                  "Book Appointment"
                )}
              </Button>
            </CardFooter>
          </Card>
        </div>
      )}
    </section>
  );
}
