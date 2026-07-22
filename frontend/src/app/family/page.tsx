"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

interface FamilyMember {
  id: string;
  name: string;
  relation: string;
  age: number;
}

const DEFAULT_FAMILY: FamilyMember[] = [
  { id: "f-1", name: "Asha Kumar", relation: "Spouse", age: 34 },
  { id: "f-2", name: "Ramesh Kumar", relation: "Father", age: 65 },
  { id: "f-3", name: "Kavya Kumar", relation: "Child", age: 8 },
];

export default function FamilyPage() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [family, setFamily] = useState<FamilyMember[]>([]);
  
  // Form State
  const [name, setName] = useState("");
  const [relation, setRelation] = useState("Spouse");
  const [age, setAge] = useState("");
  const [formError, setFormError] = useState<string | null>(null);

  const syncFamilyData = () => {
    const loginStatus = localStorage.getItem("aarogya_logged_in") === "true";
    setIsLoggedIn(loginStatus);

    if (loginStatus) {
      const storedStr = sessionStorage.getItem("aarogya_family");
      if (storedStr) {
        setFamily(JSON.parse(storedStr));
      } else {
        sessionStorage.setItem("aarogya_family", JSON.stringify(DEFAULT_FAMILY));
        setFamily(DEFAULT_FAMILY);
      }
    }
  };

  useEffect(() => {
    syncFamilyData();

    window.addEventListener("aarogya_auth_change", syncFamilyData);
    return () => {
      window.removeEventListener("aarogya_auth_change", syncFamilyData);
    };
  }, []);

  const handleSignIn = () => {
    localStorage.setItem("aarogya_logged_in", "true");
    window.dispatchEvent(new Event("aarogya_auth_change"));
  };

  const handleAddMember = (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);

    // Validations
    if (name.trim().length < 2) {
      setFormError("Full name must be at least 2 characters.");
      return;
    }

    const parsedAge = parseInt(age);
    if (isNaN(parsedAge) || parsedAge < 1 || parsedAge > 120) {
      setFormError("Age must be a valid number between 1 and 120.");
      return;
    }

    const newMember: FamilyMember = {
      id: crypto.randomUUID(),
      name: name.trim(),
      relation,
      age: parsedAge,
    };

    const updatedFamily = [...family, newMember];
    setFamily(updatedFamily);
    sessionStorage.setItem("aarogya_family", JSON.stringify(updatedFamily));

    // Clear form inputs
    setName("");
    setRelation("Spouse");
    setAge("");

    // Emit notification
    const notificationsStr = sessionStorage.getItem("aarogya_notifications");
    const notifications = notificationsStr ? JSON.parse(notificationsStr) : [];
    notifications.unshift({
      id: crypto.randomUUID(),
      title: "Family Member Added",
      description: `${newMember.name} has been added as a ${newMember.relation.toLowerCase()}.`,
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
              Please sign in to access family accounts and book appointments on their behalf.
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

  return (
    <section className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
      <header className="mb-8 flex flex-col gap-2">
        <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
          Family Management
        </h1>
        <p className="text-sm text-foreground-muted">
          Register family members to easily book appointments or diagnostics tests on their behalf.
        </p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {/* Members List (Columns 1 and 2) */}
        <div className="md:col-span-2 space-y-6">
          <h2 className="text-lg font-bold text-foreground">Registered Family Members</h2>

          <div className="grid grid-cols-1 gap-4">
            {family.map((member) => (
              <Card key={member.id} className="border border-border bg-surface">
                <div className="flex justify-between items-center p-5">
                  <div className="space-y-1">
                    <h3 className="text-base font-semibold text-foreground">
                      {member.name}
                    </h3>
                    <div className="flex gap-4 text-sm text-foreground-muted">
                      <span>Relation: <span className="font-semibold text-primary">{member.relation}</span></span>
                      <span>Age: {member.age} yrs</span>
                    </div>
                  </div>
                  <div>
                    <Link href="/doctors">
                      <Button variant="outline" size="sm" className="text-xs">
                        Book for them
                      </Button>
                    </Link>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </div>

        {/* Add Member Form (Column 3) */}
        <div>
          <Card className="border border-border bg-surface-raised shadow-sm">
            <CardHeader>
              <CardTitle className="text-base font-semibold">Add Family Member</CardTitle>
              <CardDescription>
                Register a new household relation.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleAddMember} className="space-y-4">
                {formError && (
                  <div className="p-3 text-xs bg-danger/10 text-danger rounded-lg border border-danger/20 font-medium">
                    {formError}
                  </div>
                )}

                <div className="space-y-1.5">
                  <label htmlFor="member-name" className="text-xs font-semibold text-foreground-muted uppercase">
                    Full Name
                  </label>
                  <input
                    id="member-name"
                    type="text"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Enter name"
                    required
                    className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground placeholder:text-foreground-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                  />
                </div>

                <div className="space-y-1.5">
                  <label htmlFor="member-relation" className="text-xs font-semibold text-foreground-muted uppercase">
                    Relationship
                  </label>
                  <select
                    id="member-relation"
                    value={relation}
                    onChange={(e) => setRelation(e.target.value)}
                    className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                  >
                    <option value="Spouse">Spouse</option>
                    <option value="Father">Father</option>
                    <option value="Mother">Mother</option>
                    <option value="Child">Child</option>
                    <option value="Sibling">Sibling</option>
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label htmlFor="member-age" className="text-xs font-semibold text-foreground-muted uppercase">
                    Age (Years)
                  </label>
                  <input
                    id="member-age"
                    type="number"
                    value={age}
                    onChange={(e) => setAge(e.target.value)}
                    placeholder="Enter age"
                    required
                    className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-foreground placeholder:text-foreground-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                  />
                </div>

                <Button type="submit" variant="primary" className="w-full text-sm mt-2">
                  Add Member
                </Button>
              </form>
            </CardContent>
          </Card>
        </div>
      </div>
    </section>
  );
}
