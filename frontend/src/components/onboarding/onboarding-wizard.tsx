"use client";

import { useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import {
  Bot,
  ExternalLink,
  ChevronRight,
  ChevronLeft,
  Check,
  Eye,
  EyeOff,
  Sparkles,
  Key,
} from "lucide-react";

// ---------------------------------------------------------------------------
// Model / provider definitions
// ---------------------------------------------------------------------------

interface Provider {
  id: string;
  name: string;
  description: string;
  models: { id: string; label: string }[];
  keyPlaceholder: string;
  keyField: "anthropic_api_key" | "openai_api_key" | "zhipuai_api_key";
  docsUrl: string;
}

const PROVIDERS: Provider[] = [
  {
    id: "anthropic",
    name: "Anthropic",
    description: "Claude models — powerful reasoning and analysis",
    models: [
      { id: "claude-sonnet-4-6", label: "Claude Sonnet 4.6" },
      { id: "claude-opus-4-6", label: "Claude Opus 4.6" },
      { id: "claude-haiku-4-5-20251001", label: "Claude Haiku 4.5" },
    ],
    keyPlaceholder: "sk-ant-...",
    keyField: "anthropic_api_key",
    docsUrl: "https://console.anthropic.com/settings/keys",
  },
  {
    id: "openai",
    name: "OpenAI",
    description: "GPT models — versatile general-purpose AI",
    models: [
      { id: "openai:gpt-4o", label: "GPT-4o" },
      { id: "openai:gpt-4o-mini", label: "GPT-4o Mini" },
    ],
    keyPlaceholder: "sk-...",
    keyField: "openai_api_key",
    docsUrl: "https://platform.openai.com/api-keys",
  },
  {
    id: "zhipuai",
    name: "Zhipu AI",
    description: "GLM models — bilingual Chinese/English coding",
    models: [
      { id: "zhipuai:glm-4-plus", label: "GLM-4 Plus" },
      { id: "zhipuai:glm-4-flash", label: "GLM-4 Flash" },
    ],
    keyPlaceholder: "your-zhipuai-api-key",
    keyField: "zhipuai_api_key",
    docsUrl: "https://open.bigmodel.cn/usercenter/apikeys",
  },
];

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

interface OnboardingWizardProps {
  onComplete: () => void;
}

export function OnboardingWizard({ onComplete }: OnboardingWizardProps) {
  const [step, setStep] = useState(0);
  const [selectedProvider, setSelectedProvider] = useState<string | null>(null);
  const [selectedModel, setSelectedModel] = useState<string | null>(null);
  const [apiKeys, setApiKeys] = useState<Record<string, string>>({
    anthropic_api_key: "",
    openai_api_key: "",
    zhipuai_api_key: "",
  });
  const [showKey, setShowKey] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const provider = PROVIDERS.find((p) => p.id === selectedProvider);

  const handleSelectProvider = (providerId: string) => {
    setSelectedProvider(providerId);
    const p = PROVIDERS.find((pr) => pr.id === providerId);
    if (p) {
      setSelectedModel(p.models[0].id);
    }
  };

  const handleSave = async () => {
    if (!provider || !selectedModel) return;

    const keyValue = apiKeys[provider.keyField];
    if (!keyValue.trim()) {
      setError("Please enter your API key to continue.");
      return;
    }

    setSaving(true);
    setError(null);

    try {
      const res = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          [provider.keyField]: keyValue,
          agent_model: selectedModel,
        }),
      });

      if (!res.ok) {
        throw new Error("Failed to save settings");
      }

      localStorage.setItem("onboarding_complete", "true");
      onComplete();
    } catch {
      setError("Could not save settings. Is the backend running?");
    } finally {
      setSaving(false);
    }
  };

  // ---- Step 0: Welcome + provider selection ----
  if (step === 0) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-background p-4">
        <Card className="w-full max-w-lg">
          <CardHeader className="text-center">
            <div className="mx-auto mb-2 flex h-12 w-12 items-center justify-center rounded-full bg-primary/10">
              <Sparkles className="h-6 w-6 text-primary" />
            </div>
            <CardTitle className="text-2xl">
              Welcome to your AI Assistant
            </CardTitle>
            <CardDescription>
              Choose an AI provider to get started. You can change this later.
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-3">
            {PROVIDERS.map((p) => (
              <button
                key={p.id}
                onClick={() => handleSelectProvider(p.id)}
                className={`w-full rounded-lg border p-4 text-left transition-all hover:border-primary/50 hover:bg-muted/50 ${
                  selectedProvider === p.id
                    ? "border-primary bg-primary/5 ring-2 ring-primary/20"
                    : "border-border"
                }`}
              >
                <div className="flex items-center justify-between">
                  <div>
                    <div className="font-medium">{p.name}</div>
                    <div className="text-sm text-muted-foreground">
                      {p.description}
                    </div>
                  </div>
                  {selectedProvider === p.id && (
                    <Check className="h-5 w-5 text-primary" />
                  )}
                </div>
              </button>
            ))}
          </CardContent>

          <CardFooter className="justify-end">
            <Button
              onClick={() => setStep(1)}
              disabled={!selectedProvider}
              size="lg"
            >
              Continue
              <ChevronRight className="h-4 w-4" data-icon="inline-end" />
            </Button>
          </CardFooter>
        </Card>
      </div>
    );
  }

  // ---- Step 1: Model selection ----
  if (step === 1 && provider) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-background p-4">
        <Card className="w-full max-w-lg">
          <CardHeader>
            <CardTitle className="text-xl">Choose a model</CardTitle>
            <CardDescription>
              Select the {provider.name} model you&apos;d like to use.
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-2">
            {provider.models.map((m) => (
              <button
                key={m.id}
                onClick={() => setSelectedModel(m.id)}
                className={`w-full rounded-lg border p-3 text-left transition-all hover:border-primary/50 hover:bg-muted/50 ${
                  selectedModel === m.id
                    ? "border-primary bg-primary/5 ring-2 ring-primary/20"
                    : "border-border"
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Bot className="h-4 w-4 text-muted-foreground" />
                    <span className="font-medium">{m.label}</span>
                  </div>
                  {selectedModel === m.id && (
                    <Check className="h-4 w-4 text-primary" />
                  )}
                </div>
              </button>
            ))}
          </CardContent>

          <CardFooter className="justify-between">
            <Button variant="ghost" onClick={() => setStep(0)}>
              <ChevronLeft className="h-4 w-4" data-icon="inline-start" />
              Back
            </Button>
            <Button
              onClick={() => setStep(2)}
              disabled={!selectedModel}
              size="lg"
            >
              Continue
              <ChevronRight className="h-4 w-4" data-icon="inline-end" />
            </Button>
          </CardFooter>
        </Card>
      </div>
    );
  }

  // ---- Step 2: API key entry ----
  if (step === 2 && provider) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-background p-4">
        <Card className="w-full max-w-lg">
          <CardHeader>
            <div className="flex items-center gap-2">
              <Key className="h-5 w-5 text-primary" />
              <CardTitle className="text-xl">
                Enter your {provider.name} API key
              </CardTitle>
            </div>
            <CardDescription>
              Your key is stored locally on the server and never shared.
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="api-key">{provider.name} API Key</Label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <Input
                    id="api-key"
                    type={showKey ? "text" : "password"}
                    placeholder={provider.keyPlaceholder}
                    value={apiKeys[provider.keyField]}
                    onChange={(e) =>
                      setApiKeys((prev) => ({
                        ...prev,
                        [provider.keyField]: e.target.value,
                      }))
                    }
                    className="pr-10"
                  />
                  <button
                    type="button"
                    onClick={() => setShowKey(!showKey)}
                    className="absolute right-2 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                  >
                    {showKey ? (
                      <EyeOff className="h-4 w-4" />
                    ) : (
                      <Eye className="h-4 w-4" />
                    )}
                  </button>
                </div>
              </div>
            </div>

            <div className="rounded-lg border border-dashed p-3">
              <p className="text-sm text-muted-foreground">
                Don&apos;t have a key?{" "}
                <a
                  href={provider.docsUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 font-medium text-primary hover:underline"
                >
                  Get your {provider.name} API key
                  <ExternalLink className="h-3 w-3" />
                </a>
              </p>
            </div>

            <div className="flex items-center gap-2">
              <Badge variant="secondary">Model</Badge>
              <span className="text-sm">
                {provider.models.find((m) => m.id === selectedModel)?.label}
              </span>
            </div>

            {error && (
              <p className="text-sm text-destructive">{error}</p>
            )}
          </CardContent>

          <CardFooter className="justify-between">
            <Button variant="ghost" onClick={() => setStep(1)}>
              <ChevronLeft className="h-4 w-4" data-icon="inline-start" />
              Back
            </Button>
            <Button onClick={handleSave} disabled={saving} size="lg">
              {saving ? "Saving..." : "Start chatting"}
              {!saving && (
                <ChevronRight className="h-4 w-4" data-icon="inline-end" />
              )}
            </Button>
          </CardFooter>
        </Card>
      </div>
    );
  }

  return null;
}
