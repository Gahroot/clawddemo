"use client";

import { Paperclip, Send, X, FileText, Image as ImageIcon } from "lucide-react";
import React, { useCallback, useState } from "react";

import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";

const ACCEPTED_TYPES = "image/png,image/jpeg,image/gif,image/webp,application/pdf";
const MAX_FILE_SIZE = 20 * 1024 * 1024; // 20MB

interface ChatInputProps {
  input: string;
  onInputChange: (value: string) => void;
  onSubmit: (e?: React.FormEvent) => void;
  status: string;
  files: FileList | undefined;
  onFilesChange: (files: FileList | undefined) => void;
  fileInputRef: React.RefObject<HTMLInputElement | null>;
}

function FilePreview({
  file,
  onRemove,
}: {
  file: File;
  onRemove: () => void;
}) {
  const isImage = file.type.startsWith("image/");
  const [preview] = useState(() =>
    isImage ? URL.createObjectURL(file) : undefined
  );

  return (
    <div className="relative group flex items-center gap-2 rounded-lg border bg-muted/50 px-2 py-1.5">
      {isImage && preview ? (
        <img
          src={preview}
          alt={file.name}
          className="size-8 rounded object-cover"
        />
      ) : (
        <FileText className="size-8 text-muted-foreground" />
      )}
      <div className="flex flex-col min-w-0">
        <span className="text-xs font-medium truncate max-w-[120px]">
          {file.name}
        </span>
        <span className="text-[10px] text-muted-foreground">
          {(file.size / 1024).toFixed(0)} KB
        </span>
      </div>
      <Button
        type="button"
        variant="ghost"
        size="icon"
        className="size-5 opacity-0 group-hover:opacity-100 transition-opacity"
        onClick={onRemove}
      >
        <X className="size-3" />
      </Button>
    </div>
  );
}

export function ChatInput({
  input,
  onInputChange,
  onSubmit,
  status,
  files,
  onFilesChange,
  fileInputRef,
}: ChatInputProps) {
  const isStreaming = status === "streaming";
  const [isDragOver, setIsDragOver] = useState(false);

  const handleFiles = useCallback(
    (newFiles: FileList | null) => {
      if (!newFiles) return;
      const valid = Array.from(newFiles).filter(
        (f) =>
          ACCEPTED_TYPES.includes(f.type) && f.size <= MAX_FILE_SIZE
      );
      if (valid.length === 0) return;
      const dt = new DataTransfer();
      if (files) {
        Array.from(files).forEach((f) => dt.items.add(f));
      }
      valid.forEach((f) => dt.items.add(f));
      onFilesChange(dt.files);
    },
    [files, onFilesChange]
  );

  const removeFile = useCallback(
    (index: number) => {
      if (!files) return;
      const dt = new DataTransfer();
      Array.from(files).forEach((f, i) => {
        if (i !== index) dt.items.add(f);
      });
      onFilesChange(dt.files.length > 0 ? dt.files : undefined);
    },
    [files, onFilesChange]
  );

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if ((input.trim() || files?.length) && !isStreaming) {
        onSubmit();
      }
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    handleFiles(e.dataTransfer.files);
  };

  const fileArray = files ? Array.from(files) : [];

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit();
      }}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      className={cn(
        "border-t bg-background px-4 py-3 transition-colors",
        isDragOver && "bg-primary/5 border-t-primary/50"
      )}
    >
      {fileArray.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-2">
          {fileArray.map((file, i) => (
            <FilePreview
              key={`${file.name}-${i}`}
              file={file}
              onRemove={() => removeFile(i)}
            />
          ))}
        </div>
      )}

      <div className="flex items-end gap-2">
        <input
          type="file"
          ref={fileInputRef}
          className="hidden"
          accept={ACCEPTED_TYPES}
          multiple
          onChange={(e) => handleFiles(e.target.files)}
        />

        <Button
          type="button"
          variant="ghost"
          size="icon"
          disabled={isStreaming}
          onClick={() => fileInputRef.current?.click()}
          className="shrink-0"
        >
          <Paperclip className="size-4" />
          <span className="sr-only">Attach file</span>
        </Button>

        <Textarea
          value={input}
          onChange={(e) => onInputChange(e.target.value)}
          onKeyDown={onKeyDown}
          placeholder={
            isDragOver ? "Drop files here..." : "Type a message..."
          }
          disabled={isStreaming}
          className={cn(
            "min-h-10 max-h-40 resize-none",
            isStreaming && "opacity-50"
          )}
          rows={1}
        />
        <Button
          type="submit"
          size="icon"
          disabled={isStreaming || (!input.trim() && !files?.length)}
        >
          <Send className="size-4" />
          <span className="sr-only">Send message</span>
        </Button>
      </div>

      {isDragOver && (
        <div className="mt-2 flex items-center gap-2 text-xs text-muted-foreground">
          <ImageIcon className="size-3" />
          <span>Drop images or PDFs to attach</span>
        </div>
      )}
    </form>
  );
}
