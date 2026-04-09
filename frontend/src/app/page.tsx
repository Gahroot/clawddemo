"use client";

import { useRef, useState } from "react";
import { useChat } from "@ai-sdk/react";
import { DefaultChatTransport } from "ai";
import { ChatContainer } from "@/components/chat/chat-container";
import { ChatInput } from "@/components/chat/chat-input";
import { Bot } from "lucide-react";

const transport = new DefaultChatTransport({
  api: "/api/chat",
});

export default function Home() {
  const { messages, sendMessage, status } = useChat({ transport });
  const [input, setInput] = useState("");
  const [files, setFiles] = useState<FileList | undefined>(undefined);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleSubmit = () => {
    if (!input.trim() && !files?.length) return;
    sendMessage({ text: input, files });
    setInput("");
    setFiles(undefined);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  return (
    <div className="flex flex-col h-screen bg-background">
      <header className="border-b px-6 py-4 flex items-center gap-3">
        <Bot className="h-6 w-6 text-primary" />
        <h1 className="text-xl font-semibold">Personal AI Assistant</h1>
      </header>
      <ChatContainer messages={messages} status={status} />
      <ChatInput
        input={input}
        onInputChange={setInput}
        onSubmit={handleSubmit}
        status={status}
        files={files}
        onFilesChange={setFiles}
        fileInputRef={fileInputRef}
      />
    </div>
  );
}
