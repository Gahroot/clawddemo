"use client";

import { motion } from "framer-motion";
import { Bot, User, FileText } from "lucide-react";
import ReactMarkdown from "react-markdown";
import type { UIMessage } from "ai";

import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { cn } from "@/lib/utils";

interface ChatMessageProps {
  message: UIMessage;
  isLast: boolean;
}

function MessageParts({ message }: { message: UIMessage }) {
  const isUser = message.role === "user";

  return (
    <>
      {message.parts.map((part, index) => {
        if (part.type === "text" && part.text) {
          return isUser ? (
            <p key={index} className="whitespace-pre-wrap">
              {part.text}
            </p>
          ) : (
            <div
              key={index}
              className="prose prose-sm dark:prose-invert max-w-none [&>*:first-child]:mt-0 [&>*:last-child]:mb-0"
            >
              <ReactMarkdown>{part.text}</ReactMarkdown>
            </div>
          );
        }

        if (
          part.type === "file" &&
          part.mediaType?.startsWith("image/")
        ) {
          return (
            <div key={index} className="mt-1">
              <img
                src={part.url}
                alt={part.filename ?? "Attached image"}
                className="rounded-lg max-w-[240px] max-h-[240px] object-cover"
              />
              {part.filename && (
                <span className="text-xs text-muted-foreground mt-0.5 block">
                  {part.filename}
                </span>
              )}
            </div>
          );
        }

        if (
          part.type === "file" &&
          part.mediaType === "application/pdf"
        ) {
          return (
            <div
              key={index}
              className="mt-1 flex items-center gap-2 rounded-lg border bg-muted/50 px-3 py-2"
            >
              <FileText className="size-5 text-muted-foreground shrink-0" />
              <span className="text-xs font-medium truncate">
                {part.filename ?? "Document.pdf"}
              </span>
            </div>
          );
        }

        return null;
      })}
    </>
  );
}

export function ChatMessage({ message, isLast }: ChatMessageProps) {
  const isUser = message.role === "user";

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={cn(
        "flex items-start gap-3 px-4",
        isUser ? "flex-row-reverse" : "flex-row"
      )}
    >
      <Avatar size="sm">
        <AvatarFallback
          className={cn(
            isUser
              ? "bg-primary text-primary-foreground"
              : "bg-muted text-muted-foreground"
          )}
        >
          {isUser ? <User className="size-4" /> : <Bot className="size-4" />}
        </AvatarFallback>
      </Avatar>

      <div
        className={cn(
          "max-w-[75%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed",
          isUser
            ? "bg-primary text-primary-foreground rounded-tr-sm"
            : "bg-muted text-foreground rounded-tl-sm"
        )}
      >
        <MessageParts message={message} />
      </div>
    </motion.div>
  );
}
