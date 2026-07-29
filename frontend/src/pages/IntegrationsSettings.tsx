import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { ArrowLeft, Key, Check, X, RefreshCw, Plug } from "lucide-react";

interface PlatformConfig {
  name: string;
  icon: string;
  fields: { key: string; label: string; placeholder: string; type?: string }[];
  description: string;
}

const PLATFORMS: PlatformConfig[] = [
  {
    name: "buildertrend", icon: "📐",
    description: "Jobs, daily logs, todos, schedules, change orders, time clock",
    fields: [{ key: "bt_api_key", label: "API Key", placeholder: "bt_key_..." }],
  },
  {
    name: "procore", icon: "🏗️",
    description: "RFIs, punch lists, submittals, daily logs, schedules, drawings, meetings",
    fields: [
      { key: "client_id", label: "Client ID", placeholder: "..." },
      { key: "client_secret", label: "Client Secret", placeholder: "..." },
      { key: "company_id", label: "Company ID", placeholder: "12345" },
    ],
  },
  {
    name: "google", icon: "📧",
    description: "Gmail, Calendar, Drive, Meet transcripts, Docs",
    fields: [
      { key: "client_id", label: "Client ID", placeholder: "..." },
      { key: "client_secret", label: "Client Secret", placeholder: "..." },
      { key: "refresh_token", label: "Refresh Token", placeholder: "..." },
    ],
  },
  {
    name: "microsoft", icon: "🪟",
    description: "Outlook, Teams, SharePoint, OneDrive, Microsoft Search",
    fields: [
      { key: "client_id", label: "Client ID", placeholder: "..." },
      { key: "client_secret", label: "Client Secret", placeholder: "..." },
      { key: "tenant_id", label: "Tenant ID", placeholder: "..." },
    ],
  },
  {
    name: "quickbooks", icon: "📊",
    description: "Invoices, estimates, customers, vendors, P&L reports",
    fields: [
      { key: "client_id", label: "Client ID", placeholder: "..." },
      { key: "client_secret", label: "Client Secret", placeholder: "..." },
      { key: "refresh_token", label: "Refresh Token", placeholder: "..." },
      { key: "realm_id", label: "Realm ID (Company ID)", placeholder: "..." },
    ],
  },
  {
    name: "bluebeam", icon: "📘",
    description: "Studio projects, sessions, documents, markup extraction",
    fields: [
      { key: "client_id", label: "Client ID", placeholder: "..." },
      { key: "client_secret", label: "Client Secret", placeholder: "..." },
    ],
  },
  {
    name: "autodesk", icon: "🏢",
    description: "ACC/BIM 360 — issues, RFIs, checklists, documents, assets",
    fields: [
      { key: "client_id", label: "Client ID", placeholder: "..." },
      { key: "client_secret", label: "Client Secret", placeholder: "..." },
      { key: "account_id", label: "Account ID", placeholder: "..." },
    ],
  },
  {
    name: "monday", icon: "📋",
    description: "Boards, items, updates, users, columns",
    fields: [{ key: "api_key", label: "API Key (v2)", placeholder: "eyJ..." }],
  },
];

interface KeysState {
  [platform: string]: { configured: boolean; keys: { [key: string]: string } };
}

export default function IntegrationsSettings({ onBack }: { onBack: () => void }) {
  const [keys, setKeys] = useState<KeysState>({});
  const [formData, setFormData] = useState<Record<string, Record<string, string>>>({});
  const [saving, setSaving] = useState<string | null>(null);
  const [saved, setSaved] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [testing, setTesting] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/integrations/keys")
      .then((r) => r.json())
      .then(async (data) => {
        const keyData = data.keys || {};
        setKeys(keyData);
        // Initialize form data for all platforms
        const init: Record<string, Record<string, string>> = {};
        PLATFORMS.forEach((p) => {
          init[p.name] = {};
          p.fields.forEach((f) => {
            init[p.name][f.key] = data.keys?.[p.name]?.keys?.[f.key] || "";
          });
        });
        setFormData(init);
        // Check health for platforms with saved keys to show real status
        for (const p of PLATFORMS) {
          if (keyData[p.name]?.configured) {
            try {
              const hr = await fetch(`/api/integrations/${p.name}/health`);
              const hd = await hr.json();
              if (!hd.connected) {
                setKeys((prev) => ({
                  ...prev,
                  [p.name]: { ...prev[p.name], configured: false },
                }));
              }
            } catch {}
          }
        }
      })
      .catch(() => {});
  }, []);

  const handleChange = (platform: string, field: string, value: string) => {
    setFormData((prev) => ({
      ...prev,
      [platform]: { ...prev[platform], [field]: value },
    }));
  };

  const handleSave = async (platform: string) => {
    setSaving(platform);
    setError(null);
    try {
      const res = await fetch("/api/integrations/keys", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ platform, keys: formData[platform] }),
      });
      const data = await res.json();
      if (data.ok) {
        setKeys((prev) => ({
          ...prev,
          [platform]: { configured: true, keys: formData[platform] },
        }));
        setSaved(platform);
        setTimeout(() => setSaved(null), 2000);
      } else {
        setError(data.error || "Save failed");
      }
    } catch {
      setError("Network error — is the server running?");
    }
    setSaving(null);
  };

  const handleTest = async (platform: string) => {
    setTesting(platform);
    try {
      const res = await fetch(`/api/integrations/${platform}/health`);
      const data = await res.json();
      if (data.connected) {
        setSaved(platform);
        setKeys((prev) => ({
          ...prev,
          [platform]: { ...prev[platform], configured: true },
        }));
        setError(null);
      } else {
        setError(`${platform}: ${data.error || "Connection failed"}`);
        setKeys((prev) => ({
          ...prev,
          [platform]: { ...prev[platform], configured: false },
        }));
      }
    } catch {
      setError("Test failed — check your keys and try again");
    }
    setTesting(null);
  };

  const isConfigured = (platform: string) =>
    keys[platform]?.configured || false;

  return (
    <div className="min-h-screen bg-background p-4 sm:p-8">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <div className="flex items-center gap-4 mb-8">
          <Button variant="ghost" size="icon" onClick={onBack}>
            <ArrowLeft className="w-5 h-5" />
          </Button>
          <div>
            <h1 className="text-2xl font-bold">🔌 Integration Settings</h1>
            <p className="text-muted-foreground text-sm mt-1">
              Connect your existing software — ProBot reads and writes through their APIs.
              Keys are stored securely and never leave this server.
            </p>
          </div>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm flex items-center gap-2">
            <X className="w-4 h-4" />
            {error}
            <button onClick={() => setError(null)} className="ml-auto text-red-300 hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* Platform Cards */}
        <div className="space-y-4">
          {PLATFORMS.map((platform) => (
            <Card
              key={platform.name}
              className={`border transition-colors ${
                isConfigured(platform.name)
                  ? "border-emerald-500/30 bg-emerald-500/5"
                  : "border-zinc-800"
              }`}
            >
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <span className="text-2xl">{platform.icon}</span>
                    <div>
                      <CardTitle className="text-lg capitalize">
                        {platform.name === "autodesk"
                          ? "Autodesk Construction Cloud"
                          : platform.name === "monday"
                          ? "Monday.com"
                          : platform.name}
                      </CardTitle>
                      <CardDescription className="text-xs">
                        {platform.description}
                      </CardDescription>
                    </div>
                  </div>
                  <Badge
                    variant="outline"
                    className={
                      isConfigured(platform.name)
                        ? "border-emerald-500/50 text-emerald-400"
                        : "border-zinc-700 text-zinc-500"
                    }
                  >
                    {isConfigured(platform.name) ? (
                      <><Check className="w-3 h-3 mr-1" /> Connected</>
                    ) : (
                      <><Plug className="w-3 h-3 mr-1" /> Not Configured</>
                    )}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {platform.fields.map((field) => (
                    <div key={field.key}>
                      <label className="text-xs text-zinc-400 mb-1 block">
                        {field.label}
                      </label>
                      <Input
                        type={field.key.includes("secret") || field.key.includes("key") || field.key.includes("token") ? "password" : "text"}
                        placeholder={field.placeholder}
                        value={formData[platform.name]?.[field.key] || ""}
                        onChange={(e) =>
                          handleChange(platform.name, field.key, e.target.value)
                        }
                        className="font-mono text-sm bg-zinc-900 border-zinc-700 focus:border-emerald-500/50"
                      />
                    </div>
                  ))}
                  <div className="flex gap-2 pt-2 flex-wrap">
                    <Button
                      size="sm"
                      onClick={() => handleSave(platform.name)}
                      disabled={saving === platform.name}
                      className="bg-emerald-600 hover:bg-emerald-500 text-white"
                    >
                      {saving === platform.name ? (
                        <RefreshCw className="w-4 h-4 mr-1 animate-spin" />
                      ) : saved === platform.name ? (
                        <Check className="w-4 h-4 mr-1" />
                      ) : (
                        <Key className="w-4 h-4 mr-1" />
                      )}
                      {saved === platform.name ? "Saved!" : "Save Keys"}
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => handleTest(platform.name)}
                      disabled={testing === platform.name || !formData[platform.name]?.[platform.fields[0].key]}
                      className="border-zinc-700 hover:border-emerald-500/50"
                    >
                      {testing === platform.name ? (
                        <RefreshCw className="w-4 h-4 mr-1 animate-spin" />
                      ) : (
                        <Plug className="w-4 h-4 mr-1" />
                      )}
                      Test Connection
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Help text */}
        <div className="mt-8 p-4 bg-zinc-900/50 border border-zinc-800 rounded-lg">
          <p className="text-sm text-zinc-500">
            <strong className="text-zinc-300">Where to find your keys:</strong>
            {" "}BuilderTrend → Settings → Integrations → API | Procore → App Marketplace → Create App |
            Google → console.cloud.google.com → APIs & Services |
            Microsoft → portal.azure.com → App Registrations |
            QuickBooks → developer.intuit.com → My Apps |
            Monday → Admin → API → Copy Token
          </p>
        </div>
      </div>
    </div>
  );
}