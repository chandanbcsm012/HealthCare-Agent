"use client";

import { useRef, useState } from "react";
import type { KeyboardEvent, SyntheticEvent } from "react";

import { Button } from "@/components/ui/button";
import { ArrowUpIcon, SpinnerIcon } from "@/components/icons";

interface QuickAction {
  label: string;
  prompt: string;
}

const QUICK_ACTIONS: QuickAction[] = [
  { label: "Find a doctor", prompt: "Find a cardiologist near me available this week" },
  { label: "Book a lab test", prompt: "Book a full body checkup lab test for tomorrow morning" },
  { label: "My family", prompt: "Show upcoming appointments for my family members" },
];

/**
 * Wireframe #1 from docs/architecture/12-ux-flows.md — the chat-first landing page. The AI
 * conversation service doesn't exist yet (later milestone), so submit is intentionally
 * non-functional: it simulates the request lifecycle (disabled input, spinner-in-button) purely
 * to demonstrate the interaction's loading/disabled states, per this task's scope.
 */
export function ChatLanding() {
  const [message, setMessage] = useState("");
  const [status, setStatus] = useState<"idle" | "submitting">("idle");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const canSubmit = message.trim().length > 0 && status === "idle";

  function handleSubmit(event: SyntheticEvent) {
    event.preventDefault();
    if (!canSubmit) return;

    setStatus("submitting");
    // Milestone 0: no backend chat endpoint to call yet (see docs/milestones/roadmap.md). This
    // timeout only exists to make the submitting/disabled state visible and self-resetting.
    window.setTimeout(() => {
      setStatus("idle");
    }, 1200);
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSubmit(event);
    }
  }

  function applyQuickAction(prompt: string) {
    setMessage(prompt);
    textareaRef.current?.focus();
  }

  return (
    <section className="mx-auto flex min-h-[calc(100vh-4rem)] w-full max-w-3xl flex-col items-center justify-center gap-8 px-4 py-16 sm:px-6">
      <h1 className="max-w-2xl text-balance text-center text-3xl font-semibold tracking-tight text-foreground sm:text-4xl">
        How can I help with your health today?
      </h1>

      <form onSubmit={handleSubmit} className="w-full">
        <div className="flex items-end gap-2 rounded-2xl border border-border bg-surface p-2 shadow-sm transition-colors focus-within:border-primary focus-within:ring-2 focus-within:ring-primary/30">
          <label htmlFor="chat-message" className="sr-only">
            Message the AI assistant
          </label>
          <textarea
            id="chat-message"
            ref={textareaRef}
            autoFocus
            rows={1}
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            onKeyDown={handleKeyDown}
            disabled={status === "submitting"}
            placeholder="Message the AI assistant..."
            className="max-h-40 min-h-12 flex-1 resize-none bg-transparent px-3 py-3 text-base leading-6 text-foreground placeholder:text-foreground-muted focus:outline-none disabled:opacity-60"
          />
          <Button
            type="submit"
            size="icon"
            variant="primary"
            disabled={!canSubmit}
            aria-label={status === "submitting" ? "Sending message" : "Send message"}
            className="mb-1 mr-1 rounded-xl"
          >
            {status === "submitting" ? (
              <SpinnerIcon className="h-4 w-4 motion-safe:animate-spin" />
            ) : (
              <ArrowUpIcon className="h-4 w-4" />
            )}
          </Button>
        </div>
      </form>

      <div className="flex flex-wrap items-center justify-center gap-2" role="group" aria-label="Quick actions">
        {QUICK_ACTIONS.map((action) => (
          <button
            key={action.label}
            type="button"
            onClick={() => applyQuickAction(action.prompt)}
            className="rounded-full border border-border bg-surface px-4 py-2 text-sm font-medium text-foreground-muted transition-colors hover:border-primary hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
            {action.label}
          </button>
        ))}
      </div>
    </section>
  );
}
