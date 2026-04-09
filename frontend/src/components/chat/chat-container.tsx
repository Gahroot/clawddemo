"use client";

import { useEffect, useRef } from "react";
import { motion } from "framer-motion";
import type { UIMessage } from "ai";

import { ScrollArea } from "@/components/ui/scroll-area";
import { ChatMessage } from "./chat-message";

interface ChatContainerProps {
  messages: UIMessage[];
  status: string;
}

export function ChatContainer({ messages, status }: ChatContainerProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, status]);

  if (messages.length === 0 && status !== "streaming") {
    return (
      <div className="flex flex-1 items-center justify-center text-muted-foreground">
        <p>Send a message to start chatting</p>
      </div>
    );
  }

  return (
    <ScrollArea className="flex-1">
      <div className="flex flex-col gap-4 py-4">
        {messages.map((message, index) => (
          <ChatMessage
            key={message.id}
            message={message}
            isLast={index === messages.length - 1}
          />
        ))}

        {status === "streaming" && (
          <div className="flex items-center gap-1.5 px-4 py-2">
            {[0, 1, 2].map((i) => (
              <motion.span
                key={i}
                className="size-2 rounded-full bg-muted-foreground/50"
                initial={{ opacity: 0.3 }}
                animate={{ opacity: [0.3, 1, 0.3] }}
                transition={{
                  duration: 1,
                  repeat: Infinity,
                  delay: i * 0.2,
                }}
              />
            ))}
          </div>
        )}

        <div ref={bottomRef} />
      </div>
    </ScrollArea>
  );
}
