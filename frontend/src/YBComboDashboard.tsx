import React from "react";

interface Choice { name: string; count: number; pct: number }

interface BoxData {
  box: string;
  total_combos: number;
  food: Choice[];
  drink: Choice[];
}

export interface YBComboData {
  total_combos: number;
  per_box: BoxData[];
  errors: string[];
  period: { start: string; end: string };
}

const BLUE   = "#1A3A6B";
const YELLOW = "#FDD835";
const BG     = "#F8FAFC";
const BORDER = "#E2E8F0";
const TEXT   = "#0F172A";
const TEXT2  = "#475569";
const FONT   = "-apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', system-ui, sans-serif";
const NUM: React.CSSProperties = { fontVariantNumeric: "tabular-nums", fontFeatureSettings: '"tnum"' };

function RankList({ title, rows }: { title: string; rows: Choice[] }) {
  if (rows.length === 0) {
    return (
      <div>
        <div style={{ fontWeight: 700, fontSize: 13, color: TEXT2, marginBottom: 8 }}>{title}</div>
        <div style={{ fontSize: 12, color: TEXT2, fontStyle: "italic" }}>Keine Daten</div>
      </div>
    );
  }
  return (
    <div>
      <div style={{ fontWeight: 700, fontSize: 13, color: TEXT, marginBottom: 10 }}>{title}</div>
      <ol style={{ margin: 0, padding: 0, listStyle: "none" }}>
        {rows.map((r, i) => (
          <li key={r.name} style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            padding: "5px 0",
            borderBottom: i < rows.length - 1 ? `1px solid ${BORDER}` : "none",
          }}>
            <span style={{
              width: 22,
              height: 22,
              borderRadius: "50%",
              background: i === 0 ? YELLOW : i === 1 ? "#E2E8F0" : "#F1F5F9",
              color: i === 0 ? BLUE : TEXT2,
              fontSize: 11,
              fontWeight: 700,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              flexShrink: 0,
            }}>{i + 1}</span>
            <span style={{ flex: 1, fontSize: 13, color: TEXT, fontWeight: i === 0 ? 600 : 400 }}>{r.name}</span>
            <span style={{ fontSize: 12, color: TEXT2, ...NUM }}>{r.count.toLocaleString("de-CH")}×</span>
            <span style={{ fontSize: 11, color: TEXT2, ...NUM, minWidth: 36, textAlign: "right" }}>{r.pct}%</span>
          </li>
        ))}
      </ol>
    </div>
  );
}

function BoxCard({ box }: { box: BoxData }) {
  if (box.total_combos === 0) return null;
  return (
    <div style={{
      background: "#fff",
      border: `1px solid ${BORDER}`,
      borderRadius: 12,
      overflow: "hidden",
      marginBottom: 16,
    }}>
      {/* Box header */}
      <div style={{
        background: BLUE,
        padding: "10px 20px",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
      }}>
        <span style={{ color: YELLOW, fontWeight: 800, fontSize: 15 }}>{box.box}</span>
        <span style={{ color: "rgba(255,255,255,0.7)", fontSize: 12, ...NUM }}>
          {box.total_combos.toLocaleString("de-CH")} Combos
        </span>
      </div>

      {/* Food + Drink columns */}
      <div style={{ display: "flex", flexWrap: "wrap", gap: 0 }}>
        <div style={{ flex: "1 1 240px", padding: "16px 20px", borderRight: `1px solid ${BORDER}` }}>
          <RankList title="🍟 Food Produkt" rows={box.food} />
        </div>
        <div style={{ flex: "1 1 240px", padding: "16px 20px" }}>
          <RankList title="🥤 Trinken" rows={box.drink} />
        </div>
      </div>
    </div>
  );
}

export function YBComboDashboard({ data }: { data: YBComboData }) {
  const { total_combos, per_box, errors, period } = data;
  const activBoxes = per_box.filter(b => b.total_combos > 0);

  return (
    <div style={{ fontFamily: FONT, color: TEXT, background: BG, borderRadius: 16, padding: 24, marginTop: 24, border: `1px solid ${BORDER}` }}>
      {/* Header */}
      <div style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 20 }}>
        <div style={{ background: BLUE, borderRadius: 10, padding: "8px 14px" }}>
          <span style={{ color: YELLOW, fontWeight: 800, fontSize: 15 }}>BSC YOUNG BOYS</span>
        </div>
        <div>
          <div style={{ fontWeight: 700, fontSize: 18, color: TEXT }}>Combo Deal Analyse</div>
          <div style={{ fontSize: 12, color: TEXT2, marginTop: 2 }}>
            {period.start} – {period.end} · {total_combos.toLocaleString("de-CH")} Combos total
          </div>
        </div>
      </div>

      {activBoxes.length === 0 ? (
        <div style={{ padding: 32, textAlign: "center", color: TEXT2, fontSize: 14 }}>
          Keine Combo-Produkte im gewählten Zeitraum gefunden.<br />
          <span style={{ fontSize: 12 }}>Prüfe ob Produkte "Combo" im Namen enthalten.</span>
        </div>
      ) : (
        per_box.map(box => <BoxCard key={box.box} box={box} />)
      )}

      {errors.length > 0 && (
        <div style={{ marginTop: 12, padding: "10px 14px", background: "#FEF2F2", border: "1px solid #FECACA", borderRadius: 8 }}>
          <div style={{ fontWeight: 600, fontSize: 12, color: "#B91C1C", marginBottom: 4 }}>Warnungen</div>
          {errors.map((e, i) => <div key={i} style={{ fontSize: 12, color: "#7F1D1D" }}>{e}</div>)}
        </div>
      )}
    </div>
  );
}
