import { useState } from "react";

interface ModifierRow {
  name: string;
  count: number;
  revenue: number;
  order_count: number;
  order_share_pct: number;
  products: string[];
}

interface ProductModifier {
  name: string;
  count: number;
  pct: number;
  revenue: number;
}

interface ProductRow {
  product: string;
  total_orders: number;
  modifiers: ProductModifier[];
}

interface Summary {
  total_orders: number;
  orders_with_modifiers: number;
  modifier_rate_pct: number;
  unique_modifiers: number;
  paid_revenue: number;
}

export interface NoJunkModifierData {
  modifier_overview: ModifierRow[];
  product_matrix: ProductRow[];
  summary: Summary;
  errors: string[];
  period: { start: string; end: string };
  client_name?: string;
  per_branch?: unknown[];
}

const CHF = (n: number) =>
  n > 0
    ? "CHF " + n.toLocaleString("de-CH", { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    : "–";

const RED = "#E3051B";
const RED_DARK = "#C10418";
const RED_BG = "#FFF5F5";
const RED_BORDER = "#FECACA";
const RED_ALT = "#FFF8F8";

function KpiTile({ label, value, sub }: { label: string; value: string; sub?: string }) {
  return (
    <div style={{
      background: RED_BG,
      border: `1px solid ${RED_BORDER}`,
      borderRadius: 12,
      padding: "14px 20px",
      display: "flex", flexDirection: "column", gap: 4,
      flex: "1 1 150px", minWidth: 150,
    }}>
      <span style={{ fontSize: 11, color: "#64748b", textTransform: "uppercase", letterSpacing: ".06em", fontWeight: 600 }}>{label}</span>
      <span style={{ fontSize: 22, fontWeight: 700, color: "#0f172a", lineHeight: 1.2 }}>{value}</span>
      {sub && <span style={{ fontSize: 12, color: "#64748b" }}>{sub}</span>}
    </div>
  );
}

function MiniBar({ pct, max = 100 }: { pct: number; max?: number }) {
  const w = Math.max(0, Math.min(100, (pct / max) * 100));
  return (
    <div style={{ background: "#e2e8f0", borderRadius: 3, height: 6, flex: 1, overflow: "hidden" }}>
      <div style={{ width: `${w}%`, height: "100%", background: RED, borderRadius: 3, transition: "width .3s" }} />
    </div>
  );
}

const COL_TOOLTIPS: Record<string, string> = {
  "Anzahl": "Wie oft dieser Modifier insgesamt gewählt wurde – zählt auch mehrfache Auswahl innerhalb einer Bestellung.",
  "In Bestell.": "In wie vielen eindeutigen Bestellungen dieser Modifier mindestens einmal vorkommt.",
  "Anteil %": "Anteil der Bestellungen (In Bestellungen ÷ Total Bestellungen), in denen dieser Modifier gewählt wurde.",
};

function HeaderCell({ label }: { label: string }) {
  const tip = COL_TOOLTIPS[label];
  return (
    <span
      title={tip}
      style={{
        fontSize: 11, fontWeight: 700, color: "#fff",
        textTransform: "uppercase", letterSpacing: ".05em",
        cursor: tip ? "help" : "default",
        display: "flex", alignItems: "center", gap: 4,
      }}
    >
      {label}
      {tip && <span style={{ fontSize: 10, opacity: 0.8 }}>ⓘ</span>}
    </span>
  );
}

function ModifierOverview({ rows }: { rows: ModifierRow[] }) {
  const [search, setSearch] = useState("");
  const filtered = search
    ? rows.filter(r => r.name.toLowerCase().includes(search.toLowerCase()))
    : rows;
  const maxCount = rows[0]?.count ?? 1;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12, flexWrap: "wrap" }}>
        <div style={{ fontWeight: 700, fontSize: 14, color: RED }}>Modifier Übersicht</div>
        <input
          placeholder="Suchen..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          style={{
            padding: "6px 12px", borderRadius: 8, border: "1px solid #e2e8f0",
            fontSize: 13, outline: "none", width: 200,
          }}
        />
      </div>

      <div style={{ background: "#fff", border: "1px solid #e2e8f0", borderRadius: 12, overflow: "hidden" }}>
        <div style={{
          display: "grid",
          gridTemplateColumns: "2fr 80px 110px 110px 110px 2fr",
          gap: 0, background: RED, padding: "8px 16px",
        }}>
          {["Modifier", "Anzahl", "In Bestell.", "Anteil %", "Umsatz", "Produkte"].map(h => (
            <HeaderCell key={h} label={h} />
          ))}
        </div>

        {filtered.length === 0 && (
          <div style={{ padding: "24px 16px", color: "#94a3b8", fontSize: 13 }}>Keine Treffer.</div>
        )}

        {filtered.map((row, i) => (
          <div
            key={row.name}
            style={{
              display: "grid",
              gridTemplateColumns: "2fr 80px 110px 110px 110px 2fr",
              gap: 0,
              padding: "10px 16px",
              background: i % 2 === 0 ? RED_ALT : "#fff",
              alignItems: "center",
              borderTop: "1px solid #f1f5f9",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <span style={{ fontWeight: 600, fontSize: 13 }}>{row.name}</span>
              <MiniBar pct={row.count} max={maxCount} />
            </div>
            <span style={{ fontSize: 13, fontWeight: 700 }}>{row.count.toLocaleString()}</span>
            <span style={{ fontSize: 13, color: "#475569" }}>{row.order_count.toLocaleString()}</span>
            <span style={{ fontSize: 13, color: "#475569" }}>{row.order_share_pct}%</span>
            <span style={{ fontSize: 12, color: row.revenue > 0 ? RED_DARK : "#94a3b8" }}>{CHF(row.revenue)}</span>
            <span style={{ fontSize: 11, color: "#94a3b8", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
              {row.products.join(", ")}
            </span>
          </div>
        ))}
      </div>

      {/* Legend */}
      <div style={{ display: "flex", gap: 20, flexWrap: "wrap", fontSize: 11, color: "#64748b" }}>
        <span><b>Anzahl</b> — Gesamte Modifier-Verwendungen (inkl. Mehrfachauswahl in einer Bestellung)</span>
        <span><b>In Bestell.</b> — Eindeutige Bestellungen mit diesem Modifier</span>
        <span><b>Anteil %</b> — Anteil aller Bestellungen mit diesem Modifier</span>
      </div>
    </div>
  );
}

function ProductMatrix({ rows }: { rows: ProductRow[] }) {
  const [open, setOpen] = useState<Set<string>>(new Set());
  const toggle = (name: string) =>
    setOpen(prev => {
      const next = new Set(prev);
      next.has(name) ? next.delete(name) : next.add(name);
      return next;
    });
  const [search, setSearch] = useState("");
  const filtered = search
    ? rows.filter(r => r.product.toLowerCase().includes(search.toLowerCase()))
    : rows;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12, flexWrap: "wrap" }}>
        <div style={{ fontWeight: 700, fontSize: 14, color: RED }}>Produkt × Modifier Matrix</div>
        <input
          placeholder="Produkt suchen..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          style={{
            padding: "6px 12px", borderRadius: 8, border: "1px solid #e2e8f0",
            fontSize: 13, outline: "none", width: 200,
          }}
        />
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {filtered.map(prod => {
          const isOpen = open.has(prod.product);
          const maxMod = prod.modifiers[0]?.count ?? 1;
          return (
            <div key={prod.product} style={{
              background: "#fff", border: "1px solid #e2e8f0", borderRadius: 12, overflow: "hidden",
            }}>
              <div
                onClick={() => toggle(prod.product)}
                style={{
                  display: "flex", alignItems: "center", gap: 14, padding: "12px 18px",
                  cursor: "pointer", background: isOpen ? RED_BG : "#fff",
                  borderBottom: isOpen ? "1px solid #e2e8f0" : "none",
                  userSelect: "none",
                }}
              >
                <span style={{ fontWeight: 700, fontSize: 14, flex: 1 }}>{prod.product}</span>
                <span style={{
                  background: RED_BG, border: `1px solid ${RED_BORDER}`, borderRadius: 6,
                  padding: "2px 10px", fontSize: 12, color: RED, fontWeight: 600,
                }}>
                  {prod.total_orders.toLocaleString()} Bestellungen
                </span>
                <span style={{ fontSize: 16, color: "#94a3b8" }}>{isOpen ? "▲" : "▼"}</span>
              </div>

              {isOpen && (
                <div style={{ padding: "12px 18px 16px", display: "flex", flexDirection: "column", gap: 6 }}>
                  {prod.modifiers.map(mod => (
                    <div key={mod.name} style={{ display: "flex", alignItems: "center", gap: 10 }}>
                      <span style={{ fontSize: 13, width: 200, flexShrink: 0 }}>{mod.name}</span>
                      <MiniBar pct={mod.count} max={maxMod} />
                      <span style={{ fontSize: 12, fontWeight: 700, width: 44, textAlign: "right" }}>{mod.count}×</span>
                      <span style={{ fontSize: 11, color: "#64748b", width: 46, textAlign: "right" }}>{mod.pct}%</span>
                      {mod.revenue > 0 && (
                        <span style={{ fontSize: 11, color: RED_DARK, width: 80, textAlign: "right" }}>{CHF(mod.revenue)}</span>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function NoJunkModifierDashboard({ data }: { data: NoJunkModifierData }) {
  const { modifier_overview, product_matrix, summary, errors, period, client_name } = data;

  if (!modifier_overview.length) {
    return (
      <div style={{ padding: 24, color: "#ef4444" }}>
        Keine Modifier-Daten gefunden.
        {errors.length > 0 && <div style={{ marginTop: 8, fontSize: 12 }}>{errors.join(" | ")}</div>}
      </div>
    );
  }

  return (
    <div style={{ padding: "24px 0", display: "flex", flexDirection: "column", gap: 24 }}>
      {/* Header */}
      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <div
          style={{
            background: RED, color: "#fff", borderRadius: 8,
            padding: "6px 14px", fontSize: 13, fontWeight: 700, letterSpacing: ".04em",
          }}
        >
          {client_name ?? "Modifier"}
        </div>
        <div>
          <div style={{ fontSize: 20, fontWeight: 800, color: "#0f172a" }}>Modifier Report</div>
          <div style={{ fontSize: 13, color: "#64748b" }}>{period.start} – {period.end}</div>
        </div>
      </div>

      {errors.length > 0 && (
        <div style={{ background: "#fef2f2", border: "1px solid #fca5a5", borderRadius: 10, padding: 12, fontSize: 12, color: "#dc2626" }}>
          {errors.join(" | ")}
        </div>
      )}

      {/* KPI Tiles */}
      <div style={{ display: "flex", flexWrap: "wrap", gap: 12 }}>
        <KpiTile label="Total Bestellungen"    value={summary.total_orders.toLocaleString()} />
        <KpiTile label="Mit Modifiern"         value={summary.orders_with_modifiers.toLocaleString()} sub={`${summary.modifier_rate_pct}% aller Bestellungen`} />
        <KpiTile label="Unique Modifier"       value={summary.unique_modifiers.toLocaleString()} />
        <KpiTile label="Paid Modifier Revenue" value={CHF(summary.paid_revenue)} />
      </div>

      <ModifierOverview rows={modifier_overview} />
      <ProductMatrix rows={product_matrix} />
    </div>
  );
}
