import { useState, useId } from "react";

interface TopProduct  { name: string; qty: number }
interface BoxStat     { orders: number; revenue: number }
interface TimelineEntry { hour: number; orders: number }

interface Match {
  date: string; weekday: string; orders: number; revenue: number; avg_order: number;
  kiosk_orders: number; app_orders: number; kiosk_pct: number; app_pct: number;
  kiosk_avg: number; app_avg: number; peak_hour: number | null; peak_hour_orders: number;
  timeline: TimelineEntry[]; top_products: TopProduct[]; by_box: Record<string, BoxStat>;
}

interface Season {
  match_count: number; total_revenue: number; total_orders: number;
  avg_revenue_per_match: number; avg_order_value: number;
  best_match:  { date: string; revenue: number; weekday: string };
  worst_match: { date: string; revenue: number; weekday: string };
  kiosk_pct: number; app_pct: number; top_products_overall: TopProduct[];
}

export interface YBDashboardData { matches: Match[]; season: Season; errors: string[] }

// ── Design Tokens ─────────────────────────────────────────────────────────────
const C = {
  bg:       "#FFFFFF",
  surface:  "#F8FAFC",
  surfaceHv:"#F1F5F9",
  border:   "#E2E8F0",
  text:     "#0F172A",
  text2:    "#475569",
  text3:    "#94A3B8",
  blue:     "#3B82F6",
  purple:   "#8B5CF6",
  green:    "#10B981",
  red:      "#EF4444",
  amber:    "#F59E0B",
  pink:     "#EC4899",
} as const;

const NUM: React.CSSProperties = { fontVariantNumeric: "tabular-nums", fontFeatureSettings: '"tnum"' };
const FONT = "-apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', system-ui, sans-serif";

// ── Constants ─────────────────────────────────────────────────────────────────
const FRAUEN_MMDD = new Set(["08-21", "09-06", "10-03", "10-17"]);
const isFrauen = (d: string) => FRAUEN_MMDD.has(d.slice(5));

const BOX_COLORS: Record<string, string> = {
  "BOX 6 - Pizza":  "#F59E0B",
  "BOX 7 - Pommes": "#10B981",
  "BOX 8 - Grill":  "#3B82F6",
  "BOX 9 - Döner":  "#EF4444",
};
const BOX_SHORT: Record<string, string> = {
  "BOX 6 - Pizza":  "Pizza",
  "BOX 7 - Pommes": "Pommes",
  "BOX 8 - Grill":  "Grill",
  "BOX 9 - Döner":  "Döner",
};

type Lang = "de" | "en";
const TRANSLATIONS = {
  de: {
    noData: "Keine Daten gefunden.",
    matchCount: (n: number) => `${n} Matches`,
    totalRevenue: "Gesamt-Umsatz", avgRevenueMatch: "Ø Umsatz / Match",
    totalOrders: "Bestellungen", avgOrderSub: (v: string) => `Ø ${v} / Bestell.`,
    bestMatch: "Bester Match", worstMatch: "Schwächster Match",
    kioskShare: "Kiosk-Anteil", appShareSub: (p: number) => `App ${p}%`,
    consistency: "Konsistenz", consistencySub: (v: number) => `${v}/100 Stabilitäts-Score`,
    kioskRevenue: "Kiosk-Umsatz", appRevenue: "App-Umsatz",
    appGrowth: "App-Wachstum", appGrowthSub: (d: number) => `${d > 0 ? "+" : ""}${d.toFixed(1)} PP ggü. Saisonstart`,
    aovLift: "AOV Lift App", aovLiftSub: (d: number) => `${d > 0 ? "+" : ""}${d.toFixed(1)}% vs. Kiosk`,
    orders: "Bestellungen", avgOrderValue: "Ø Bestellwert",
    channelSplit: "Kanal-Split", peakHour: "Peak-Stunde",
    hourlyTimeline: "Stundenverlauf", ordersShort: "Bestellg.",
    topProducts: "Top Produkte", revenuePerBox: "Umsatz pro Box",
    vsAvg: "vs. Ø", peakOrders: (n: number) => `${n} Bestellungen`,
    kioskLabel: "Kiosk", appLabel: "App",
    kioskAvg: (v: string) => `Kiosk Ø ${v}`, appAvg: (v: string) => `App Ø ${v}`,
    channelAreaTitle: "Kiosk vs App — Verlauf",
    aovLineTitle: "Ø Bestellwert — Kiosk vs App",
    stackedTitle: "Umsatz nach Kanal",
    channelPerf: "Kanal-Performance",
    chOrders: "Bestellungen", chRevenue: "Umsatz", chAov: "Ø Bestellwert", chShare: "Anteil",
    seasonOverview: "Saison-Übersicht", channelOverview: "Kanal-Performance",
    frauenLabel: "Frauen", männerLabel: "Männer",
    matchTypeOverview: "Frauen vs. Männer",
    allMatches: "Matches",
    datum: "Datum", tag: "Tag", umsatz: "Umsatz", kanal: "Kanal",
  },
  en: {
    noData: "No data found.",
    matchCount: (n: number) => `${n} matches`,
    totalRevenue: "Total Revenue", avgRevenueMatch: "Avg Revenue / Match",
    totalOrders: "Orders", avgOrderSub: (v: string) => `Avg ${v} / order`,
    bestMatch: "Best Match", worstMatch: "Worst Match",
    kioskShare: "Kiosk Share", appShareSub: (p: number) => `App ${p}%`,
    consistency: "Consistency", consistencySub: (v: number) => `${v}/100 stability score`,
    kioskRevenue: "Kiosk Revenue", appRevenue: "App Revenue",
    appGrowth: "App Growth", appGrowthSub: (d: number) => `${d > 0 ? "+" : ""}${d.toFixed(1)} pp vs season start`,
    aovLift: "AOV Lift App", aovLiftSub: (d: number) => `${d > 0 ? "+" : ""}${d.toFixed(1)}% vs kiosk`,
    orders: "Orders", avgOrderValue: "Avg Order Value",
    channelSplit: "Channel Split", peakHour: "Peak Hour",
    hourlyTimeline: "Hourly Timeline", ordersShort: "orders",
    topProducts: "Top Products", revenuePerBox: "Revenue per Box",
    vsAvg: "vs avg", peakOrders: (n: number) => `${n} orders`,
    kioskLabel: "Kiosk", appLabel: "App",
    kioskAvg: (v: string) => `Kiosk avg ${v}`, appAvg: (v: string) => `App avg ${v}`,
    channelAreaTitle: "Kiosk vs App — Season Trend",
    aovLineTitle: "Avg Order Value — Kiosk vs App",
    stackedTitle: "Revenue by Channel",
    channelPerf: "Channel Performance",
    chOrders: "Orders", chRevenue: "Revenue", chAov: "Avg Order", chShare: "Share",
    seasonOverview: "Season Overview", channelOverview: "Channel Performance",
    frauenLabel: "Women", männerLabel: "Men",
    matchTypeOverview: "Women vs Men",
    allMatches: "Matches",
    datum: "Date", tag: "Day", umsatz: "Revenue", kanal: "Channel",
  },
} as const;
type T = typeof TRANSLATIONS[Lang];

// ── Helpers ───────────────────────────────────────────────────────────────────
const CHF = (n: number) =>
  "CHF " + n.toLocaleString("de-CH", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const fmtDate = (d: string) =>
  new Date(d + "T12:00:00").toLocaleDateString("de-CH", { day: "2-digit", month: "2-digit", year: "numeric" });
const fmtShort = (d: string) => fmtDate(d).slice(0, 5);

function smoothPath(pts: [number, number][]): string {
  if (!pts.length) return "";
  let d = `M ${pts[0][0]},${pts[0][1]}`;
  for (let i = 1; i < pts.length; i++) {
    const cpx = (pts[i - 1][0] + pts[i][0]) / 2;
    d += ` C ${cpx},${pts[i - 1][1]} ${cpx},${pts[i][1]} ${pts[i][0]},${pts[i][1]}`;
  }
  return d;
}

function stdConsistency(ms: Match[]) {
  if (!ms.length) return 0;
  const mean = ms.reduce((s, m) => s + m.revenue, 0) / ms.length;
  const cv   = Math.sqrt(ms.reduce((s, m) => s + (m.revenue - mean) ** 2, 0) / ms.length) / (mean || 1) * 100;
  return Math.max(0, Math.round(100 - cv));
}

// ── Shared Components ─────────────────────────────────────────────────────────

function Chevron({ open }: { open: boolean }) {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" fill="none"
      style={{ transition: "transform .2s", transform: open ? "rotate(0)" : "rotate(-90deg)", flexShrink: 0 }}>
      <path d="M3 5L7 9L11 5" stroke={C.text3} strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function Badge({ children, color, bg }: { children: React.ReactNode; color: string; bg: string }) {
  return (
    <span style={{
      display: "inline-flex", alignItems: "center", justifyContent: "center",
      fontSize: 10, fontWeight: 700, letterSpacing: ".02em",
      padding: "2px 6px", borderRadius: 5, color, background: bg,
      border: `1px solid ${color}25`, lineHeight: 1.4,
    }}>{children}</span>
  );
}

function Section({ title, children, defaultOpen = true }: { title: string; children: React.ReactNode; defaultOpen?: boolean }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div>
      <button onClick={() => setOpen(o => !o)} style={{
        display: "flex", alignItems: "center", gap: 8,
        width: "100%", padding: "0 0 11px 0", background: "none", border: "none",
        cursor: "pointer", borderBottom: `1px solid ${C.border}`,
        marginBottom: open ? 16 : 0,
      }}>
        <span style={{ fontSize: 11, fontWeight: 600, color: C.text3, letterSpacing: ".07em", textTransform: "uppercase", flex: 1, textAlign: "left" }}>
          {title}
        </span>
        <Chevron open={open} />
      </button>
      {open && children}
    </div>
  );
}

function LangToggle({ lang, onChange }: { lang: Lang; onChange: (l: Lang) => void }) {
  return (
    <div style={{ display: "flex", borderRadius: 7, overflow: "hidden", border: `1px solid ${C.border}` }}>
      {(["de", "en"] as Lang[]).map(l => (
        <button key={l} onClick={() => onChange(l)} style={{
          padding: "5px 13px", border: "none", cursor: "pointer",
          fontSize: 11, fontWeight: 600, letterSpacing: ".05em",
          background: lang === l ? C.text : C.bg,
          color:      lang === l ? "#fff" : C.text3,
          transition: "background .15s, color .15s",
          fontFamily: FONT,
        }}>{l.toUpperCase()}</button>
      ))}
    </div>
  );
}

function KpiTile({ label, value, sub, accent, trend }: {
  label: string; value: string; sub?: string; accent?: string; trend?: "up" | "down" | "neutral";
}) {
  const tColor = trend === "up" ? C.green : trend === "down" ? C.red : C.text3;
  return (
    <div style={{
      padding: "14px 16px", border: `1px solid ${C.border}`, borderRadius: 10,
      display: "flex", flexDirection: "column", gap: 3, background: C.bg,
    }}>
      <span style={{ fontSize: 11, color: C.text3, fontWeight: 500, letterSpacing: ".03em", textTransform: "uppercase" }}>
        {label}
      </span>
      <span style={{ fontSize: 22, fontWeight: 600, color: accent ?? C.text, lineHeight: 1.15, letterSpacing: "-0.01em", ...NUM }}>
        {value}
      </span>
      {sub && (
        <span style={{ fontSize: 11, color: trend ? tColor : C.text3 }}>
          {trend === "up" ? "↑ " : trend === "down" ? "↓ " : ""}{sub}
        </span>
      )}
    </div>
  );
}

function MiniBar({ pct, color }: { pct: number; color: string }) {
  return (
    <div style={{ flex: 1, height: 5, background: C.border, borderRadius: 3, overflow: "hidden" }}>
      <div style={{ height: "100%", width: `${Math.max(0, Math.min(100, pct))}%`, background: color, borderRadius: 3, transition: "width .3s" }} />
    </div>
  );
}

function ChartLabel({ children }: { children: React.ReactNode }) {
  return <div style={{ fontSize: 11, fontWeight: 600, color: C.text3, letterSpacing: ".07em", textTransform: "uppercase", marginBottom: 14 }}>{children}</div>;
}

// ── Charts ────────────────────────────────────────────────────────────────────

function ChannelAreaChart({ matches, t }: { matches: Match[]; t: T }) {
  const [hov, setHov] = useState<number | null>(null);
  const gid = useId();
  const sorted = [...matches].sort((a, b) => a.date.localeCompare(b.date));
  const N = sorted.length;
  const W = 600, H = 100, PAD = { top: 12, right: 10, bottom: 26, left: 36 };
  const cW = W - PAD.left - PAD.right, cH = H - PAD.top - PAD.bottom;
  const xOf = (i: number) => PAD.left + (N <= 1 ? cW / 2 : i * cW / (N - 1));
  const bY   = (kp: number) => PAD.top + (1 - kp / 100) * cH;
  const pts: [number, number][] = sorted.map((m, i) => [xOf(i), bY(m.kiosk_pct)]);
  const bd = smoothPath(pts);
  const kA = `${bd} L ${pts[N-1][0]},${PAD.top + cH} L ${pts[0][0]},${PAD.top + cH} Z`;
  const aA = `${bd} L ${pts[N-1][0]},${PAD.top}       L ${pts[0][0]},${PAD.top}       Z`;
  const hm = (e: React.MouseEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    const sx = (e.clientX - r.left) / r.width * W;
    setHov(sorted.map((_, i) => Math.abs(xOf(i) - sx)).reduce((bi, d, i, a) => d < a[bi] ? i : bi, 0));
  };
  const h = hov !== null ? sorted[hov] : null;
  const hx = hov !== null ? xOf(hov) : null;
  return (
    <div>
      <ChartLabel>{t.channelAreaTitle}</ChartLabel>
      <div style={{ display: "flex", gap: 16, marginBottom: 10, fontSize: 11, color: C.text2 }}>
        {([[C.blue, t.kioskLabel], [C.purple, t.appLabel]] as [string, string][]).map(([c, l]) => (
          <span key={l} style={{ display: "flex", alignItems: "center", gap: 5 }}>
            <span style={{ width: 10, height: 10, borderRadius: 2, background: c, display: "inline-block" }} />{l}
          </span>
        ))}
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", height: "auto", display: "block", cursor: "crosshair" }}
        onMouseMove={hm} onMouseLeave={() => setHov(null)}>
        <defs>
          <linearGradient id={`${gid}k`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={C.blue}   stopOpacity=".8" /><stop offset="100%" stopColor={C.blue}   stopOpacity=".5" />
          </linearGradient>
          <linearGradient id={`${gid}a`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={C.purple} stopOpacity=".6" /><stop offset="100%" stopColor={C.purple} stopOpacity=".8" />
          </linearGradient>
        </defs>
        {[25, 50, 75].map(p => {
          const y = PAD.top + (1 - p / 100) * cH;
          return <g key={p}>
            <line x1={PAD.left} y1={y} x2={PAD.left + cW} y2={y} stroke={C.border} strokeWidth={.5} strokeDasharray="3 3" />
            <text x={PAD.left - 4} y={y + 3.5} textAnchor="end" fontSize={8} fill={C.text3}>{p}%</text>
          </g>;
        })}
        <path d={aA} fill={`url(#${gid}a)`} /><path d={kA} fill={`url(#${gid}k)`} />
        <path d={bd} fill="none" stroke="#fff" strokeWidth={1.5} strokeOpacity={.7} />
        {pts.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={hov === i ? 4 : 2.5}
          fill="#fff" stroke={hov === i ? C.text : "rgba(255,255,255,.5)"} strokeWidth={hov === i ? 1.5 : 1} />)}
        {sorted.map((m, i) => <text key={m.date} x={xOf(i)} y={H - 4} textAnchor="middle" fontSize={8} fill={C.text3}>{fmtShort(m.date)}</text>)}
        {h && hx !== null && (() => {
          const tw = 104; const tx = hx + 10 + tw > W - PAD.right ? hx - 10 - tw : hx + 10;
          return <g>
            <line x1={hx} y1={PAD.top} x2={hx} y2={PAD.top + cH} stroke={C.text} strokeWidth={1} strokeOpacity={.15} strokeDasharray="3 3" />
            <circle cx={hx} cy={bY(h.kiosk_pct)} r={4} fill="#fff" stroke={C.text} strokeWidth={1.5} />
            <rect x={tx} y={PAD.top + 2} width={tw} height={44} rx={5} fill={C.text} fillOpacity={.9} />
            <text x={tx+7} y={PAD.top+14} fontSize={9}   fill="#F8FAFC" fontWeight="600">{fmtDate(h.date)}</text>
            <text x={tx+7} y={PAD.top+26} fontSize={8.5} fill="#93C5FD">Kiosk {h.kiosk_pct}% · {h.kiosk_orders}</text>
            <text x={tx+7} y={PAD.top+38} fontSize={8.5} fill="#C4B5FD">App {h.app_pct}% · {h.app_orders}</text>
          </g>;
        })()}
      </svg>
    </div>
  );
}

function AovLineChart({ matches, t }: { matches: Match[]; t: T }) {
  const [hov, setHov] = useState<number | null>(null);
  const sorted = [...matches].sort((a, b) => a.date.localeCompare(b.date));
  const N = sorted.length;
  const W = 600, H = 100, PAD = { top: 12, right: 10, bottom: 26, left: 50 };
  const cW = W - PAD.left - PAD.right, cH = H - PAD.top - PAD.bottom;
  const vals = sorted.flatMap(m => [m.kiosk_avg, m.app_avg]).filter(v => v > 0);
  const minV = Math.floor(Math.min(...vals) / 10) * 10;
  const maxV = Math.ceil(Math.max(...vals)  / 10) * 10;
  const rng  = maxV - minV || 1;
  const xOf  = (i: number) => PAD.left + (N <= 1 ? cW / 2 : i * cW / (N - 1));
  const yOf  = (v: number) => PAD.top + cH - (v - minV) / rng * cH;
  const kP: [number, number][] = sorted.map((m, i) => [xOf(i), yOf(m.kiosk_avg)]);
  const aP: [number, number][] = sorted.map((m, i) => [xOf(i), yOf(m.app_avg)]);
  const hm = (e: React.MouseEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    const sx = (e.clientX - r.left) / r.width * W;
    setHov(sorted.map((_, i) => Math.abs(xOf(i) - sx)).reduce((bi, d, i, a) => d < a[bi] ? i : bi, 0));
  };
  const step = rng <= 20 ? 5 : rng <= 50 ? 10 : 20;
  const grid: number[] = [];
  for (let v = Math.ceil(minV / step) * step; v <= maxV; v += step) grid.push(v);
  const h = hov !== null ? sorted[hov] : null; const hx = hov !== null ? xOf(hov) : null;
  return (
    <div>
      <ChartLabel>{t.aovLineTitle}</ChartLabel>
      <div style={{ display: "flex", gap: 16, marginBottom: 10, fontSize: 11, color: C.text2 }}>
        {([[C.blue, t.kioskLabel], [C.purple, t.appLabel]] as [string, string][]).map(([c, l]) => (
          <span key={l} style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <span style={{ width: 18, height: 2, background: c, display: "inline-block", borderRadius: 2 }} />{l}
          </span>
        ))}
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", height: "auto", display: "block", cursor: "crosshair" }}
        onMouseMove={hm} onMouseLeave={() => setHov(null)}>
        {grid.map(v => <g key={v}>
          <line x1={PAD.left} y1={yOf(v)} x2={PAD.left + cW} y2={yOf(v)} stroke={C.border} strokeWidth={.5} strokeDasharray="3 3" />
          <text x={PAD.left - 4} y={yOf(v) + 3.5} textAnchor="end" fontSize={8} fill={C.text3}>{v}</text>
        </g>)}
        {aP.length > 0 && <path d={`${smoothPath(aP)} L ${aP[N-1][0]},${PAD.top + cH} L ${aP[0][0]},${PAD.top + cH} Z`} fill={C.purple} fillOpacity={.07} />}
        <path d={smoothPath(kP)} fill="none" stroke={C.blue}   strokeWidth={1.75} />
        <path d={smoothPath(aP)} fill="none" stroke={C.purple} strokeWidth={1.75} />
        {kP.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={hov === i ? 4 : 2.5} fill={hov === i ? "#fff" : C.blue}   stroke={C.blue}   strokeWidth={1.5} />)}
        {aP.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={hov === i ? 4 : 2.5} fill={hov === i ? "#fff" : C.purple} stroke={C.purple} strokeWidth={1.5} />)}
        {sorted.map((m, i) => <text key={m.date} x={xOf(i)} y={H - 4} textAnchor="middle" fontSize={8} fill={C.text3}>{fmtShort(m.date)}</text>)}
        {h && hx !== null && (() => {
          const tw = 118; const tx = hx + 10 + tw > W - PAD.right ? hx - 10 - tw : hx + 10;
          return <g>
            <line x1={hx} y1={PAD.top} x2={hx} y2={PAD.top + cH} stroke={C.text} strokeWidth={1} strokeOpacity={.15} strokeDasharray="3 3" />
            <rect x={tx} y={PAD.top + 2} width={tw} height={48} rx={5} fill={C.text} fillOpacity={.9} />
            <text x={tx+7} y={PAD.top+14} fontSize={9}   fill="#F8FAFC" fontWeight="600">{fmtDate(h.date)}</text>
            <text x={tx+7} y={PAD.top+27} fontSize={8.5} fill="#93C5FD">Kiosk Ø {CHF(h.kiosk_avg)}</text>
            <text x={tx+7} y={PAD.top+40} fontSize={8.5} fill="#C4B5FD">App Ø {CHF(h.app_avg)}</text>
          </g>;
        })()}
      </svg>
    </div>
  );
}

function StackedRevenueChart({ matches, t }: { matches: Match[]; t: T }) {
  const [hov, setHov] = useState<string | null>(null);
  const sorted = [...matches].sort((a, b) => a.date.localeCompare(b.date));
  const maxR = Math.max(...sorted.map(m => m.revenue), 1);
  const BH = 68;
  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14, flexWrap: "wrap", gap: 8 }}>
        <ChartLabel>{t.stackedTitle}</ChartLabel>
        <div style={{ display: "flex", gap: 14, fontSize: 11, color: C.text2 }}>
          {([[C.blue, t.kioskLabel], [C.purple, t.appLabel], [C.pink, t.frauenLabel]] as [string, string][]).map(([c, l]) => (
            <span key={l} style={{ display: "flex", alignItems: "center", gap: 5 }}>
              <span style={{ width: l === t.frauenLabel ? 10 : 10, height: l === t.frauenLabel ? 10 : 10, borderRadius: l === t.frauenLabel ? 5 : 2, background: c, display: "inline-block", opacity: l === t.frauenLabel ? .45 : 1 }} />
              {l}
            </span>
          ))}
        </div>
      </div>
      <div style={{ display: "flex", alignItems: "flex-end", gap: 5, height: BH + 42 }}>
        {sorted.map(m => {
          const tH = Math.round(m.revenue / maxR * BH);
          const kH = Math.round(tH * m.kiosk_pct / 100);
          const aH = tH - kH;
          const on = hov === m.date;
          const fr = isFrauen(m.date);
          return (
            <div key={m.date} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 3, cursor: "default", position: "relative" }}
              onMouseEnter={() => setHov(m.date)} onMouseLeave={() => setHov(null)}>
              {on && (
                <div style={{
                  position: "absolute", bottom: BH + 32, left: "50%", transform: "translateX(-50%)",
                  background: C.text, color: "#fff", borderRadius: 6, padding: "4px 8px",
                  fontSize: 10, pointerEvents: "none", zIndex: 10, whiteSpace: "nowrap",
                  boxShadow: "0 2px 8px rgba(0,0,0,.12)",
                }}>
                  {CHF(m.revenue)}{fr ? ` · ${t.frauenLabel}` : ""}
                </div>
              )}
              <div style={{ width: "100%", display: "flex", flexDirection: "column" }}>
                <div style={{ height: aH, background: on ? "#7C3AED" : C.purple, minHeight: aH > 0 ? 2 : 0,
                  borderRadius: aH > 0 ? "3px 3px 0 0" : 0, transition: "background .1s",
                  outline: fr ? `2px solid ${C.pink}` : "none", outlineOffset: -1 }} />
                <div style={{ height: kH, background: on ? "#1D4ED8" : C.blue, minHeight: kH > 0 ? 2 : 0,
                  borderRadius: aH === 0 ? "3px 3px 0 0" : 0, transition: "background .1s" }} />
              </div>
              <div style={{ fontSize: 9, color: fr ? C.pink : C.text3, textAlign: "center", lineHeight: 1.3, fontWeight: fr ? 600 : 400 }}>
                {fmtShort(m.date)}{fr && <div style={{ fontSize: 8 }}>♀</div>}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

// ── Match Table ───────────────────────────────────────────────────────────────

function MatchTable({ matches, avgRevenue, t }: { matches: Match[]; avgRevenue: number; t: T }) {
  const [openMap, setOpenMap] = useState<Record<string, boolean>>({});
  const [hovRow,  setHovRow]  = useState<string | null>(null);
  const toggle = (d: string) => setOpenMap(m => ({ ...m, [d]: !m[d] }));
  const sorted = [...matches].sort((a, b) => b.date.localeCompare(a.date));
  const COLS = "110px 50px 120px 72px 90px 1fr 36px 32px";

  return (
    <div style={{ border: `1px solid ${C.border}`, borderRadius: 10, overflow: "hidden" }}>
      {/* Header */}
      <div style={{ display: "grid", gridTemplateColumns: COLS, padding: "9px 16px", background: C.surface, borderBottom: `1px solid ${C.border}` }}>
        {[t.datum, t.tag, t.umsatz, t.orders, t.avgOrderValue, t.kanal, "", ""].map((h, i) => (
          <span key={i} style={{ fontSize: 11, color: C.text3, fontWeight: 600, letterSpacing: ".04em", textTransform: "uppercase" }}>{h}</span>
        ))}
      </div>

      {sorted.map((m, idx) => {
        const isOpen = openMap[m.date] ?? false;
        const isHov  = hovRow === m.date && !isOpen;
        const fr     = isFrauen(m.date);
        const delta  = m.revenue - avgRevenue;
        const maxBR  = Math.max(...Object.values(m.by_box).map(b => b.revenue), 1);

        return (
          <div key={m.date} style={{ borderBottom: idx < sorted.length - 1 ? `1px solid ${C.border}` : "none" }}>
            {/* Row */}
            <div
              onClick={() => toggle(m.date)}
              onMouseEnter={() => setHovRow(m.date)}
              onMouseLeave={() => setHovRow(null)}
              style={{
                display: "grid", gridTemplateColumns: COLS,
                padding: "11px 16px", cursor: "pointer", alignItems: "center",
                background: isOpen ? C.surface : isHov ? C.surfaceHv : C.bg,
                transition: "background .1s",
              }}
            >
              <span style={{ fontSize: 13, fontWeight: 600, color: C.text, ...NUM }}>{fmtShort(m.date)}</span>
              <span style={{ fontSize: 12, color: C.text3 }}>{m.weekday.slice(0, 2)}</span>
              <div>
                <div style={{ fontSize: 13, fontWeight: 600, color: C.text, ...NUM }}>{CHF(m.revenue)}</div>
                <div style={{ fontSize: 10, color: delta >= 0 ? C.green : C.red, ...NUM }}>
                  {delta >= 0 ? "+" : ""}{CHF(delta)}
                </div>
              </div>
              <span style={{ fontSize: 13, color: C.text2, ...NUM }}>{m.orders}</span>
              <span style={{ fontSize: 13, color: C.text2, ...NUM }}>{CHF(m.avg_order)}</span>
              {/* Channel split bar */}
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <div style={{ flex: 1, height: 5, background: C.border, borderRadius: 3, overflow: "hidden", position: "relative" }}>
                  <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${m.kiosk_pct}%`, background: C.blue, borderRadius: 3 }} />
                </div>
                <span style={{ fontSize: 10, color: C.text3, whiteSpace: "nowrap", width: 66, ...NUM }}>
                  {m.kiosk_pct}% · {m.app_pct}%
                </span>
              </div>
              {fr
                ? <Badge color={C.pink}  bg="#FDF2F8">F</Badge>
                : <Badge color={C.blue}  bg="#EFF6FF">M</Badge>
              }
              <Chevron open={isOpen} />
            </div>

            {/* Expanded detail */}
            {isOpen && (
              <div style={{ padding: "16px 20px", background: C.surface, borderTop: `1px solid ${C.border}` }}>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))", gap: 20 }}>

                  {/* Box breakdown */}
                  <div>
                    <div style={{ fontSize: 11, color: C.text3, fontWeight: 600, letterSpacing: ".05em", textTransform: "uppercase", marginBottom: 10 }}>{t.revenuePerBox}</div>
                    <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
                      {Object.entries(m.by_box).map(([box, stat]) => (
                        <div key={box} style={{ display: "flex", gap: 8, alignItems: "center" }}>
                          <span style={{ fontSize: 11, fontWeight: 600, width: 50, color: BOX_COLORS[box] ?? C.text3, flexShrink: 0 }}>
                            {BOX_SHORT[box] ?? box}
                          </span>
                          <div style={{ flex: 1, height: 4, background: C.border, borderRadius: 3, overflow: "hidden" }}>
                            <div style={{ height: "100%", width: `${maxBR > 0 ? stat.revenue / maxBR * 100 : 0}%`, background: BOX_COLORS[box] ?? C.text3, borderRadius: 3 }} />
                          </div>
                          <span style={{ fontSize: 11, width: 76, textAlign: "right", flexShrink: 0, ...NUM }}>{CHF(stat.revenue)}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Channel detail */}
                  <div>
                    <div style={{ fontSize: 11, color: C.text3, fontWeight: 600, letterSpacing: ".05em", textTransform: "uppercase", marginBottom: 10 }}>{t.channelSplit}</div>
                    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                      {[
                        { label: "Kiosk", orders: m.kiosk_orders, pct: m.kiosk_pct, avg: m.kiosk_avg, color: C.blue   },
                        { label: "App",   orders: m.app_orders,   pct: m.app_pct,   avg: m.app_avg,   color: C.purple },
                      ].map(ch => (
                        <div key={ch.label}>
                          <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 3 }}>
                            <span style={{ fontSize: 12, fontWeight: 600, color: ch.color, width: 44 }}>{ch.label}</span>
                            <div style={{ flex: 1, height: 4, background: C.border, borderRadius: 3, overflow: "hidden" }}>
                              <div style={{ height: "100%", width: `${ch.pct}%`, background: ch.color, borderRadius: 3 }} />
                            </div>
                            <span style={{ fontSize: 11, color: C.text2, width: 30, textAlign: "right", ...NUM }}>{ch.pct}%</span>
                          </div>
                          <div style={{ fontSize: 11, color: C.text3, paddingLeft: 52, ...NUM }}>
                            {ch.orders} {t.ordersShort} · Ø {CHF(ch.avg)}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Peak + Sparkline */}
                  <div>
                    <div style={{ fontSize: 11, color: C.text3, fontWeight: 600, letterSpacing: ".05em", textTransform: "uppercase", marginBottom: 10 }}>{t.peakHour}</div>
                    {m.peak_hour !== null
                      ? <>
                        <div style={{ fontSize: 28, fontWeight: 700, color: C.amber, lineHeight: 1, ...NUM }}>{m.peak_hour}:00</div>
                        <div style={{ fontSize: 11, color: C.text3, marginTop: 3 }}>{t.peakOrders(m.peak_hour_orders)}</div>
                      </>
                      : <div style={{ color: C.text3 }}>–</div>
                    }
                    {m.timeline.length > 1 && (
                      <div style={{ display: "flex", alignItems: "flex-end", gap: 2, height: 24, marginTop: 12 }}>
                        {(() => {
                          const maxO = Math.max(...m.timeline.map(tl => tl.orders), 1);
                          return m.timeline.map(tl => (
                            <div key={tl.hour} style={{ flex: 1 }}>
                              <div style={{ height: `${Math.round(tl.orders / maxO * 20)}px`, background: tl.hour === m.peak_hour ? C.amber : C.border, borderRadius: "2px 2px 0 0" }} />
                            </div>
                          ));
                        })()}
                      </div>
                    )}
                  </div>

                  {/* Top products */}
                  {m.top_products.length > 0 && (
                    <div>
                      <div style={{ fontSize: 11, color: C.text3, fontWeight: 600, letterSpacing: ".05em", textTransform: "uppercase", marginBottom: 10 }}>{t.topProducts}</div>
                      <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
                        {m.top_products.map((p, i) => (
                          <div key={p.name} style={{ display: "flex", alignItems: "center", gap: 8 }}>
                            <span style={{ fontSize: 11, color: C.text3, width: 16, flexShrink: 0 }}>{i + 1}.</span>
                            <span style={{ fontSize: 12, color: C.text, flex: 1 }}>{p.name}</span>
                            <span style={{ fontSize: 11, color: C.text3, ...NUM }}>{p.qty}×</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}

// ── Main Dashboard ─────────────────────────────────────────────────────────────

export function YBSeasonDashboard({ data }: { data: YBDashboardData }) {
  const { matches, season, errors } = data;
  const [lang, setLang] = useState<Lang>("de");
  const t = TRANSLATIONS[lang];

  if (!matches.length) {
    return <div style={{ padding: 24, color: C.red, fontFamily: FONT }}>{t.noData}</div>;
  }

  const vm = matches.filter(m => m.revenue > 0);
  const sorted = [...vm].sort((a, b) => a.date.localeCompare(b.date));
  const N = sorted.length;

  const worstVis    = vm.reduce((a, m) => m.revenue < a.revenue ? m : a, vm[0] ?? season.worst_match as unknown as Match);
  const half        = Math.ceil(N / 2);
  const appGrowth   = (sorted.slice(half).reduce((s, m) => s + m.app_pct, 0) / Math.max(N - half, 1))
                    - (sorted.slice(0, half).reduce((s, m) => s + m.app_pct, 0) / half);
  const skAvg       = sorted.reduce((s, m) => s + m.kiosk_avg, 0) / N;
  const saAvg       = sorted.reduce((s, m) => s + m.app_avg,   0) / N;
  const aovLift     = skAvg > 0 ? (saAvg - skAvg) / skAvg * 100 : 0;
  const kioskRev    = vm.reduce((s, m) => s + m.revenue * m.kiosk_pct / 100, 0);
  const appRev      = vm.reduce((s, m) => s + m.revenue * m.app_pct   / 100, 0);
  const kioskOrd    = vm.reduce((s, m) => s + m.kiosk_orders, 0);
  const appOrd      = vm.reduce((s, m) => s + m.app_orders,   0);
  const consistency = stdConsistency(vm);

  const frMs = vm.filter(m => isFrauen(m.date));
  const mMs  = vm.filter(m => !isFrauen(m.date));
  const gStat = (ms: Match[]) => {
    if (!ms.length) return { avgRev: 0, avgOrd: 0, kioskPct: 0, appPct: 0, score: 0, kioskRev: 0, appRev: 0 };
    const avgRev = ms.reduce((s, m) => s + m.revenue, 0) / ms.length;
    return {
      avgRev,
      avgOrd:   Math.round(ms.reduce((s, m) => s + m.orders, 0) / ms.length),
      kioskPct: Math.round(ms.reduce((s, m) => s + m.kiosk_pct, 0) / ms.length),
      appPct:   Math.round(ms.reduce((s, m) => s + m.app_pct,   0) / ms.length),
      score:    stdConsistency(ms),
      kioskRev: ms.reduce((s, m) => s + m.revenue * m.kiosk_pct / 100, 0),
      appRev:   ms.reduce((s, m) => s + m.revenue * m.app_pct   / 100, 0),
    };
  };
  const fS = gStat(frMs), mS = gStat(mMs);

  return (
    <div style={{ padding: "24px 0", display: "flex", flexDirection: "column", gap: 28, fontFamily: FONT }}>

      {/* ── Header ── */}
      <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
        <img src="https://upload.wikimedia.org/wikipedia/de/thumb/b/bc/BSC_Young_Boys_Logo.svg/120px-BSC_Young_Boys_Logo.svg.png"
          alt="YB" style={{ width: 40, height: 40, objectFit: "contain" }}
          onError={e => (e.currentTarget.style.display = "none")} />
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: 20, fontWeight: 700, color: C.text, letterSpacing: "-0.02em" }}>BSC Young Boys</div>
          <div style={{ fontSize: 12, color: C.text3 }}>{t.matchCount(season.match_count)}</div>
        </div>
        <LangToggle lang={lang} onChange={setLang} />
      </div>

      {/* ── Summary strip ── */}
      <div style={{ display: "flex", gap: 0, background: C.surface, borderRadius: 10, border: `1px solid ${C.border}`, overflow: "hidden" }}>
        {[
          { label: t.totalRevenue,    value: CHF(season.total_revenue) },
          { label: t.totalOrders,     value: season.total_orders.toLocaleString() },
          { label: t.avgRevenueMatch, value: CHF(season.avg_revenue_per_match) },
          { label: t.kioskShare,      value: `${season.kiosk_pct}%` },
          { label: "App",             value: `${season.app_pct}%` },
        ].map((item, i, arr) => (
          <div key={item.label} style={{
            flex: 1, padding: "14px 18px",
            borderRight: i < arr.length - 1 ? `1px solid ${C.border}` : "none",
          }}>
            <div style={{ fontSize: 10, color: C.text3, textTransform: "uppercase", letterSpacing: ".04em", fontWeight: 500, marginBottom: 4 }}>{item.label}</div>
            <div style={{ fontSize: 16, fontWeight: 600, color: C.text, ...NUM }}>{item.value}</div>
          </div>
        ))}
      </div>

      {errors.length > 0 && (
        <div style={{ background: "#FEF2F2", border: "1px solid #FECACA", borderRadius: 8, padding: "10px 14px", fontSize: 12, color: C.red }}>
          {errors.join(" · ")}
        </div>
      )}

      {/* ── Season KPIs ── */}
      <Section title={t.seasonOverview}>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(148px, 1fr))", gap: 10 }}>
          <KpiTile label={t.totalRevenue}    value={CHF(season.total_revenue)}         sub={t.matchCount(season.match_count)} />
          <KpiTile label={t.avgRevenueMatch} value={CHF(season.avg_revenue_per_match)} />
          <KpiTile label={t.totalOrders}     value={season.total_orders.toLocaleString()} sub={t.avgOrderSub(CHF(season.avg_order_value))} />
          <KpiTile label={t.bestMatch}       value={CHF(season.best_match.revenue)}    sub={`${fmtShort(season.best_match.date)} · ${season.best_match.weekday}`} accent={C.green} trend="up" />
          <KpiTile label={t.worstMatch}      value={CHF(worstVis?.revenue ?? 0)}       sub={worstVis ? `${fmtShort(worstVis.date)} · ${worstVis.weekday}` : "–"} accent={C.red} trend="down" />
          <KpiTile label={t.consistency}     value={`${consistency}/100`}              sub={t.consistencySub(consistency)} trend={consistency >= 70 ? "up" : "neutral"} />
        </div>
      </Section>

      {/* ── Channel Performance ── */}
      <Section title={t.channelOverview}>
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {/* Channel cards */}
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
            {[
              { label: t.kioskLabel, orders: kioskOrd, revenue: kioskRev, aov: skAvg, share: season.kiosk_pct, color: C.blue,   bg: "#EFF6FF", border: "#BFDBFE" },
              { label: t.appLabel,   orders: appOrd,   revenue: appRev,   aov: saAvg, share: season.app_pct,   color: C.purple, bg: "#F5F3FF", border: "#DDD6FE" },
            ].map(ch => (
              <div key={ch.label} style={{ background: ch.bg, border: `1px solid ${ch.border}`, borderRadius: 10, padding: "14px 16px" }}>
                <div style={{ fontSize: 13, fontWeight: 600, color: ch.color, marginBottom: 12 }}>{ch.label}</div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                  {[
                    { l: t.chRevenue, v: CHF(ch.revenue) },
                    { l: t.chShare,   v: `${ch.share}%` },
                    { l: t.chOrders,  v: ch.orders.toLocaleString() },
                    { l: t.chAov,     v: CHF(ch.aov) },
                  ].map(r => (
                    <div key={r.l}>
                      <div style={{ fontSize: 10, color: C.text3, textTransform: "uppercase", letterSpacing: ".04em", fontWeight: 500 }}>{r.l}</div>
                      <div style={{ fontSize: 15, fontWeight: 600, color: C.text, ...NUM }}>{r.v}</div>
                    </div>
                  ))}
                </div>
                <div style={{ marginTop: 10 }}>
                  <MiniBar pct={ch.share} color={ch.color} />
                </div>
              </div>
            ))}
          </div>
          {/* Channel KPI row */}
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(148px, 1fr))", gap: 10 }}>
            <KpiTile label={t.kioskShare}   value={`${season.kiosk_pct}%`}       sub={t.appShareSub(season.app_pct)} />
            <KpiTile label={t.appGrowth}    value={`${appGrowth >= 0 ? "+" : ""}${appGrowth.toFixed(1)} PP`}
              sub={t.appGrowthSub(appGrowth)} trend={appGrowth >= 0 ? "up" : "down"} />
            <KpiTile label={t.aovLift}      value={`${aovLift >= 0 ? "+" : ""}${aovLift.toFixed(1)}%`}
              sub={t.aovLiftSub(aovLift)} trend={aovLift >= 0 ? "up" : "down"} />
            <KpiTile label="Kiosk Ø" value={CHF(skAvg)} accent={C.blue}   />
            <KpiTile label="App Ø"   value={CHF(saAvg)} accent={C.purple} />
          </div>
        </div>
      </Section>

      {/* ── Frauen vs Männer ── */}
      {frMs.length > 0 && mMs.length > 0 && (
        <Section title={t.matchTypeOverview}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
            {[
              { label: `${t.frauenLabel}`, count: frMs.length, s: fS, color: C.pink,  bg: "#FDF2F8", border: "#FBCFE8" },
              { label: `${t.männerLabel}`, count: mMs.length,  s: mS, color: C.blue,  bg: "#EFF6FF", border: "#BFDBFE" },
            ].map(({ label, count, s, color, bg, border }) => (
              <div key={label} style={{ background: bg, border: `1px solid ${border}`, borderRadius: 10, padding: "14px 16px" }}>
                <div style={{ display: "flex", alignItems: "baseline", gap: 8, marginBottom: 12 }}>
                  <span style={{ fontSize: 13, fontWeight: 600, color }}>{label}</span>
                  <span style={{ fontSize: 11, color: C.text3 }}>{count} Matches</span>
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                  {[
                    { l: t.avgRevenueMatch, v: CHF(s.avgRev) },
                    { l: t.orders,          v: `Ø ${s.avgOrd}` },
                    { l: `${t.kioskLabel} / ${t.appLabel}`, v: `${s.kioskPct}% / ${s.appPct}%` },
                    { l: t.consistency,     v: `${s.score}/100` },
                  ].map(r => (
                    <div key={r.l}>
                      <div style={{ fontSize: 10, color: C.text3, textTransform: "uppercase", letterSpacing: ".04em", fontWeight: 500 }}>{r.l}</div>
                      <div style={{ fontSize: 14, fontWeight: 600, color: C.text, ...NUM }}>{r.v}</div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* ── Charts ── */}
      <Section title="Charts">
        <div style={{ display: "flex", flexDirection: "column", gap: 28 }}>
          <div style={{ background: C.bg, border: `1px solid ${C.border}`, borderRadius: 12, padding: "18px 20px" }}>
            <StackedRevenueChart matches={vm} t={t} />
          </div>
          {N > 1 && (
            <div style={{ background: C.bg, border: `1px solid ${C.border}`, borderRadius: 12, padding: "18px 20px" }}>
              <ChannelAreaChart matches={vm} t={t} />
            </div>
          )}
          {N > 1 && (
            <div style={{ background: C.bg, border: `1px solid ${C.border}`, borderRadius: 12, padding: "18px 20px" }}>
              <AovLineChart matches={vm} t={t} />
            </div>
          )}
        </div>
      </Section>

      {/* ── Top Products ── */}
      {season.top_products_overall?.length > 0 && (
        <Section title={t.topProducts}>
          <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
            {season.top_products_overall.map((p, i) => {
              const maxQ = season.top_products_overall[0].qty;
              return (
                <div key={p.name} style={{ display: "flex", alignItems: "center", gap: 12, padding: "8px 12px", borderRadius: 8, background: C.surface, border: `1px solid ${C.border}` }}>
                  <span style={{ fontSize: 11, color: C.text3, width: 20, flexShrink: 0 }}>{i + 1}.</span>
                  <span style={{ fontSize: 13, fontWeight: 500, color: C.text, flex: 1 }}>{p.name}</span>
                  <div style={{ width: 100 }}>
                    <MiniBar pct={p.qty / maxQ * 100} color={C.amber} />
                  </div>
                  <span style={{ fontSize: 12, color: C.text2, width: 44, textAlign: "right", ...NUM }}>{p.qty}×</span>
                </div>
              );
            })}
          </div>
        </Section>
      )}

      {/* ── Matches ── */}
      <Section title={t.allMatches}>
        <MatchTable matches={vm} avgRevenue={season.avg_revenue_per_match} t={t} />
      </Section>

    </div>
  );
}
