"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { PinIcon, RefreshIcon } from "@/components/icons";

interface Appointment {
  id: string;
  providerName: string;
  specialty: string;
  type: "doctor" | "lab";
  time: string;
  status: "Confirmed" | "Pending Payment";
  city: string;
}

const DEFAULT_APPOINTMENTS: Appointment[] = [
  {
    id: "default-1",
    providerName: "Dr. Rohan Mehta",
    specialty: "Pediatrics",
    type: "doctor",
    time: "Jul 28 (Tue) at 02:00 PM",
    status: "Confirmed",
    city: "Bengaluru",
  },
  {
    id: "default-2",
    providerName: "Narayana Lab Services",
    specialty: "Thyroid Profile Test",
    type: "lab",
    time: "Aug 02 (Sun) at 09:00 AM",
    status: "Pending Payment",
    city: "Bengaluru",
  },
];

export default function DashboardPage() {
  const router = useRouter();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [familyCount, setFamilyCount] = useState(3);

  // Sync auth and list states
  const syncDashboardData = () => {
    const loginStatus = localStorage.getItem("aarogya_logged_in") === "true";
    setIsLoggedIn(loginStatus);

    if (loginStatus) {
      const storedStr = sessionStorage.getItem("aarogya_appointments");
      if (storedStr) {
        setAppointments(JSON.parse(storedStr));
      } else {
        sessionStorage.setItem("aarogya_appointments", JSON.stringify(DEFAULT_APPOINTMENTS));
        setAppointments(DEFAULT_APPOINTMENTS);
      }

      const familyStr = sessionStorage.getItem("aarogya_family");
      if (familyStr) {
        setFamilyCount(JSON.parse(familyStr).length);
      }
    }
  };

  useEffect(() => {
    syncDashboardData();

    // Listen to local authentication changes
    window.addEventListener("aarogya_auth_change", syncDashboardData);
    return () => {
      window.removeEventListener("aarogya_auth_change", syncDashboardData);
    };
  }, []);

  const handleSignIn = () => {
    localStorage.setItem("aarogya_logged_in", "true");
    window.dispatchEvent(new Event("aarogya_auth_change"));
  };

  const handleCancelAppointment = (id: string) => {
    const updated = appointments.filter((app) => app.id !== id);
    setAppointments(updated);
    sessionStorage.setItem("aarogya_appointments", JSON.stringify(updated));

    // Emit notification item
    const notificationsStr = sessionStorage.getItem("aarogya_notifications");
    const notifications = notificationsStr ? JSON.parse(notificationsStr) : [];
    notifications.unshift({
      id: crypto.randomUUID(),
      title: "Appointment Cancelled",
      description: "An appointment was successfully cancelled.",
      created_at: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      read: false
    });
    sessionStorage.setItem("aarogya_notifications", JSON.stringify(notifications));
  };

  if (!isLoggedIn) {
    return (
      <section className="mx-auto max-w-md px-4 py-20 text-center">
        <Card className="border border-border p-6 shadow-sm">
          <CardHeader className="pb-4">
            <CardTitle className="text-xl">Authentication Required</CardTitle>
            <CardDescription>
              Please sign in to access your personal dashboard, appointments, and family profile.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button variant="primary" onClick={handleSignIn} className="w-full">
              Sign In Now
            </Button>
          </CardContent>
        </Card>
      </section>
    );
  }

  const activeBookingsCount = appointments.length;
  const nextAppointment = appointments[0] || null;

  return (
    <section className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
      <header className="mb-8 flex flex-col gap-2">
        <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
          Welcome back, Chandan
        </h1>
        <p className="text-sm text-foreground-muted">
          Your personal health timeline, upcoming appointments, and family metrics.
        </p>
      </header>

      {/* Stripe-style KPI cards grid */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3 mb-10">
        <Card className="bg-surface shadow-sm">
          <CardHeader className="pb-2">
            <CardDescription className="text-xs uppercase font-bold tracking-wider">
              Next Appointment
            </CardDescription>
            <CardTitle className="text-base truncate mt-1">
              {nextAppointment ? nextAppointment.providerName : "None Scheduled"}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-primary font-medium truncate">
              {nextAppointment ? nextAppointment.time : "Book a doctor or lab test to get started"}
            </p>
          </CardContent>
        </Card>

        <Card className="bg-surface shadow-sm">
          <CardHeader className="pb-2">
            <CardDescription className="text-xs uppercase font-bold tracking-wider">
              Active Bookings
            </CardDescription>
            <CardTitle className="text-3xl font-extrabold mt-1 text-foreground">
              {activeBookingsCount}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-xs text-foreground-muted">
              Scheduled doctor visits or clinical lab checkups.
            </p>
          </CardContent>
        </Card>

        <Card className="bg-surface shadow-sm">
          <CardHeader className="pb-2">
            <CardDescription className="text-xs uppercase font-bold tracking-wider">
              Family Members
            </CardDescription>
            <CardTitle className="text-3xl font-extrabold mt-1 text-foreground">
              {familyCount}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-xs text-foreground-muted">
              Relations registered in your account for direct booking.
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Main timeline of appointments */}
      <div className="space-y-6">
        <div>
          <h2 className="text-xl font-bold text-foreground">Upcoming Appointments</h2>
          <p className="text-sm text-foreground-muted">Review and manage your scheduled healthcare slots</p>
        </div>

        {appointments.length === 0 ? (
          <div className="flex flex-col items-center gap-4 rounded-xl border border-dashed border-border p-12 text-center bg-surface/50">
            <p className="font-semibold text-foreground text-base">No scheduled appointments</p>
            <p className="max-w-sm text-sm text-foreground-muted">
              You do not have any upcoming appointments. Use the assistant chatbot or search list to book.
            </p>
            <div className="flex gap-3">
              <Link href="/">
                <Button variant="primary" size="sm">Ask Assistant</Button>
              </Link>
              <Link href="/doctors">
                <Button variant="outline" size="sm">Search Doctors</Button>
              </Link>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4">
            {appointments.map((app) => (
              <Card key={app.id} className="border border-border bg-surface hover:shadow-md transition-shadow">
                <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center p-5 gap-4">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <h3 className="text-base font-semibold text-foreground">
                        {app.providerName}
                      </h3>
                      <span
                        className={`inline-block px-2 py-0.5 text-xs font-semibold rounded-full ${
                          app.status === "Confirmed"
                            ? "bg-success/15 text-success"
                            : "bg-warning/15 text-warning"
                        }`}
                      >
                        {app.status}
                      </span>
                    </div>
                    <p className="text-sm text-primary font-medium">{app.specialty} · <span className="capitalize">{app.type} visit</span></p>
                    <div className="flex items-center gap-4 text-xs text-foreground-muted">
                      <span>{app.time}</span>
                      <span className="flex items-center gap-1">
                        <PinIcon className="h-3.5 w-3.5" />
                        {app.city}
                      </span>
                    </div>
                  </div>
                  <div className="flex gap-2 w-full sm:w-auto">
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      className="flex-1 sm:flex-none text-xs flex items-center gap-1"
                      onClick={() => router.push(app.type === "doctor" ? "/doctors" : "/labs")}
                    >
                      <RefreshIcon className="h-3.5 w-3.5" /> Reschedule
                    </Button>
                    <Button
                      type="button"
                      variant="secondary"
                      size="sm"
                      className="flex-1 sm:flex-none text-xs border border-danger/10 hover:bg-danger/5 hover:text-danger"
                      onClick={() => handleCancelAppointment(app.id)}
                    >
                      Cancel
                    </Button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
