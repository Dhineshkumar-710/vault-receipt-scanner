'use client';
import { useEffect, useRef, useState } from 'react';

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface LineItem { description: string; quantity: number; unit_price: number; total: number; }
interface Entry {
  id: string; document_type: string; vendor_name: string; date?: string;
  invoice_number?: string; total: number; currency: string; category: string;
  payment_method?: string; tax?: number; line_items: LineItem[]; created_at: string;
}
interface Summary { total_spent: number; total_entries: number; by_category: { category: string; total: number; count: number }[]; }

const CATEGORY_COLORS: Record<string, string> = {
  Food: 'bg-green-100 text-green-800', Travel: 'bg-blue-100 text-blue-800',
  Office: 'bg-purple-100 text-purple-800', Shopping: 'bg-pink-100 text-pink-800',
  Utilities: 'bg-yellow-100 text-yellow-800', Medical: 'bg-red-100 text-red-800',
  Other: 'bg-gray-100 text-gray-800',
};

export default function VaultPage() {
  const [entries, setEntries] = useState<Entry[]>([]);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [selected, setSelected] = useState<Entry | null>(null);
  const [scanning, setScanning] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);
  const [demoMode, setDemoMode] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetch(`${API}/api/health`).then(r => r.json()).then(d => setDemoMode(d.demoMode)).catch(() => {});
    loadData();
  }, []);

  async function loadData() {
    const [e, s] = await Promise.all([
      fetch(`${API}/api/entries`).then(r => r.json()),
      fetch(`${API}/api/summary`).then(r => r.json()),
    ]);
    setEntries(e.entries || []);
    setSummary(s);
  }

  async function handleScan(file: File) {
    setScanning(true);
    setPreview(URL.createObjectURL(file));
    const form = new FormData(); form.append('file', file);
    try {
      const r = await fetch(`${API}/api/scan`, { method: 'POST', body: form });
      const d = await r.json();
      await loadData();
      setSelected(d);
    } finally { setScanning(false); }
  }

  async function deleteEntry(id: string) {
    await fetch(`${API}/api/entries/${id}`, { method: 'DELETE' });
    setSelected(null);
    loadData();
  }

  return (
    <main className="min-h-screen px-6 py-10 md:px-12 max-w-6xl mx-auto">
      <header className="mb-8 flex items-start justify-between flex-wrap gap-4">
        <div>
          <p className="text-xs uppercase tracking-widest text-forest/60 mb-1 font-mono">VAULT</p>
          <h1 className="font-display text-4xl font-bold mb-2">Receipt & Invoice Scanner</h1>
          <p className="text-ink/60">Photo → AI extracts → auto-logged to your ledger.</p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => fileRef.current?.click()}
            className="bg-forest text-white rounded-card px-5 py-2.5 font-medium hover:bg-forestdark transition-colors text-sm">
            📷 Scan receipt
          </button>
          <a href={`${API}/api/export.csv`}
            className="border border-line bg-white rounded-card px-5 py-2.5 font-medium hover:bg-ledger transition-colors text-sm">
            Export CSV
          </a>
        </div>
        <input ref={fileRef} type="file" accept="image/*" className="hidden"
          onChange={e => { const f = e.target.files?.[0]; if (f) handleScan(f); }} />
      </header>

      {demoMode && (
        <div className="bg-amber/15 border border-amber/40 rounded-card px-4 py-3 mb-6 text-sm">
          <strong>Demo mode</strong> — Groq vision not configured. Using realistic Indian receipt/invoice data.
        </div>
      )}

      {summary && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white border border-line rounded-card p-4 md:col-span-2">
            <p className="text-xs uppercase tracking-wide text-ink/50 mb-1 font-mono">Total logged</p>
            <p className="font-display text-3xl font-bold">₹{summary.total_spent.toLocaleString()}</p>
            <p className="text-xs text-ink/50 mt-0.5">{summary.total_entries} entries</p>
          </div>
          {summary.by_category.slice(0, 2).map(c => (
            <div key={c.category} className="bg-white border border-line rounded-card p-4">
              <p className="text-xs uppercase tracking-wide text-ink/50 mb-1 font-mono">{c.category}</p>
              <p className="font-display text-2xl font-bold">₹{c.total.toLocaleString()}</p>
              <p className="text-xs text-ink/50 mt-0.5">{c.count} entries</p>
            </div>
          ))}
        </div>
      )}

      {scanning && (
        <div className="bg-white border border-line rounded-card p-6 mb-6 flex items-center gap-4">
          {preview && <img src={preview} alt="" className="h-24 w-24 object-cover rounded-card" />}
          <div>
            <p className="font-medium animate-pulse">Scanning with AI vision…</p>
            <p className="text-sm text-ink/50">Extracting vendor, items, totals, and GST</p>
          </div>
        </div>
      )}

      {selected && !scanning && (
        <div className="bg-white border-2 border-forest rounded-card p-6 mb-6">
          <div className="flex items-start justify-between mb-4">
            <div>
              <p className="font-display text-xl font-bold">{selected.vendor_name}</p>
              <p className="text-sm text-ink/60">{selected.date} · {selected.document_type} {selected.invoice_number ? `#${selected.invoice_number}` : ''}</p>
            </div>
            <div className="flex gap-2">
              <span className={`text-xs font-medium px-2.5 py-1 rounded-full ${CATEGORY_COLORS[selected.category] || CATEGORY_COLORS.Other}`}>{selected.category}</span>
              <button onClick={() => deleteEntry(selected.id)} className="text-xs text-ink/40 hover:text-amber">Delete</button>
            </div>
          </div>
          {selected.line_items?.length > 0 && (
            <table className="w-full text-sm mb-4">
              <thead><tr className="border-b border-line text-left text-ink/50 text-xs uppercase">
                <th className="pb-2">Item</th><th className="pb-2 text-right">Qty</th><th className="pb-2 text-right">Unit</th><th className="pb-2 text-right">Total</th>
              </tr></thead>
              <tbody>{selected.line_items.map((item, i) => (
                <tr key={i} className="border-b border-line/50">
                  <td className="py-1.5">{item.description}</td>
                  <td className="py-1.5 text-right text-ink/70">{item.quantity}</td>
                  <td className="py-1.5 text-right text-ink/70">₹{item.unit_price?.toLocaleString()}</td>
                  <td className="py-1.5 text-right font-medium">₹{item.total?.toLocaleString()}</td>
                </tr>
              ))}</tbody>
            </table>
          )}
          <div className="flex justify-end gap-8 text-sm">
            {selected.tax ? <span className="text-ink/60">Tax: ₹{selected.tax.toLocaleString()}</span> : null}
            <span className="font-display font-bold text-lg">Total: {selected.currency} {selected.total?.toLocaleString()}</span>
          </div>
        </div>
      )}

      <div className="bg-white rounded-card border border-line overflow-hidden">
        <div className="px-5 py-3 border-b border-line flex items-center justify-between">
          <p className="font-display font-semibold">Expense ledger</p>
          <p className="text-xs text-ink/50 font-mono">{entries.length} entries</p>
        </div>
        {entries.length === 0 ? (
          <p className="text-center text-ink/40 text-sm py-12">No entries yet — scan a receipt to start</p>
        ) : (
          <table className="w-full text-sm">
            <thead><tr className="border-b border-line text-left text-xs uppercase text-ink/50">
              <th className="px-5 py-2.5">Date</th><th className="px-5 py-2.5">Vendor</th>
              <th className="px-5 py-2.5">Category</th><th className="px-5 py-2.5 text-right">Amount</th>
            </tr></thead>
            <tbody>{entries.map(e => (
              <tr key={e.id} onClick={() => setSelected(e)}
                className={`border-b border-line/50 cursor-pointer hover:bg-ledger transition-colors ${selected?.id === e.id ? 'bg-ledger' : ''}`}>
                <td className="px-5 py-3 text-ink/60 font-mono text-xs">{e.date || '—'}</td>
                <td className="px-5 py-3 font-medium">{e.vendor_name}</td>
                <td className="px-5 py-3"><span className={`text-xs px-2 py-0.5 rounded-full ${CATEGORY_COLORS[e.category] || CATEGORY_COLORS.Other}`}>{e.category}</span></td>
                <td className="px-5 py-3 text-right font-medium">{e.currency} {e.total?.toLocaleString()}</td>
              </tr>
            ))}</tbody>
          </table>
        )}
      </div>
    </main>
  );
}
