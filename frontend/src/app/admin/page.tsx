"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { SpinnerIcon } from "@/components/icons";

export default function AdminOnboardingPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [success, setSuccess] = useState(false);

  // Form Fields State
  const [name, setName] = useState("");
  const [type, setType] = useState("Doctor");
  const [city, setCity] = useState("");
  const [fee, setFee] = useState("");
  const [hours, setHours] = useState("09:00 AM - 05:00 PM");
  const [email, setEmail] = useState("");
  const [license, setLicense] = useState("");
  const [error, setError] = useState<string | null>(null);

  const handleNextStep = () => {
    setError(null);
    if (step === 1) {
      if (!name.trim() || !city.trim()) {
        setError("Please enter the entity name and operating city.");
        return;
      }
      setStep(2);
    } else if (step === 2) {
      const parsedFee = parseFloat(fee);
      if (isNaN(parsedFee) || parsedFee <= 0) {
        setError("Please enter a valid pricing/consultation fee greater than 0.");
        return;
      }
      if (!email.trim() || !email.includes("@")) {
        setError("Please enter a valid contact email address.");
        return;
      }
      setStep(3);
    }
  };

  const handlePrevStep = () => {
    setError(null);
    setStep((prev) => Math.max(1, prev - 1));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (!license.trim()) {
      setError("Please enter your official practicing or clinical license registration ID.");
      return;
    }

    setIsSubmitting(true);
    setTimeout(() => {
      setIsSubmitting(false);
      setSuccess(true);
    }, 1800);
  };

  return (
    <section className="mx-auto max-w-2xl px-4 py-10 sm:px-6">
      {success ? (
        <div className="flex flex-col items-center justify-center text-center py-16 space-y-4">
          <div className="h-16 w-16 bg-success/20 text-success rounded-full flex items-center justify-center text-2xl font-bold font-sans">
            ✓
          </div>
          <h2 className="text-2xl font-semibold text-foreground">Onboarding Complete</h2>
          <p className="text-foreground-muted text-sm max-w-md">
            Your healthcare profile for <span className="font-bold text-foreground">{name}</span> ({type}) has been submitted for verification. We will contact you at {email} within 48 hours.
          </p>
          <Button className="mt-4" onClick={() => router.push("/")}>
            Return to Homepage
          </Button>
        </div>
      ) : (
        <div className="space-y-6">
          <header className="mb-6 flex flex-col gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
              Partner Onboarding Portal
            </h1>
            <p className="text-sm text-foreground-muted">
              Onboard your clinic, medical practice, or clinical lab facility to the Aarogya platform.
            </p>
          </header>

          {/* Stepper Progress Bar */}
          <div className="flex items-center gap-4 mb-8">
            <div className="flex items-center gap-2 flex-1">
              <span className={`h-8 w-8 rounded-full flex items-center justify-center text-xs font-bold ${
                step >= 1 ? "bg-primary text-primary-foreground" : "bg-surface text-foreground-muted border border-border"
              }`}>1</span>
              <span className="text-xs font-semibold text-foreground-muted hidden sm:inline">Entity Details</span>
            </div>
            <div className="h-px bg-border flex-1" />
            <div className="flex items-center gap-2 flex-1">
              <span className={`h-8 w-8 rounded-full flex items-center justify-center text-xs font-bold ${
                step >= 2 ? "bg-primary text-primary-foreground" : "bg-surface text-foreground-muted border border-border"
              }`}>2</span>
              <span className="text-xs font-semibold text-foreground-muted hidden sm:inline">Pricing & Hours</span>
            </div>
            <div className="h-px bg-border flex-1" />
            <div className="flex items-center gap-2 flex-1">
              <span className={`h-8 w-8 rounded-full flex items-center justify-center text-xs font-bold ${
                step >= 3 ? "bg-primary text-primary-foreground" : "bg-surface text-foreground-muted border border-border"
              }`}>3</span>
              <span className="text-xs font-semibold text-foreground-muted hidden sm:inline">Review & License</span>
            </div>
          </div>

          <Card className="border border-border bg-surface shadow-sm">
            <CardHeader>
              <CardTitle className="text-base font-semibold">
                {step === 1 && "Step 1: Clinical Entity Details"}
                {step === 2 && "Step 2: Service Details & Pricing"}
                {step === 3 && "Step 3: Document Verification & Review"}
              </CardTitle>
              <CardDescription>
                {step === 1 && "Specify your official registered organization name and category."}
                {step === 2 && "Define consultation fee rates and primary support email."}
                {step === 3 && "Upload your medical credentials and submit."}
              </CardDescription>
            </CardHeader>
            <CardContent>
              {error && (
                <div className="p-3 text-xs bg-danger/10 text-danger rounded-lg border border-danger/20 font-medium mb-4">
                  {error}
                </div>
              )}

              {step === 1 && (
                <div className="space-y-4">
                  <div className="space-y-1.5">
                    <label htmlFor="admin-name" className="text-xs font-semibold text-foreground-muted uppercase">
                      Entity Name
                    </label>
                    <input
                      id="admin-name"
                      type="text"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      placeholder="e.g. Dr. Aditi Sharma, Narayana Health"
                      required
                      className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label htmlFor="admin-type" className="text-xs font-semibold text-foreground-muted uppercase">
                      Entity Type
                    </label>
                    <select
                      id="admin-type"
                      value={type}
                      onChange={(e) => setType(e.target.value)}
                      className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                    >
                      <option value="Doctor">Doctor / Clinical Practice</option>
                      <option value="Hospital">Hospital Facility</option>
                      <option value="Laboratory">Diagnostics Lab Center</option>
                    </select>
                  </div>

                  <div className="space-y-1.5">
                    <label htmlFor="admin-city" className="text-xs font-semibold text-foreground-muted uppercase">
                      Operating City
                    </label>
                    <input
                      id="admin-city"
                      type="text"
                      value={city}
                      onChange={(e) => setCity(e.target.value)}
                      placeholder="e.g. Bengaluru, Delhi"
                      required
                      className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                    />
                  </div>
                </div>
              )}

              {step === 2 && (
                <div className="space-y-4">
                  <div className="space-y-1.5">
                    <label htmlFor="admin-fee" className="text-xs font-semibold text-foreground-muted uppercase">
                      Pricing / Consultation Fee (INR)
                    </label>
                    <input
                      id="admin-fee"
                      type="number"
                      value={fee}
                      onChange={(e) => setFee(e.target.value)}
                      placeholder="e.g. 500"
                      required
                      className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label htmlFor="admin-hours" className="text-xs font-semibold text-foreground-muted uppercase">
                      Operating Hours
                    </label>
                    <input
                      id="admin-hours"
                      type="text"
                      value={hours}
                      onChange={(e) => setHours(e.target.value)}
                      placeholder="e.g. 09:00 AM - 05:00 PM"
                      required
                      className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label htmlFor="admin-email" className="text-xs font-semibold text-foreground-muted uppercase">
                      Contact Email
                    </label>
                    <input
                      id="admin-email"
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="e.g. clinic@hospital.com"
                      required
                      className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                    />
                  </div>
                </div>
              )}

              {step === 3 && (
                <div className="space-y-6">
                  {/* Summary Box */}
                  <div className="p-4 rounded-lg bg-surface-raised border border-border space-y-2 text-sm text-foreground">
                    <h4 className="text-xs font-bold text-foreground-muted uppercase mb-1">Registration Summary</h4>
                    <div className="flex justify-between">
                      <span className="text-foreground-muted">Entity:</span>
                      <span className="font-semibold">{name} ({type})</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-foreground-muted">City:</span>
                      <span>{city}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-foreground-muted">Consultation Fee:</span>
                      <span className="font-semibold text-primary">₹{fee}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-foreground-muted">Hours:</span>
                      <span>{hours}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-foreground-muted">Email:</span>
                      <span>{email}</span>
                    </div>
                  </div>

                  <div className="space-y-1.5">
                    <label htmlFor="admin-license" className="text-xs font-semibold text-foreground-muted uppercase">
                      Practice License / Registration ID
                    </label>
                    <input
                      id="admin-license"
                      type="text"
                      value={license}
                      onChange={(e) => setLicense(e.target.value)}
                      placeholder="e.g. MCI-12345, NABL-9876"
                      required
                      className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                    />
                  </div>
                </div>
              )}
            </CardContent>
            <CardFooter className="flex justify-between border-t border-border pt-5">
              {step > 1 ? (
                <Button type="button" variant="secondary" onClick={handlePrevStep}>
                  Previous
                </Button>
              ) : (
                <div /> // Spacer
              )}

              {step < 3 ? (
                <Button type="button" variant="primary" onClick={handleNextStep}>
                  Next Step
                </Button>
              ) : (
                <Button
                  type="button"
                  variant="primary"
                  disabled={isSubmitting}
                  onClick={handleSubmit}
                  className="flex items-center gap-2"
                >
                  {isSubmitting ? (
                    <>
                      <SpinnerIcon className="h-4 w-4 animate-spin" />
                      Submitting Portal...
                    </>
                  ) : (
                    "Submit Registration"
                  )}
                </Button>
              )}
            </CardFooter>
          </Card>
        </div>
      )}
    </section>
  );
}
