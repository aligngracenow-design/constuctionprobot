import { useState, useEffect, useRef, useCallback } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import { FileUp, Check, Loader2, Send, RefreshCw, Brain, FileText, ArrowLeft, Download, Trash2, Eye, X, Image as ImageIcon } from "lucide-react";

const CUSTOMER = "Green Touch Builders";

export default function CompanyIntelligence({ onBack }: { onBack: () => void }) {
  const [pages, setPages] = useState<any[]>([]);
  const [uploads, setUploads] = useState<any[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState<any>(null);
  const [dragging, setDragging] = useState(false);
  const [chatInput, setChatInput] = useState("");
  const [chatMessages, setChatMessages] = useState<{ role: string; content: string }[]>([]);
  const [chatLoading, setChatLoading] = useState(false);
  const [loading, setLoading] = useState(true);
  const [selectedPage, setSelectedPage] = useState<any>(null);
  const [previewFile, setPreviewFile] = useState<any>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const chatEndRef = useRef<HTMLDivElement>(null);

  const fetchData = useCallback(async () => {
    try {
      const [pagesR, uploadsR] = await Promise.all([
        fetch(`/api/brain/pages?customer=${encodeURIComponent(CUSTOMER)}`).then(r => r.json()),
        fetch(`/api/brain/uploads?customer=${encodeURIComponent(CUSTOMER)}`).then(r => r.json()),
      ]);
      setPages(pagesR.pages || []);
      setUploads(uploadsR.files || []);
    } catch (e) { /* graceful */ }
    setLoading(false);
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  const handleFile = async (file: File) => {
    setUploading(true);
    setUploadResult(null);
    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("customer_name", CUSTOMER);
      const r = await fetch("/api/brain/upload", { method: "POST", body: fd });
      const d = await r.json();
      setUploadResult(d);
      if (d.ok) fetchData();
    } catch (e) {
      setUploadResult({ ok: false, error: "Upload failed" });
    }
    setUploading(false);
  };

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const f = e.dataTransfer.files[0];
    if (f) handleFile(f);
  };

  const onBrowse = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (f) handleFile(f);
  };

  const handleDelete = async (filename: string) => {
    if (!confirm(`Delete ${filename}? This also removes its brain page.`)) return;
    try {
      await fetch("/api/brain/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ customer: CUSTOMER, file: filename }),
      });
      fetchData();
    } catch { /* ignore */ }
  };

  const handleDownload = (file: any) => {
    window.open(file.url, "_blank");
  };

  const sendChat = async () => {
    const msg = chatInput.trim();
    if (!msg || chatLoading) return;
    const userMsg = { role: "user", content: msg };
    const updated = [...chatMessages, userMsg];
    setChatMessages(updated);
    setChatInput("");
    setChatLoading(true);
    try {
      const r = await fetch("/api/brain/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: updated, customer: CUSTOMER }),
      });
      const d = await r.json();
      setChatMessages([...updated, { role: "assistant", content: d.reply || "No response" }]);
    } catch (e) {
      setChatMessages([...updated, { role: "assistant", content: "Chat unavailable." }]);
    }
    setChatLoading(false);
  };

  useEffect(() => { chatEndRef.current?.scrollIntoView({ behavior: "smooth" }); }, [chatMessages]);

  const fmtSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes}B`;
    if (bytes < 1048576) return `${(bytes / 1024).toFixed(1)}KB`;
    return `${(bytes / 1048576).toFixed(1)}MB`;
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 pb-20">
      <div className="max-w-4xl mx-auto px-4 py-10">
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <Button variant="ghost" size="icon" onClick={onBack} className="text-muted-foreground hover:text-white shrink-0">
            <ArrowLeft className="w-5 h-5" />
          </Button>
          <div className="flex-1">
            <h1 className="text-3xl font-bold flex items-center gap-2">
              <Brain className="w-7 h-7 text-indigo-400" />
              Company Intelligence
            </h1>
            <p className="text-sm text-zinc-400 mt-1">Upload documents, invoices, photos, and specs. Your AI learns from them and you can ask questions.</p>
            <p className="text-xs text-zinc-500 mt-1 font-mono">{CUSTOMER} · {pages.length} brain pages · {uploads.length} files</p>
          </div>
          <Button variant="ghost" size="icon" onClick={fetchData} className="text-zinc-500 hover:text-zinc-300">
            <RefreshCw className="w-4 h-4" />
          </Button>
        </div>

        {/* Drop Zone */}
        <div
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={onDrop}
          onClick={() => fileRef.current?.click()}
          className={cn(
            "relative border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all mb-8",
            dragging ? "border-emerald-400 bg-emerald-500/10" : "border-zinc-700 hover:border-zinc-500 bg-zinc-900/50"
          )}
        >
          <input ref={fileRef} type="file" className="hidden" onChange={onBrowse} accept=".pdf,.jpg,.jpeg,.png,.gif,.webp,.doc,.docx,.txt,.csv,.xlsx" />
          {uploading ? (
            <div className="flex flex-col items-center gap-3">
              <Loader2 className="w-8 h-8 animate-spin text-emerald-400" />
              <span className="text-sm text-zinc-400">Uploading & processing...</span>
            </div>
          ) : uploadResult?.ok ? (
            <div className="flex flex-col items-center gap-2">
              <div className="w-10 h-10 rounded-full bg-emerald-500/20 flex items-center justify-center"><Check className="w-5 h-5 text-emerald-400" /></div>
              <span className="text-emerald-400 font-medium">Uploaded!</span>
              {uploadResult.summary && <p className="text-xs text-zinc-400 mt-1 max-w-md">{uploadResult.summary}</p>}
            </div>
          ) : uploadResult?.error ? (
            <div className="flex flex-col items-center gap-2">
              <X className="w-8 h-8 text-red-400" />
              <span className="text-red-400 text-sm">{uploadResult.error}</span>
            </div>
          ) : (
            <div className="flex flex-col items-center gap-3 text-zinc-400">
              <FileUp className="w-10 h-10" />
              <span className="text-sm">Drop PDFs, photos, invoices, specs, or documents here</span>
              <span className="text-xs text-zinc-600">or click to browse · PDF, JPG, PNG, DOCX, TXT, CSV, XLSX</span>
            </div>
          )}
        </div>

        {/* Brain Pages + Files grid */}
        <div className="grid sm:grid-cols-2 gap-6 mb-10">
          {/* Brain Pages */}
          <Card className="bg-zinc-900/50 border-zinc-800">
            <CardContent className="p-4">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-sm font-semibold flex items-center gap-2"><Brain className="w-4 h-4 text-indigo-400" /> Brain Pages</h2>
                <Badge variant="outline" className="text-xs border-zinc-700 text-zinc-400">{pages.length}</Badge>
              </div>
              {loading ? <Loader2 className="w-5 h-5 animate-spin text-zinc-600 mx-auto" /> : pages.length === 0 ? (
                <p className="text-xs text-zinc-500 text-center py-6">No pages yet. Upload a document to generate brain pages.</p>
              ) : (
                <div className="space-y-2 max-h-80 overflow-y-auto">
                  {pages.map((p: any, i: number) => (
                    <button key={i} onClick={() => setSelectedPage(p)} className="w-full text-left p-3 rounded-lg border border-zinc-800 bg-zinc-900/50 hover:border-indigo-500/30 transition-colors">
                      <div className="text-sm font-medium text-zinc-200 truncate">{p.title || p.path}</div>
                      <div className="text-xs text-zinc-500 mt-1 line-clamp-2">
                        {(p.content || "").slice(0, 120)}{(p.content || "").length > 120 ? "…" : ""}
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Uploaded Files */}
          <Card className="bg-zinc-900/50 border-zinc-800">
            <CardContent className="p-4">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-sm font-semibold flex items-center gap-2"><FileText className="w-4 h-4 text-emerald-400" /> Uploaded Files</h2>
                <Badge variant="outline" className="text-xs border-zinc-700 text-zinc-400">{uploads.length}</Badge>
              </div>
              {loading ? <Loader2 className="w-5 h-5 animate-spin text-zinc-600 mx-auto" /> : uploads.length === 0 ? (
                <p className="text-xs text-zinc-500 text-center py-6">No files uploaded yet.</p>
              ) : (
                <div className="space-y-2 max-h-80 overflow-y-auto">
                  {uploads.map((f: any, i: number) => (
                    <div key={i} className="flex items-center gap-2 py-2 px-2 rounded text-sm border-b border-zinc-800/50 last:border-0 hover:bg-zinc-800/30">
                      {f.is_image ? <ImageIcon className="w-4 h-4 text-indigo-400 shrink-0" /> : <FileText className="w-3.5 h-3.5 text-zinc-500 shrink-0" />}
                      <span className="truncate text-zinc-300 text-xs flex-1">{f.name}</span>
                      {f.size && <span className="text-[10px] text-zinc-600 shrink-0">{fmtSize(f.size)}</span>}
                      <button onClick={() => handleDownload(f)} className="text-zinc-500 hover:text-emerald-400 shrink-0" title="Download">
                        <Download className="w-3.5 h-3.5" />
                      </button>
                      {f.is_image && (
                        <button onClick={() => setPreviewFile(f)} className="text-zinc-500 hover:text-indigo-400 shrink-0" title="Preview">
                          <Eye className="w-3.5 h-3.5" />
                        </button>
                      )}
                      <button onClick={() => handleDelete(f.name)} className="text-zinc-500 hover:text-red-400 shrink-0" title="Delete">
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* AI Chat */}
        <Card className="bg-zinc-900/50 border-zinc-800">
          <CardContent className="p-4">
            <h2 className="text-sm font-semibold mb-3 flex items-center gap-2">
              <Send className="w-4 h-4 text-emerald-400" /> Ask Your AI
              <span className="text-[10px] text-zinc-500 font-normal ml-1">— searches your uploaded docs & brain pages</span>
            </h2>
            {chatMessages.length > 0 && (
              <div className="space-y-3 mb-4 max-h-64 overflow-y-auto">
                {chatMessages.map((m, i) => (
                  <div key={i} className={cn("text-sm px-3 py-2 rounded-lg max-w-[85%]", m.role === "user" ? "bg-emerald-500/10 border border-emerald-500/20 ml-auto" : "bg-zinc-800 border border-zinc-700")}>
                    {m.content}
                  </div>
                ))}
                {chatLoading && <div className="text-xs text-zinc-500 flex items-center gap-2"><Loader2 className="w-3 h-3 animate-spin" /> Searching documents...</div>}
                <div ref={chatEndRef} />
              </div>
            )}
            <div className="flex gap-2">
              <Input
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && sendChat()}
                placeholder="Ask about invoices, specs, contracts, projects..."
                className="bg-zinc-800 border-zinc-700 text-zinc-100 placeholder:text-zinc-500 h-10"
              />
              <Button size="icon" onClick={sendChat} disabled={!chatInput.trim() || chatLoading} className="bg-emerald-600 hover:bg-emerald-500 h-10 w-10">
                {chatLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
              </Button>
            </div>
            {/* Quick prompts */}
            <div className="flex flex-wrap gap-1.5 mt-2">
              {["What invoices do we have?", "Summarize all documents", "What projects are mentioned?"].map(q => (
                <button key={q} onClick={() => setChatInput(q)} className="text-xs px-2 py-1 rounded border border-zinc-800 text-zinc-500 hover:text-zinc-300 hover:border-zinc-700">
                  {q}
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Brain Page Detail Modal */}
        {selectedPage && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setSelectedPage(null)}>
            <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-6 w-full max-w-lg mx-4 max-h-[80vh] overflow-y-auto" onClick={e => e.stopPropagation()}>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-bold">{selectedPage.title || selectedPage.path}</h2>
                <Button variant="ghost" size="icon" onClick={() => setSelectedPage(null)}><X className="w-4 h-4" /></Button>
              </div>
              <pre className="text-sm text-zinc-300 whitespace-pre-wrap font-mono">{selectedPage.content}</pre>
              <Button variant="outline" size="sm" className="mt-4 border-zinc-700" onClick={() => {
                const blob = new Blob([selectedPage.content || ""], { type: "text/markdown" });
                const url = URL.createObjectURL(blob);
                const a = document.createElement("a");
                a.href = url; a.download = `${selectedPage.title || "brain-page"}.md`; a.click();
                URL.revokeObjectURL(url);
              }}>
                <Download className="w-3.5 h-3.5 mr-1" /> Download as Markdown
              </Button>
            </div>
          </div>
        )}

        {/* Image Preview Modal */}
        {previewFile && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80" onClick={() => setPreviewFile(null)}>
            <div className="max-w-3xl max-h-90vh" onClick={e => e.stopPropagation()}>
              <div className="flex justify-between items-center mb-2">
                <span className="text-sm text-zinc-300">{previewFile.name}</span>
                <Button variant="ghost" size="icon" onClick={() => setPreviewFile(null)}><X className="w-4 h-4" /></Button>
              </div>
              <img src={previewFile.url} alt={previewFile.name} className="max-w-full max-h-80vh rounded-lg" />
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="text-center mt-10">
          <p className="text-[10px] text-zinc-600">ProBot · Customer Brain · {CUSTOMER}</p>
        </div>
      </div>
    </div>
  );
}
