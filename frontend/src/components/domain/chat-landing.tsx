"use client";

import { useEffect, useRef, useState } from "react";
import type { KeyboardEvent, SyntheticEvent } from "react";

import { Button } from "@/components/ui/button";
import { ArrowUpIcon, SpinnerIcon, RefreshIcon } from "@/components/icons";
import { apiClient } from "@/lib/api-client";

interface QuickAction {
  label: string;
  prompt: string;
}

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
}

const QUICK_ACTIONS: QuickAction[] = [
  { label: "Find a doctor", prompt: "Find a doctor with Cardiology specialty in Bengaluru" },
  { label: "Book a lab test", prompt: "Book a full body checkup lab test for tomorrow morning" },
  { label: "My family", prompt: "Show upcoming appointments for my family members" },
];

export function ChatLanding() {
  const [message, setMessage] = useState("");
  const [status, setStatus] = useState<"idle" | "submitting">("idle");
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const canSubmit = message.trim().length > 0 && status === "idle";

  useEffect(() => {
    // Check if there is an existing conversation session in sessionStorage
    const savedConvId = sessionStorage.getItem("aarogya_conv_id");
    const savedMessages = sessionStorage.getItem("aarogya_messages");
    if (savedConvId) {
      setConversationId(savedConvId);
    }
    if (savedMessages) {
      try {
        setMessages(JSON.parse(savedMessages));
      } catch (e) {
        console.error("Failed to parse saved chat messages", e);
      }
    }
  }, []);

  useEffect(() => {
    if (conversationId) {
      sessionStorage.setItem("aarogya_conv_id", conversationId);
    } else {
      sessionStorage.removeItem("aarogya_conv_id");
    }
  }, [conversationId]);

  useEffect(() => {
    if (messages.length > 0) {
      sessionStorage.setItem("aarogya_messages", JSON.stringify(messages));
    } else {
      sessionStorage.removeItem("aarogya_messages");
    }
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, status]);

  async function sendChatMessage(content: string) {
    if (!content.trim() || status === "submitting") return;

    setStatus("submitting");
    setMessage("");

    // Append user message immediately
    const userMsgId = crypto.randomUUID();
    const newUserMsg: ChatMessage = { id: userMsgId, role: "user", content };
    setMessages((prev) => [...prev, newUserMsg]);

    try {
      let activeId = conversationId;
      if (!activeId) {
        // Step 1: Create a new conversation session
        const res = await apiClient.post<{ id: string }>("/ai-conversation/api/v1/conversations", {
          user_id: "00000000-0000-0000-0000-000000000000",
        });
        activeId = res.id;
        setConversationId(activeId);
      }

      // Step 2: Post the message to the conversation
      const response = await apiClient.post<{ message: { content: string }; clarification_needed: string | null }>(
        `/ai-conversation/api/v1/conversations/${activeId}/messages`,
        { content }
      );

      const assistantMsgId = crypto.randomUUID();
      const newAssistantMsg: ChatMessage = {
        id: assistantMsgId,
        role: "assistant",
        content: response.message.content,
      };
      setMessages((prev) => [...prev, newAssistantMsg]);
    } catch (err) {
      console.error("Chat message delivery failed:", err);
      const errorMsgId = crypto.randomUUID();
      setMessages((prev) => [
        ...prev,
        {
          id: errorMsgId,
          role: "assistant",
          content: "Sorry, I am having trouble reaching the health assistant right now. Please check if your backend services are running and try again.",
        },
      ]);
    } finally {
      setStatus("idle");
    }
  }

  function handleSubmit(event: SyntheticEvent) {
    event.preventDefault();
    if (!canSubmit) return;
    sendChatMessage(message);
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSubmit(event);
    }
  }

  function handleReset() {
    setConversationId(null);
    setMessages([]);
    setMessage("");
    sessionStorage.removeItem("aarogya_conv_id");
    sessionStorage.removeItem("aarogya_messages");
  }

  const isChatActive = messages.length > 0;

  return (
    <section
      className={`mx-auto flex w-full max-w-3xl flex-col px-4 py-8 sm:px-6 ${
        isChatActive ? "h-[calc(100vh-4rem)] justify-between" : "min-h-[calc(100vh-4rem)] justify-center gap-8"
      }`}
    >
      {!isChatActive ? (
        // --- LANDING INITIAL VIEW ---
        <div className="flex flex-col items-center gap-8 py-16">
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
                onClick={() => sendChatMessage(action.prompt)}
                className="rounded-full border border-border bg-surface px-4 py-2 text-sm font-medium text-foreground-muted transition-colors hover:border-primary hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
              >
                {action.label}
              </button>
            ))}
          </div>
        </div>
      ) : (
        // --- CHAT SESSION ACTIVE VIEW ---
        <>
          {/* Header */}
          <div className="flex items-center justify-between border-b border-border pb-4">
            <div className="flex items-center gap-3">
              <div className="relative flex h-3 w-3">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-success opacity-75"></span>
                <span className="relative inline-flex h-3 w-3 rounded-full bg-success"></span>
              </div>
              <div>
                <h2 className="text-sm font-semibold text-foreground">Aarogya AI Health Assistant</h2>
                <p className="text-xs text-foreground-muted">Online</p>
              </div>
            </div>
            <Button variant="outline" size="sm" onClick={handleReset} className="text-xs flex items-center gap-1.5">
              <RefreshIcon className="h-3.5 w-3.5" />
              New Chat
            </Button>
          </div>

          {/* Messages Stream */}
          <div className="flex-1 overflow-y-auto py-6 space-y-6 pr-2 scrollbar-thin">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex w-full ${msg.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`max-w-[85%] rounded-2xl px-4 py-3 text-base shadow-sm leading-relaxed border ${
                    msg.role === "user"
                      ? "bg-primary text-primary-foreground border-primary"
                      : "bg-surface text-foreground border-border"
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                </div>
              </div>
            ))}

            {status === "submitting" && (
              <div className="flex w-full justify-start">
                <div className="max-w-[80%] rounded-2xl px-4 py-3 bg-surface text-foreground-muted border border-border shadow-sm flex items-center gap-2">
                  <SpinnerIcon className="h-4 w-4 motion-safe:animate-spin text-primary" />
                  <span className="text-sm font-medium animate-pulse">Thinking...</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Footer Input Area */}
          <div className="border-t border-border pt-4">
            <form onSubmit={handleSubmit} className="w-full">
              <div className="flex items-end gap-2 rounded-2xl border border-border bg-surface p-2 shadow-sm focus-within:border-primary focus-within:ring-2 focus-within:ring-primary/30">
                <textarea
                  id="chat-message"
                  ref={textareaRef}
                  autoFocus
                  rows={1}
                  value={message}
                  onChange={(event) => setMessage(event.target.value)}
                  onKeyDown={handleKeyDown}
                  disabled={status === "submitting"}
                  placeholder="Ask follow-up health questions..."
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
            <p className="text-center text-[10px] text-foreground-muted mt-2">
              Aarogya assistant provides general health tips and books appointments. Please consult a doctor for official medical advice.
            </p>
          </div>
        </>
      )}
    </section>
  );
}
