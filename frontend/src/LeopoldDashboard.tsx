import React from "react";

interface PaymentMethod { method: string; count: number }
interface Product { name: string; qty: number }
interface HourlyCount { hour: number; count: number }
interface DailyEntry { date: string; revenue: number; orders: number }

interface DeviceBucket {
  order_count: number;
  revenue: number;
  avg_basket: number;
  median_basket: number;
  payment_methods: PaymentMethod[];
  top_products: Product[];
  hourly: HourlyCount[];
}

export interface LeopoldDashboardData {
  period: { start: string; end: string };
  total_orders: number;
  total_revenue: number;
  kiosk: DeviceBucket;
  handheld: DeviceBucket;
  other: DeviceBucket;
  daily_series: DailyEntry[];
  errors: string[];
}

const KIOSK_COLOR   = "#1A3A6B";
const HAND_COLOR    = "#0E7C5A";
const BG            = "#F8FAFC";
const CARD_BG       = "#FFFFFF";
const BORDER        = "#E2E8F0";
const TEXT          = "#0F172A";
const TEXT2         = "#64748B";
const FONT          = "-apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', system-ui, sans-serif";
const NUM: React.CSSProperties = { fontVariantNumeric: "tabular-nums", fontFeatureSettings: '"tnum"' };

const fmt = new Intl.NumberFormat("de-CH", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const fmtN = (n: number) => fmt.format(n);
const fmtI = (n: number) => n.toLocaleString("de-CH");
const PM_LABELS: Record<string, string> = {
  visa: "Visa", mastercard: "Mastercard", mc: "Mastercard", twint_pos: "TWINT", twint: "TWINT",
  cash: "Cash", unknown: "Unknown", zeropayment: "Zero Payment", maestro: "Maestro",
  vpay: "V Pay", amex: "Amex", paypal: "PayPal",
};
const pmLabel = (s: string) => PM_LABELS[s.toLowerCase()] ?? s.charAt(0).toUpperCase() + s.slice(1);

function StatCard({ label, value, sub, color }: { label: string; value: string; sub?: string; color?: string }) {
  return (
    <div style={{
      background: CARD_BG, border: `1px solid ${BORDER}`, borderRadius: 10,
      padding: "16px 20px", flex: 1, minWidth: 140,
    }}>
      <div style={{ fontSize: 12, color: TEXT2, fontWeight: 600, marginBottom: 4, textTransform: "uppercase", letterSpacing: "0.05em" }}>{label}</div>
      <div style={{ fontSize: 20, fontWeight: 700, color: color ?? TEXT, ...NUM, whiteSpace: "nowrap" }}>{value}</div>
      {sub && <div style={{ fontSize: 12, color: TEXT2, marginTop: 2 }}>{sub}</div>}
    </div>
  );
}

function DevicePanel({ label, bucket, color }: { label: string; bucket: DeviceBucket; color: string }) {
  const maxProd = Math.max(1, ...bucket.top_products.map(p => p.qty));
  const maxPm = Math.max(1, ...bucket.payment_methods.map(p => p.count));
  const maxHour = Math.max(1, ...bucket.hourly.map(h => h.count));
  const totalPm = bucket.payment_methods.reduce((s, p) => s + p.count, 0) || 1;

  return (
    <div style={{ background: CARD_BG, border: `2px solid ${color}`, borderRadius: 12, padding: "20px 24px", flex: 1, minWidth: 320 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 18 }}>
        <div style={{ width: 10, height: 10, borderRadius: "50%", background: color }} />
        <span style={{ fontWeight: 700, fontSize: 17, color: TEXT }}>{label}</span>
      </div>

      <div style={{ display: "flex", gap: 12, marginBottom: 20, flexWrap: "wrap" }}>
        <StatCard label="Orders" value={fmtI(bucket.order_count)} color={color} />
        <StatCard label="Revenue" value={`CHF ${fmtN(bucket.revenue)}`} color={color} />
        <StatCard label="Avg Basket" value={`CHF ${fmtN(bucket.avg_basket)}`} sub={`Median CHF ${fmtN(bucket.median_basket)}`} />
      </div>

      {/* Payment Methods — always 6 rows so Top Products aligns across both panels */}
      <div style={{ marginBottom: 20 }}>
        <div style={{ fontWeight: 700, fontSize: 13, color: TEXT, marginBottom: 10 }}>Payment Methods</div>
        {Array.from({ length: 6 }, (_, i) => bucket.payment_methods[i] ?? null).map((pm, i) => (
          <div key={pm?.method ?? `__empty_${i}`} style={{ marginBottom: 7, visibility: pm ? "visible" : "hidden" }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, color: TEXT, marginBottom: 3 }}>
              <span>{pm ? pmLabel(pm.method) : "—"}</span>
              <span style={{ ...NUM }}>{pm ? `${pm.count} (${Math.round(pm.count / totalPm * 100)}%)` : "—"}</span>
            </div>
            <div style={{ background: BORDER, borderRadius: 4, height: 6 }}>
              <div style={{ background: color, borderRadius: 4, height: 6, width: pm ? `${pm.count / maxPm * 100}%` : "0%", transition: "width 0.4s" }} />
            </div>
          </div>
        ))}
      </div>

      {/* Hourly Distribution */}
      <div style={{ marginBottom: 20 }}>
        <div style={{ fontWeight: 700, fontSize: 13, color: TEXT, marginBottom: 10 }}>Orders by Hour</div>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 2, height: 60 }}>
          {bucket.hourly.map(h => (
            <div key={h.hour} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center" }}>
              <div title={`${h.hour}:00 — ${h.count} orders`} style={{
                background: h.count > 0 ? color : BORDER,
                borderRadius: "2px 2px 0 0",
                width: "100%",
                height: `${Math.max(2, h.count / maxHour * 52)}px`,
                opacity: h.count > 0 ? 0.9 : 0.4,
                transition: "height 0.3s",
              }} />
              {h.hour % 4 === 0 && (
                <div style={{ fontSize: 9, color: TEXT2, marginTop: 2 }}>{h.hour}</div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Top Products */}
      <div>
        <div style={{ fontWeight: 700, fontSize: 13, color: TEXT, marginBottom: 10 }}>Top Products</div>
        {bucket.top_products.slice(0, 10).map((p, i) => (
          <div key={p.name} style={{ marginBottom: 6 }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, color: TEXT, marginBottom: 2 }}>
              <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", maxWidth: "75%" }}>
                {i + 1}. {p.name}
              </span>
              <span style={{ ...NUM, flexShrink: 0 }}>{fmtI(p.qty)}×</span>
            </div>
            <div style={{ background: BORDER, borderRadius: 3, height: 5 }}>
              <div style={{ background: color, borderRadius: 3, height: 5, width: `${p.qty / maxProd * 100}%`, opacity: 0.8 }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function DailySeries({ series }: { series: DailyEntry[] }) {
  if (series.length === 0) return null;
  const maxRev = Math.max(1, ...series.map(d => d.revenue));
  const maxOrd = Math.max(1, ...series.map(d => d.orders));
  const colW = Math.max(28, Math.min(60, Math.floor(900 / series.length)));

  return (
    <div style={{ background: CARD_BG, border: `1px solid ${BORDER}`, borderRadius: 12, padding: "20px 24px", marginTop: 20 }}>
      <div style={{ fontWeight: 700, fontSize: 15, color: TEXT, marginBottom: 16 }}>Daily Trend</div>
      <div style={{ overflowX: "auto" }}>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 4, minWidth: series.length * (colW + 4), height: 120 }}>
          {series.map(d => (
            <div key={d.date} style={{ width: colW, display: "flex", flexDirection: "column", alignItems: "center", gap: 2 }}>
              <div title={`${d.date}: CHF ${fmtN(d.revenue)} / ${d.orders} orders`} style={{
                width: "100%",
                height: `${Math.max(4, d.revenue / maxRev * 100)}px`,
                background: `linear-gradient(to top, ${KIOSK_COLOR}, #3B82F6)`,
                borderRadius: "3px 3px 0 0",
                opacity: 0.85,
              }} />
            </div>
          ))}
        </div>
        <div style={{ display: "flex", gap: 4, minWidth: series.length * (colW + 4), marginTop: 4 }}>
          {series.map(d => (
            <div key={d.date} style={{ width: colW, fontSize: 9, color: TEXT2, textAlign: "center", overflow: "hidden" }}>
              {d.date.slice(5)}
            </div>
          ))}
        </div>
        <div style={{ display: "flex", gap: 4, minWidth: series.length * (colW + 4), marginTop: 8 }}>
          {series.map(d => (
            <div key={d.date} style={{ width: colW, fontSize: 9, color: TEXT2, textAlign: "center", ...NUM }}>
              {d.orders}
            </div>
          ))}
        </div>
        <div style={{ fontSize: 10, color: TEXT2, marginTop: 6 }}>
          Bar height = Revenue · Number below = Order count
        </div>
      </div>
    </div>
  );
}

export function LeopoldDashboard({ data }: { data: LeopoldDashboardData }) {
  const kioskShare = data.total_orders > 0 ? Math.round(data.kiosk.order_count / data.total_orders * 100) : 0;
  const handShare  = data.total_orders > 0 ? Math.round(data.handheld.order_count / data.total_orders * 100) : 0;
  const kioskRevShare = data.total_revenue > 0 ? Math.round(data.kiosk.revenue / data.total_revenue * 100) : 0;
  const handRevShare  = data.total_revenue > 0 ? Math.round(data.handheld.revenue / data.total_revenue * 100) : 0;

  return (
    <div style={{ fontFamily: FONT, background: BG, padding: "24px 20px", borderRadius: 14 }}>
      {/* Header */}
      <div style={{ marginBottom: 20 }}>
        <div style={{ fontWeight: 800, fontSize: 22, color: TEXT }}>Leopold, Saas – Device Dashboard</div>
        <div style={{ fontSize: 13, color: TEXT2, marginTop: 4 }}>
          {data.period.start?.slice(0, 10)} to {data.period.end?.slice(0, 10)}
        </div>
      </div>

      {/* Summary row */}
      <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginBottom: 20 }}>
        <StatCard label="Total Orders" value={fmtI(data.total_orders)} />
        <StatCard label="Total Revenue" value={`CHF ${fmtN(data.total_revenue)}`} />
        <StatCard label="KIOSK Share" value={`${kioskShare}%`} sub={`${fmtI(data.kiosk.order_count)} orders`} color={KIOSK_COLOR} />
        <StatCard label="Handheld Share" value={`${handShare}%`} sub={`${fmtI(data.handheld.order_count)} orders`} color={HAND_COLOR} />
        <StatCard label="KIOSK Revenue" value={`${kioskRevShare}%`} sub={`CHF ${fmtN(data.kiosk.revenue)}`} color={KIOSK_COLOR} />
        <StatCard label="Handheld Revenue" value={`${handRevShare}%`} sub={`CHF ${fmtN(data.handheld.revenue)}`} color={HAND_COLOR} />
      </div>

      {/* Split bar */}
      <div style={{ background: CARD_BG, border: `1px solid ${BORDER}`, borderRadius: 10, padding: "14px 20px", marginBottom: 20 }}>
        <div style={{ fontSize: 12, color: TEXT2, fontWeight: 600, marginBottom: 8 }}>Order Split</div>
        <div style={{ display: "flex", borderRadius: 6, overflow: "hidden", height: 20 }}>
          <div title={`KIOSK: ${kioskShare}%`} style={{ background: KIOSK_COLOR, width: `${kioskShare}%`, transition: "width 0.5s" }} />
          <div title={`Handheld: ${handShare}%`} style={{ background: HAND_COLOR, width: `${handShare}%`, transition: "width 0.5s" }} />
          {data.other.order_count > 0 && <div style={{ background: "#94A3B8", flex: 1 }} />}
        </div>
        <div style={{ display: "flex", gap: 20, marginTop: 8, fontSize: 12 }}>
          <span style={{ color: KIOSK_COLOR, fontWeight: 700 }}>■ KIOSK {kioskShare}%</span>
          <span style={{ color: HAND_COLOR, fontWeight: 700 }}>■ Handheld {handShare}%</span>
          {data.other.order_count > 0 && <span style={{ color: "#94A3B8" }}>■ Other {100 - kioskShare - handShare}%</span>}
        </div>
      </div>

      {/* Device panels */}
      <div style={{ display: "flex", gap: 20, flexWrap: "wrap", alignItems: "flex-start" }}>
        <DevicePanel label="KIOSK" bucket={data.kiosk} color={KIOSK_COLOR} />
        <DevicePanel label="Handheld" bucket={data.handheld} color={HAND_COLOR} />
      </div>

      {/* Daily chart */}
      <DailySeries series={data.daily_series} />

      {/* Errors */}
      {data.errors.length > 0 && (
        <div style={{ marginTop: 16, padding: "12px 16px", background: "#FEF2F2", border: "1px solid #FCA5A5", borderRadius: 8, fontSize: 12, color: "#991B1B" }}>
          <strong>Errors:</strong> {data.errors.slice(0, 5).join(" | ")}
        </div>
      )}
    </div>
  );
}
