"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { SpinnerIcon, PinIcon } from "@/components/icons";
import { useLabs, type LabCenter } from "@/hooks/use-labs";

interface LabPackage {
  id: string;
  name: string;
  price: number;
  testsCount: number;
  tests: string[];
  description: string;
}

const PACKAGES: LabPackage[] = [
  {
    id: "pkg-1",
    name: "Full Body Health Checkup",
    price: 999,
    testsCount: 68,
    tests: ["Lipid Profile", "Liver Function Test", "Kidney Function Test", "Thyroid Profile", "Complete Blood Count", "HbA1c"],
    description: "Comprehensive profile screening covering vital body organs and basic functions.",
  },
  {
    id: "pkg-2",
    name: "Women Advanced Active Health",
    price: 1599,
    testsCount: 74,
    tests: ["Vitamin D3", "Vitamin B12", "Thyroid Profile", "Calcium & Bone Health", "Iron Deficiency Profile", "CBC & Blood Sugar"],
    description: "Customized package focusing on nutritional deficiencies, metabolic speed, and hormone markers.",
  },
  {
    id: "pkg-3",
    name: "Senior Citizen Cardiac & Diabetic Care",
    price: 1999,
    testsCount: 80,
    tests: ["HbA1c & Average Sugar", "Cardiac Risk Profile", "Lipid Profile", "Renal Screen", "CBC & ESR", "Uric Acid"],
    description: "Designed for elderly citizens to monitor blood sugar control, lipid levels, and cardiovascular vitals.",
  },
];

export default function LabsCatalogPage() {
  const router = useRouter();
  const { data: labsData, isLoading } = useLabs({ page: 1, size: 50 });
  const [selectedPkg, setSelectedPkg] = useState<LabPackage | null>(null);
  const [selectedLab, setSelectedLab] = useState<string>("");
  const [bookingTime, setBookingTime] = useState("");
  const [isBooking, setIsBooking] = useState(false);
  const [success, setSuccess] = useState(false);

  const handleBookPackage = (pkg: LabPackage) => {
    setSelectedPkg(pkg);
    // Set default lab center if any are loaded
    if (labsData?.items && labsData.items.length > 0) {
      setSelectedLab(labsData.items[0]?.id || "");
    }
    // Set default booking date/time
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    setBookingTime(`${tomorrow.toLocaleDateString("en-US", { day: "numeric", month: "short" })} at 08:30 AM`);
  };

  const handleCheckoutConfirm = (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedPkg || !selectedLab) return;
    setIsBooking(true);

    const labCenter = labsData?.items.find((l) => l.id === selectedLab);
    const labName = labCenter ? labCenter.name : "Aarogya Lab Center";

    setTimeout(() => {
      // Save appointment to sessionStorage
      const existingStr = sessionStorage.getItem("aarogya_appointments");
      const appointments = existingStr ? JSON.parse(existingStr) : [];
      
      const newAppointment = {
        id: crypto.randomUUID(),
        providerName: labName,
        specialty: selectedPkg.name,
        type: "lab",
        time: bookingTime,
        status: "Pending Payment",
        city: labCenter ? labCenter.city : "Bengaluru"
      };

      appointments.unshift(newAppointment);
      sessionStorage.setItem("aarogya_appointments", JSON.stringify(appointments));

      // Emit notification
      const notificationsStr = sessionStorage.getItem("aarogya_notifications");
      const notifications = notificationsStr ? JSON.parse(notificationsStr) : [];
      notifications.unshift({
        id: crypto.randomUUID(),
        title: "Lab Appointment Scheduled",
        description: `Your appointment for ${selectedPkg.name} at ${labName} on ${bookingTime} is scheduled (payment pending).`,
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

  if (isLoading) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-16 text-center">
        <SpinnerIcon className="h-8 w-8 animate-spin mx-auto text-primary" />
        <p className="mt-4 text-foreground-muted">Loading clinical labs catalog...</p>
      </div>
    );
  }

  const labsList: LabCenter[] = labsData?.items || [];

  return (
    <section className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      {success ? (
        <div className="flex flex-col items-center justify-center text-center py-16 space-y-4">
          <div className="h-16 w-16 bg-success/20 text-success rounded-full flex items-center justify-center text-2xl font-bold">
            ✓
          </div>
          <h2 className="text-2xl font-semibold text-foreground">Checkout Scheduled!</h2>
          <p className="text-foreground-muted text-sm max-w-sm">
            Redirecting to your dashboard timeline to complete payment details...
          </p>
        </div>
      ) : selectedPkg ? (
        /* Booking / Checkout Form Overlay/Page Mode */
        <div className="max-w-2xl mx-auto space-y-8">
          <div className="border-b border-border pb-4">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setSelectedPkg(null)}
              className="text-xs mb-3"
            >
              ← Back to Catalog
            </Button>
            <h1 className="text-2xl font-bold text-foreground">Confirm Diagnostic Checkup</h1>
            <p className="text-sm text-foreground-muted">Finalize your slot and clinical provider</p>
          </div>

          <form onSubmit={handleCheckoutConfirm} className="space-y-6">
            <Card className="border border-border bg-surface">
              <CardHeader>
                <CardTitle className="text-base font-semibold">{selectedPkg.name}</CardTitle>
                <CardDescription>₹{selectedPkg.price} · {selectedPkg.testsCount} Test Parameters</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-1.5">
                  <label htmlFor="checkout-lab" className="text-xs font-semibold text-foreground-muted uppercase">
                    Select Clinical Diagnostic Lab
                  </label>
                  <select
                    id="checkout-lab"
                    value={selectedLab}
                    onChange={(e) => setSelectedLab(e.target.value)}
                    required
                    className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                  >
                    {labsList.map((lab) => (
                      <option key={lab.id} value={lab.id}>
                        {lab.name} ({lab.city}) {lab.home_collection_available ? "· Home Collection Available" : ""}
                      </option>
                    ))}
                    {labsList.length === 0 && (
                      <option value="">No lab centers available in this region</option>
                    )}
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label htmlFor="checkout-time" className="text-xs font-semibold text-foreground-muted uppercase">
                    Preferred Collection Time
                  </label>
                  <input
                    id="checkout-time"
                    type="text"
                    value={bookingTime}
                    onChange={(e) => setBookingTime(e.target.value)}
                    placeholder="e.g. Jul 25 at 08:30 AM"
                    required
                    className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                  />
                </div>
              </CardContent>
              <CardFooter className="flex flex-col sm:flex-row gap-3 pt-2">
                <Button
                  type="submit"
                  variant="primary"
                  disabled={isBooking || !selectedLab}
                  className="w-full sm:flex-1 flex items-center justify-center gap-2"
                >
                  {isBooking ? (
                    <>
                      <SpinnerIcon className="h-4 w-4 animate-spin" />
                      Creating Checkout...
                    </>
                  ) : (
                    `Book & Pay Later (₹${selectedPkg.price})`
                  )}
                </Button>
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => setSelectedPkg(null)}
                  className="w-full sm:w-auto text-xs"
                >
                  Cancel
                </Button>
              </CardFooter>
            </Card>
          </form>
        </div>
      ) : (
        /* Packages Catalog List View */
        <div className="space-y-8">
          <header className="flex flex-col gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
              Diagnostics Lab Packages
            </h1>
            <p className="text-sm text-foreground-muted">
              Select and book comprehensive lab profiles. We integrate directly with local diagnostic centers.
            </p>
          </header>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {PACKAGES.map((pkg) => (
              <Card key={pkg.id} className="flex flex-col h-full bg-surface border border-border hover:shadow-md transition-shadow">
                <CardHeader>
                  <div className="flex justify-between items-start">
                    <CardTitle className="text-lg font-bold text-foreground truncate max-w-[80%]">
                      {pkg.name}
                    </CardTitle>
                    <span className="text-lg font-extrabold text-primary">₹{pkg.price}</span>
                  </div>
                  <CardDescription className="text-sm font-medium mt-1">
                    {pkg.testsCount} Test Markers included
                  </CardDescription>
                </CardHeader>
                <CardContent className="flex-1 space-y-4">
                  <p className="text-xs text-foreground-muted leading-relaxed">
                    {pkg.description}
                  </p>
                  <div className="space-y-1.5">
                    <span className="text-[10px] font-bold text-foreground-muted uppercase tracking-wider">
                      Key Parameters
                    </span>
                    <ul className="text-xs space-y-1 text-foreground">
                      {pkg.tests.slice(0, 4).map((t, idx) => (
                        <li key={idx} className="flex items-center gap-1.5 truncate">
                          <span className="text-primary text-[10px]">●</span> {t}
                        </li>
                      ))}
                      {pkg.tests.length > 4 && (
                        <li className="text-primary text-[10px] italic">
                          + {pkg.tests.length - 4} more parameters
                        </li>
                      )}
                    </ul>
                  </div>
                </CardContent>
                <CardFooter className="pt-0">
                  <Button
                    type="button"
                    variant="primary"
                    onClick={() => handleBookPackage(pkg)}
                    className="w-full text-xs font-semibold"
                  >
                    Select & Book Package
                  </Button>
                </CardFooter>
              </Card>
            ))}
          </div>

          {/* Connected Centers list section */}
          <div className="space-y-4 mt-12">
            <h2 className="text-lg font-bold text-foreground">Connected Diagnostic Centers</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {labsList.map((lab) => (
                <Card key={lab.id} className="border border-border bg-surface/50 p-4">
                  <div className="flex justify-between items-center">
                    <div>
                      <h3 className="text-sm font-semibold text-foreground">{lab.name}</h3>
                      <div className="flex items-center gap-1.5 text-xs text-foreground-muted mt-1">
                        <PinIcon className="h-3.5 w-3.5" />
                        <span>{lab.city}</span>
                      </div>
                    </div>
                    {lab.home_collection_available && (
                      <span className="text-[10px] font-semibold bg-success/10 text-success px-2 py-0.5 rounded-full">
                        Home Collection
                      </span>
                    )}
                  </div>
                </Card>
              ))}
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
