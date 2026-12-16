from __future__ import annotations

import json as _json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from io import BytesIO
from itertools import combinations as _combinations
from typing import Any, DefaultDict, Dict, Iterable, List, Tuple

import httpx
from openpyxl import Workbook
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter
from openpyxl.styles import Alignment, Font, PatternFill

from .models import ProgressEvent, RunRequest
from .service import _build_headers, _handle_response, _refresh_access_token, _resolve_backoffice


KITCHEN_REUNION_BRANCHES = {
    "7302bb40a44f4efa816524e20a8f186a": "Kitchen Reunion - Welle 7",
    "eab690581d2a4ca0a793c212ff3ab58f": "Shoppyland, Schoenbuehl",
    "796a0ca675b44eafa46649a40c59bfd5": "Shoppy Tivoli, Thai Wok",
    "a3b12f0836f14011a28c81a7057cf4f9": "Shoppy Tivoli, Guapo Mexicano",
    "ae14f5980672453192b492ea7ed42092": "Mall Of Switzerland",
    "a863fcd8c4034bcdb843d9354ac2f0b4": "Stueckipark",
}

LAAX_BRANCHES = {
    "5d2a98c8dc504b3abebd425dc797e59c": "Camino MA",
    "9f66bc2e05d54fb6bba79ec20f73d64f": "Piazza Cafedeli",
    "e6e1779fcfe14b41993768a8e3f31536": "Segneshütte",
    "2e6398772566478e91f35f46c3561675": "Ella",
    "4a16b0f8e78c4a59b17e21fc857180ff": "Restaurant Ikigai",
    "8b998652fb4c475e8b8e7795b6aac013": "Burgers",
    "9195daaea11f4e46b5dd73caab9ba300": "Camino Take Away",
    "f30b0a0bc14047a3a727b445b796a761": "Berghaus Nagens",
    "ed4cd315baa94f459fac120ec3a3556f": "Caffe NoName",
    "aeee5405317f45319a0b25250f6622bf": "Casa Veglia",
    "d3174f72a00e4ce794eef48b6ee9177a": "Elephant",
    "42d542e7781b452996644ba06ab920ae": "Freeride Base",
    "939eb35dc60d4e9da8f6131c2cee5da8": "Galaxy Restaurant",
    "125a85852d2041349b384371915128a2": "Legna Bar",
    "db58de2a787748139974d818f6d5cde6": "Satellite",
    "d4a6467a918541069a44820c9d04e69f": "Tega Miez",
    "bd0bbee5964644959667edfe051d8e33": "il Paun",
    "a11c487593ba460083706d451175ece1": "il Pup",
}

PIZZA_NATION_BRANCHES = {
    "768255ee372b42238e1e39aa3a6832da": "Pizza Nation Binz",
    "d41818219d6f44ed86daf77d65414c7f": "Pizza Nation Rosengasse",
}

VAPIANO_BRANCHES = {
    "b4ead0e87ce640fabad9ab5af4495e7b": "Vapiano",
}

BSC_YOUNG_BOYS_BRANCHES = {
    "def9d93fb54041d7a706d942cf443eb6": "BOX 6 - Pizza",
    "6829501dee31430ea7ad0e9fb8262939": "BOX 7 - Pommes",
    "d98039abca7944b3a62fe9837a560934": "BOX 8 - Grill",
    "e66ee55df56b410fa17175fc4296d291": "BOX 9 - Döner",
}

DADDY_FOOD_BRANCHES = {
    "0092f94414d0472397042367d60d36ca": "Daddy Food",
}

LEOPOLD_SAAS_BRANCHES = {
    "a76cb62be17d48d18926c58316da7707": "Leopold, Saas",
}

CRUSTOPIA_BRANCHES = {
    "c7011d48887d44948fd973e7bf119e71": "Crustopia KLG",
}

CAMPING_BAD_RAGAZ_BRANCHES = {
    "66f554266b5d4509b6a812872a21304a": "Camping Bad Ragaz",
}

MIT_UND_OHNE_BRANCHES = {
    "fe4dd6f70deb44bd8ad7faa81af4bae6": "Zürich HB",
    "2f2ebc14379b4ef8a71725fe01efc8c7": "Lochergut",
    "72162d828ea6447dab6d36ae9f4afdb0": "Luzern",
    "562d77a2f68b48e0a2b6b0bcbbc6b6a4": "St. Gallen",
    "d8b8e517c5e54d9797a8f278ae2a3d12": "Winterthur",
}

MANORA_BRANCHES = {
    "4fe989f8dd224c8da91e3105c01c711e": "Emmen",
}

BABUS_BAKERY_BRANCHES = {
    "6b1b06af796446bfb2214eb3253ba07d": "Theaterstrasse",
    "7a7ecfe31543426481953583b483a157": "Löwenstrasse",
}

NO_JUNK_BRANCHES = {
    "31dd93ee3a404d7f96f5eaa49ff78e8f": "No Junk",
}

MARU_BRANCHES = {
    "b765a2992da345689077792a96c39652": "MARU",
}

BURGERMEISTER_BRANCHES = {
    "1d470650037549598bfcd7030248ca20": "BM Kaserne",
    "e35ed51974f8463ab2a2f408fcd72151": "BM Altstetten",
    "b7443793591d4e4c93b58583f7c9083b": "BM Gerbergasse",
    "27eb7c620f774d0d81b0f93a6baad65c": "BM Enge",
    "d9c34c58a92e4872bd098283079d85a6": "BM Spisertor",
    "091b0b59c82c4d8397f04a7947c0dc38": "BM Claraplatz",
    "963321fc85c34f9ea55e0c2215a290a6": "BM Eschenvorstadt",
    "6e93fdc58b804263a0022e138d7785ce": "BM Escherwyss",
    "4a4c04f0556648809e8618b8afc0f4fb": "BM Langstrasse",
    "9b7ce726a94d4eac9e7fac8e891f2c7f": "BM Limmatplatz",
    "976ebb7656be460086d78f2fa1ce9772": "BM Oberdorf",
    "46cfdc648fb84c0bad5b40fe5e6f0bee": "BM Oerlikon",
    "142f98a760554108aba54c34c558fde7": "BM Winterthur",
    "cc11b60f418e4b2e8aaee8f05fa5d53e": "BM Bern",
}

# Combined lookup across all orgs that support the accounting export.
BRANCH_LABELS = {**KITCHEN_REUNION_BRANCHES, **LAAX_BRANCHES, **PIZZA_NATION_BRANCHES, **VAPIANO_BRANCHES, **BSC_YOUNG_BOYS_BRANCHES, **DADDY_FOOD_BRANCHES, **CRUSTOPIA_BRANCHES, **BURGERMEISTER_BRANCHES, **CAMPING_BAD_RAGAZ_BRANCHES, **MIT_UND_OHNE_BRANCHES, **MANORA_BRANCHES, **BABUS_BAKERY_BRANCHES, **NO_JUNK_BRANCHES, **LEOPOLD_SAAS_BRANCHES, **MARU_BRANCHES}

# Maps an organization id (as sent in the run request) to a human-readable
# label used in the summary sheet title.
ORG_LABELS = {
    "04675bce-b515-4eea-89d0-b74cf0db1bd5": "Kitchen Reunion",
    "d2723a46-6d95-4a46-ac92-8fbb64cba2ef": "LAAX",
    "ba38dceb-4221-455a-8fbe-610c63aa159f": "Pizza Nation",
    "1362514e-5f01-47e2-ac02-4d42e56abe2b": "Vapiano",
    "95e43289-85d5-49dd-8204-afe17c51a3ef": "BSC Young Boys",
    "611ec831-3e8d-44bb-8c16-fbc2bb1793ea": "Daddy Food",
    "83930a21-48d8-485c-9bcd-6f18b28806c6": "Crustopia KLG",
    "18e5cc72-301b-4d72-a744-6aecdee8b22e": "Camping Bad Ragaz",
    "78bfd85d-c01b-4bd0-8fb5-b1818e3280b6": "Mit & Ohne",
    "5d30f903-aac6-4b71-b166-2f95f0615c0f": "Manora",
    "d733c81e-408d-4ac4-a5e6-1c04e1744918": "Babus Bakery",
    "924dfe61-770d-4271-9079-3b323dc2e1a0": "No Junk",
    "bb44c6a1-4b47-465d-8ba1-bedf3e8ce7af": "Leopold, Saas",
    "81166f03-77b0-425e-b85d-842d5793a6e4": "MARU",
}

ACCOUNTING_QUERY_TEMPLATE = """query findData {
  PlOrders(Model: {PageNumber: {{PAGE_NUMBER}}, Filter: "{ 'OrganizationId': '{{ORG_ID}}', 'BranchUUID': '{{BRANCH_UUID}}' ,'CreateDate': {'$lte': ISODate('{{END_DATE}}'), '$gte': ISODate('{{START_DATE}}') }, }", Sort: "{CreateDate: -1}", PageSize: {{PAGE_SIZE}}}) {
    Data {
      ItemId
      CreateDate
      OrderNumber
      BranchUUID
      Device {
        DeviceType
      }
      TotalAmount
      SubTotal
      DiscountAmount
      TaxAmount
      TipAmount
      DeliveryCost
      PaymentMethod
      PaymentReferenceId
      OrderStatus
      OrderType
      OrderProducts {
        Name
        ProductId
        ProductVariationName
        UnitPrice
        Quantity
        CategoryName
        TaxId
        TaxRate
        DiscountAmount
        OrderProductModifiers {
          Name
          Price
          Quantity
        }
        RefundQuantity
      }
    }
    TotalCount
    Success
    ErrorMessage
  }
}"""

MONEY_QUANT = Decimal("0.01")


@dataclass
class SummaryBucket:
    gross_total: Decimal = Decimal("0")
    net_total: Decimal = Decimal("0")
    discounts_total: Decimal = Decimal("0")
    tips_total: Decimal = Decimal("0")
    tax_due_81: Decimal = Decimal("0")
    tax_due_26: Decimal = Decimal("0")
    revenue_81: Decimal = Decimal("0")
    revenue_26: Decimal = Decimal("0")
    # Stornierungen / Gutschriften (refunds), computed as unit price * refunded
    # quantity per product line. Tracked separately so the summary can show the
    # full breakdown before they are deducted from the totals.
    refunds_gross: Decimal = Decimal("0")
    refunds_net: Decimal = Decimal("0")
    refund_tax_81: Decimal = Decimal("0")
    refund_tax_26: Decimal = Decimal("0")
    refund_revenue_81: Decimal = Decimal("0")
    refund_revenue_26: Decimal = Decimal("0")
    refund_count: int = 0
    payment_methods: DefaultDict[str, Decimal] | None = None

    def __post_init__(self) -> None:
        if self.payment_methods is None:
            self.payment_methods = defaultdict(lambda: Decimal("0"))


def _normalize_branch_id(value: str) -> str:
    return value.strip().lower().replace("-", "")


def _branch_label(branch_id: str) -> str:
    return BRANCH_LABELS.get(_normalize_branch_id(branch_id), branch_id)


def _org_label(org_id: str | None) -> str:
    return ORG_LABELS.get((org_id or "").strip().lower(), "OMK")


def _decimal(value: Any) -> Decimal:
    if value in (None, ""):
        return Decimal("0")
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return Decimal("0")


def _money(value: Decimal) -> float:
    return float(value.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP))


def _bucket_for_rate(rate: Decimal) -> str | None:
    rounded = rate.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    if rounded == Decimal("8.1"):
        return "81"
    if rounded == Decimal("2.6"):
        return "26"
    return None


def _modifier_total(product: Dict[str, Any]) -> Decimal:
    modifiers = product.get("OrderProductModifiers") or []
    if not isinstance(modifiers, list):
        return Decimal("0")

    total = Decimal("0")
    for modifier in modifiers:
        if not isinstance(modifier, dict):
            continue
        qty = modifier.get("Quantity")
        total += _decimal(modifier.get("Price")) * (_decimal(qty) if qty not in (None, "") else Decimal("1"))
    return total


def _line_amounts(product: Dict[str, Any]) -> Tuple[Decimal, Decimal, Decimal, Decimal]:
    unit_price = _decimal(product.get("UnitPrice"))
    quantity = _decimal(product.get("Quantity"))
    discount = _decimal(product.get("DiscountAmount"))
    rate = _decimal(product.get("TaxRate"))
    modifiers_total = _modifier_total(product)

    gross = (unit_price * quantity) + modifiers_total - discount
    if gross < 0:
        gross = Decimal("0")

    if rate <= 0:
        net = gross
        tax = Decimal("0")
    else:
        divisor = Decimal("1") + (rate / Decimal("100"))
        net = gross / divisor
        tax = gross - net

    return gross, net, tax, rate


def _refunded_quantity(product: Dict[str, Any]) -> Decimal:
    qty = _decimal(product.get("RefundQuantity"))
    return qty if qty > 0 else Decimal("0")


def _refund_amounts(product: Dict[str, Any]) -> Tuple[Decimal, Decimal, Decimal, Decimal, Decimal]:
    """Refund (Storno/Gutschrift) amounts for a product line.

    Per accounting requirement the refund value is unit price * refunded
    quantity (gross, incl. VAT). Returns (gross, net, tax, rate, refunded_qty).
    """
    unit_price = _decimal(product.get("UnitPrice"))
    refunded_qty = _refunded_quantity(product)
    rate = _decimal(product.get("TaxRate"))

    refund_gross = unit_price * refunded_qty
    if refund_gross < 0:
        refund_gross = Decimal("0")

    if rate <= 0:
        refund_net = refund_gross
        refund_tax = Decimal("0")
    else:
        divisor = Decimal("1") + (rate / Decimal("100"))
        refund_net = refund_gross / divisor
        refund_tax = refund_gross - refund_net

    return refund_gross, refund_net, refund_tax, rate, refunded_qty


def _build_payload(req: RunRequest, branch_uuid: str, page_number: int) -> Dict[str, Any]:
    replacements = {
        "{{ORG_ID}}": req.orgId or "",
        "{{BRANCH_UUID}}": branch_uuid,
        "{{PAGE_NUMBER}}": str(page_number),
        "{{PAGE_SIZE}}": str(req.pageSize),
        "{{START_DATE}}": req.startDate or "",
        "{{END_DATE}}": req.endDate or "",
    }
    query = ACCOUNTING_QUERY_TEMPLATE
    for key, value in replacements.items():
        query = query.replace(key, value)
    return {"operationName": "", "variables": {}, "query": query}


def _parse_orders(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    payload = data.get("data") or {}
    pl_orders = payload.get("PlOrders")
    if not isinstance(pl_orders, dict):
        raise RuntimeError("Could not find PlOrders in response")
    if pl_orders.get("Success") is False:
        raise RuntimeError(str(pl_orders.get("ErrorMessage") or "Backend returned Success=false"))
    items = pl_orders.get("Data") or []
    if not isinstance(items, list):
        raise RuntimeError("PlOrders.Data is not a list")
    return items


def fetch_accounting_orders(req: RunRequest) -> Tuple[List[Dict[str, Any]], List[ProgressEvent], List[str]]:
    timeout = httpx.Timeout(req.timeoutSeconds)
    backoffice = _resolve_backoffice(req.backofficeId)
    headers = _build_headers(req.cookie, req.origin, req.referer, backoffice)
    events: List[ProgressEvent] = []
    errors: List[str] = []
    all_orders: List[Dict[str, Any]] = []

    if not req.branchUuids:
        return all_orders, events, errors

    with httpx.Client(timeout=timeout, trust_env=False) as client:
        for branch in req.branchUuids:
            for page in range(1, req.maxPages + 1):
                try:
                    if req.cookie:
                        refreshed_cookie = _refresh_access_token(req.cookie, client)
                        if refreshed_cookie != req.cookie:
                            req.cookie = refreshed_cookie
                            headers["cookie"] = refreshed_cookie

                    payload = _build_payload(req, branch, page)
                    resp = client.post(backoffice["graphql_url"], headers=headers, json=payload)
                    data = _handle_response(resp)
                    orders = _parse_orders(data)
                    for o in orders:
                        o["_queried_branch"] = branch
                    all_orders.extend(orders)
                    events.append(ProgressEvent(branch=branch, page=page, status="ok"))

                    if len(orders) < req.pageSize:
                        break
                except Exception as exc:
                    errors.append(f"branch={branch}, page={page}, error={exc}")
                    events.append(ProgressEvent(branch=branch, page=page, status="error", message=str(exc)))
                    break

    return all_orders, events, errors


# Lower rank = better status to keep when deduplicating retries
_STATUS_RANK: Dict[str, int] = {"Processed": 0, "Completed": 0}


def _deduplicate_retry_orders(orders: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Remove duplicate orders created by the backoffice retry mechanism.

    When a Mobile App order fails, backoffice can resend it — which creates a
    *new* order (new ItemId) but with the same BranchUUID + OrderNumber +
    CreateDate.  We group by those three fields and keep only the best-status
    entry (Processed/Completed wins over Failed/Initialized).
    Single-entry groups pass through unchanged.
    """
    groups: Dict[str, List[Dict[str, Any]]] = {}

    for order in orders:
        branch = str(order.get("_queried_branch") or order.get("BranchUUID") or "")
        order_number = str(order.get("OrderNumber") or "")
        create_date = str(order.get("CreateDate") or "")
        ts_key = create_date[:19]  # YYYY-MM-DDTHH:MM:SS — drops ms / Z suffix

        if order_number and ts_key:
            key = f"{branch}|{order_number}|{ts_key}"
        else:
            key = str(order.get("ItemId") or id(order))

        groups.setdefault(key, []).append(order)

    result: List[Dict[str, Any]] = []
    deduped_count = 0
    for group in groups.values():
        if len(group) == 1:
            result.append(group[0])
        else:
            deduped_count += len(group) - 1
            best = min(
                group,
                key=lambda o: _STATUS_RANK.get(str(o.get("OrderStatus") or ""), 99),
            )
            result.append(best)

    if deduped_count:
        import logging as _logging
        _logging.getLogger("accounting_export").info(
            "Retry dedup: removed %d duplicate order(s)", deduped_count
        )

    return result


def _summarize_orders(
    orders: Iterable[Dict[str, Any]]
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    buckets: Dict[str, SummaryBucket] = {"All Branches": SummaryBucket()}
    detail_rows: List[Dict[str, Any]] = []
    seen_orders: set[str] = set()

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        # Use the branch UUID we queried for (reliable) rather than whatever
        # OMK echoes back in the response field (which may reflect the refund
        # terminal rather than the original order's branch).
        queried_branch_id = str(order.get("_queried_branch") or order.get("BranchUUID") or "")
        response_branch_id = str(order.get("BranchUUID") or "")
        branch_name = _branch_label(queried_branch_id)
        bucket = buckets.setdefault(branch_name, SummaryBucket())

        if not item_id or item_id in seen_orders:
            continue
        seen_orders.add(item_id)

        discounts_total = _decimal(order.get("DiscountAmount"))
        tips_total = _decimal(order.get("TipAmount"))
        kiosk_sales = _decimal(order.get("SubTotal"))
        gross_total = _decimal(order.get("TotalAmount")) + discounts_total + tips_total
        net_total = kiosk_sales + discounts_total + tips_total
        payment_method = str(order.get("PaymentMethod") or "Unknown")

        for target in (buckets["All Branches"], bucket):
            target.gross_total += gross_total
            target.net_total += net_total
            target.discounts_total += discounts_total
            target.tips_total += tips_total
            target.payment_methods[payment_method] += gross_total

        order_products = order.get("OrderProducts") or []
        if not isinstance(order_products, list):
            order_products = []

        rate_gross_map: Dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
        for product in order_products:
            if not isinstance(product, dict):
                continue

            gross_line, net_line, tax_line, rate = _line_amounts(product)
            rate_bucket = _bucket_for_rate(rate)

            if rate_bucket is not None:
                rate_gross_map[rate_bucket] += gross_line

            refund_gross, refund_net, refund_tax, refund_rate, refunded_qty = _refund_amounts(product)
            refund_bucket = _bucket_for_rate(refund_rate)

            for target in (buckets["All Branches"], bucket):
                target.refunds_gross += refund_gross
                target.refunds_net += refund_net
                if refunded_qty > 0:
                    target.refund_count += 1
                if refund_bucket == "81":
                    target.refund_revenue_81 += refund_gross
                    target.refund_tax_81 += refund_tax
                elif refund_bucket == "26":
                    target.refund_revenue_26 += refund_gross
                    target.refund_tax_26 += refund_tax

            detail_rows.append(
                {
                    "BranchName": branch_name,
                    "BranchUUID": queried_branch_id,
                    "OMK_BranchUUID": response_branch_id,
                    "DeviceType": (order.get("Device") or {}).get("DeviceType"),
                    "ItemId": order.get("ItemId"),
                    "CreateDate": order.get("CreateDate"),
                    "OrderNumber": order.get("OrderNumber"),
                    "OrderType": order.get("OrderType"),
                    "OrderStatus": order.get("OrderStatus"),
                    "PaymentMethod": order.get("PaymentMethod"),
                    "PaymentReferenceId": order.get("PaymentReferenceId"),
                    "TotalAmount": _money(_decimal(order.get("TotalAmount"))),
                    "SubTotal": _money(_decimal(order.get("SubTotal"))),
                    "DiscountAmount": _money(_decimal(order.get("DiscountAmount"))),
                    "TaxAmount": _money(_decimal(order.get("TaxAmount"))),
                    "TipAmount": _money(_decimal(order.get("TipAmount"))),
                    "DeliveryCost": _money(_decimal(order.get("DeliveryCost"))),
                    "ProductName": product.get("Name"),
                    "ProductId": product.get("ProductId"),
                    "ProductVariationName": product.get("ProductVariationName"),
                    "CategoryName": product.get("CategoryName"),
                    "Quantity": float(_decimal(product.get("Quantity"))),
                    "UnitPrice": _money(_decimal(product.get("UnitPrice"))),
                    "LineDiscountAmount": _money(_decimal(product.get("DiscountAmount"))),
                    "TaxRate": float(rate),
                    "LineGrossRevenue": _money(gross_line),
                    "LineNetRevenue": _money(net_line),
                    "LineTaxAmount": _money(tax_line),
                    "ModifierTotal": _money(_modifier_total(product)),
                    "RefundedQuantity": float(refunded_qty),
                    "RefundGrossAmount": _money(refund_gross),
                    "RefundNetAmount": _money(refund_net),
                    "RefundTaxAmount": _money(refund_tax),
                    "RefundedReason": "",
                    "RefundedTime": "",
                }
            )

        order_total_amount = _decimal(order.get("TotalAmount"))
        line_total_amount = sum(rate_gross_map.values(), Decimal("0"))
        if line_total_amount > 0 and order_total_amount >= 0:
            scaling_factor = order_total_amount / line_total_amount
            for rate_bucket, gross_amount in list(rate_gross_map.items()):
                rate_gross_map[rate_bucket] = gross_amount * scaling_factor

        for target in (buckets["All Branches"], bucket):
            gross_81 = rate_gross_map.get("81", Decimal("0"))
            gross_26 = rate_gross_map.get("26", Decimal("0"))

            target.revenue_81 += gross_81
            target.revenue_26 += gross_26

            if gross_81 > 0:
                net_81 = gross_81 / (Decimal("1") + (Decimal("8.1") / Decimal("100")))
                target.tax_due_81 += gross_81 - net_81
            if gross_26 > 0:
                net_26 = gross_26 / (Decimal("1") + (Decimal("2.6") / Decimal("100")))
                target.tax_due_26 += gross_26 - net_26

    summary_rows: List[Dict[str, Any]] = []
    storno_rows: List[Dict[str, Any]] = []
    for scope, bucket in buckets.items():
        summary_rows.append(
            {
                "Scope": scope,
                "Brutto Verkäufe (vor Storno)": _money(bucket.gross_total),
                "Stornierungen / Gutschriften (Brutto)": _money(bucket.refunds_gross),
                "Brutto Total (nach Storno)": _money(bucket.gross_total - bucket.refunds_gross),
                "Netto Total (nach Storno)": _money(bucket.net_total - bucket.refunds_net),
                "Total zu zahlende Mehrwertsteuer 8.1% (nach Storno)": _money(
                    bucket.tax_due_81 - bucket.refund_tax_81
                ),
                "Total zu zahlende Mehrwertsteuer 2.6% (nach Storno)": _money(
                    bucket.tax_due_26 - bucket.refund_tax_26
                ),
                "Total Umsatz mit 8.1 % Mehrwertsteuer (nach Storno)": _money(
                    bucket.revenue_81 - bucket.refund_revenue_81
                ),
                "Total Umsatz mit 2.6 % Mehrwertsteuer (nach Storno)": _money(
                    bucket.revenue_26 - bucket.refund_revenue_26
                ),
                "Total Rabatte": _money(bucket.discounts_total),
                "Total Trinkgelder": _money(bucket.tips_total),
            }
        )
        # Full refund breakdown so the deduction above is transparent — always
        # one row per scope, even when every value is 0.
        storno_rows.append(
            {
                "Scope": scope,
                "Anzahl Stornierungen": bucket.refund_count,
                "Storno Brutto": _money(bucket.refunds_gross),
                "Storno Netto": _money(bucket.refunds_net),
                "Storno Mehrwertsteuer 8.1%": _money(bucket.refund_tax_81),
                "Storno Mehrwertsteuer 2.6%": _money(bucket.refund_tax_26),
                "Storno Umsatz 8.1 % (Brutto)": _money(bucket.refund_revenue_81),
                "Storno Umsatz 2.6 % (Brutto)": _money(bucket.refund_revenue_26),
            }
        )

    # Union of every payment method seen across all branches, so each scope
    # reports every method — explicitly as 0 when it never occurred there.
    all_payment_methods = sorted(
        {method for bucket in buckets.values() for method in bucket.payment_methods}
    )
    payment_rows: List[Dict[str, Any]] = []
    for scope, bucket in buckets.items():
        for payment_method in all_payment_methods:
            total = bucket.payment_methods.get(payment_method, Decimal("0"))
            payment_rows.append(
                {
                    "Scope": scope,
                    "PaymentMethod": payment_method,
                    "Total Zahlungsmethode": _money(total),
                }
            )

    return summary_rows, storno_rows, payment_rows, detail_rows


def _apply_currency_format(sheet, start_row: int, end_row: int, columns: Iterable[int]) -> None:
    for row in range(start_row, end_row + 1):
        for column in columns:
            sheet.cell(row=row, column=column).number_format = '#,##0.00'


def _style_table_header(sheet, row: int, fill_color: str = "D26A1D") -> None:
    fill = PatternFill(fill_type="solid", fgColor=fill_color)
    for cell in sheet[row]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center", vertical="center")


def _extract_de_name(raw: str) -> str:
    """Extract the German name from a JSON-encoded multilang string, or return raw."""
    import json
    raw = (raw or "").strip()
    if raw.startswith("{"):
        try:
            parsed = json.loads(raw)
            return (parsed.get("de") or parsed.get("en") or raw).strip()
        except Exception:
            pass
    return raw


def build_young_boys_product_workbook(req: RunRequest) -> Tuple[bytes, List[str], List[ProgressEvent]]:
    orders, events, errors = fetch_accounting_orders(req)
    any_ok = any(event.status == "ok" for event in events)
    if not orders and errors and not any_ok:
        raise RuntimeError("Export failed - no rows collected. Errors: " + "; ".join(errors[:5]))

    # Aggregate quantities: branch_name -> product_name -> total_qty
    branch_products: Dict[str, DefaultDict[str, Decimal]] = {}
    seen_orders: set[str] = set()

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if not item_id or item_id in seen_orders:
            continue
        seen_orders.add(item_id)

        queried_branch_id = str(order.get("_queried_branch") or order.get("BranchUUID") or "")
        branch_name = _branch_label(queried_branch_id)

        if branch_name not in branch_products:
            branch_products[branch_name] = defaultdict(lambda: Decimal("0"))

        order_products = order.get("OrderProducts") or []
        if not isinstance(order_products, list):
            continue

        for product in order_products:
            if not isinstance(product, dict):
                continue
            name = _extract_de_name(product.get("Name") or "")
            qty = _decimal(product.get("Quantity"))
            if name and qty > 0:
                branch_products[branch_name][name] += qty

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Produkte nach Box"

    current_row = 1
    for branch_name in BSC_YOUNG_BOYS_BRANCHES.values():
        # Branch header
        sheet.cell(row=current_row, column=1, value=branch_name)
        sheet.cell(row=current_row, column=1).font = Font(bold=True, size=13, color="FFFFFF")
        sheet.cell(row=current_row, column=1).fill = PatternFill(fill_type="solid", fgColor="1A3A6B")
        sheet.cell(row=current_row, column=2).fill = PatternFill(fill_type="solid", fgColor="1A3A6B")
        sheet.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=2)
        current_row += 1

        # Column headers
        sheet.cell(row=current_row, column=1, value="Produkt")
        sheet.cell(row=current_row, column=2, value="Menge")
        _style_table_header(sheet, current_row, fill_color="2E5BA8")
        current_row += 1

        products = branch_products.get(branch_name, {})
        for product_name, qty in sorted(products.items(), key=lambda x: -x[1]):
            sheet.cell(row=current_row, column=1, value=product_name)
            sheet.cell(row=current_row, column=2, value=float(qty))
            current_row += 1

        current_row += 1  # blank row between branches

    sheet.column_dimensions["A"].width = 40
    sheet.column_dimensions["B"].width = 10

    output = BytesIO()
    workbook.save(output)
    return output.getvalue(), errors, events


def build_young_boys_tcpos_export(req: RunRequest) -> Tuple[bytes, List[str], List[ProgressEvent]]:
    from .tcpos_mapping import lookup_tcpos, lookup_combo_article

    # BOX -> Profit Center
    BOX_TO_PC = {
        "BOX 6 - Pizza":  1006,
        "BOX 7 - Pommes": 1007,
        "BOX 8 - Grill":  1008,
        "BOX 9 - Döner":  1009,
    }
    MWST = 2

    orders, events, errors = fetch_accounting_orders(req)
    any_ok = any(event.status == "ok" for event in events)
    if not orders and errors and not any_ok:
        raise RuntimeError("Export failed - no rows collected. Errors: " + "; ".join(errors[:5]))

    # Aggregate: branch -> artikel_nr (or fallback omk_name) -> {qty, revenue, tcpos_bez}
    # Keying by artikel_nr ensures multiple OMK variants of the same TCPOS article are merged.
    branch_products: Dict[str, Dict[str, Dict]] = {
        b: {} for b in BSC_YOUNG_BOYS_BRANCHES.values()
    }
    unmapped: set[str] = set()
    seen_orders: set[str] = set()

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if not item_id or item_id in seen_orders:
            continue
        seen_orders.add(item_id)

        queried_branch_id = str(order.get("_queried_branch") or order.get("BranchUUID") or "")
        branch_name = _branch_label(queried_branch_id)
        if branch_name not in branch_products:
            continue

        for product in (order.get("OrderProducts") or []):
            if not isinstance(product, dict):
                continue
            name_de = _extract_de_name(product.get("Name") or "")
            qty = _decimal(product.get("Quantity"))
            if not name_de or qty <= 0:
                continue

            line_rev = _decimal(product.get("UnitPrice")) * qty + _modifier_total(product)

            # Combo products: map via food modifier to a dedicated combo article number.
            if "combo" in name_de.lower():
                nr = None
                tcpos_bez = None
                for mod in (product.get("OrderProductModifiers") or []):
                    mod_name = _parse_modifier_name(str(mod.get("Name") or ""))
                    if not mod_name:
                        continue
                    c_nr, c_bez = lookup_combo_article(mod_name)
                    if c_nr:
                        nr, tcpos_bez = c_nr, c_bez
                        break
                if nr is None:
                    unmapped.add(name_de)
                if line_rev <= Decimal("0"):
                    mod_info = "; ".join(
                        f"{_parse_modifier_name(str(m.get('Name') or '')) or '?'} @{m.get('Price', '?')}"
                        for m in (product.get("OrderProductModifiers") or [])
                    ) or "keine Modifier"
                    errors.append(
                        f"⚠ Combo ohne Preis – {branch_name} | Order {item_id} | "
                        f"{name_de} ×{int(qty)} | UnitPrice={product.get('UnitPrice') or 0} | "
                        f"Modifier: {mod_info}"
                    )
            else:
                nr, tcpos_bez = lookup_tcpos(name_de)
                if nr is None:
                    unmapped.add(name_de)

            # Aggregate by artikel_nr when available, else fall back to omk name
            agg_key = nr if nr else f"__unmapped__{name_de}"
            agg = branch_products[branch_name].setdefault(
                agg_key,
                {"nr": nr or "", "bez": tcpos_bez or name_de, "qty": Decimal("0"), "revenue": Decimal("0")},
            )
            agg["qty"] += qty
            agg["revenue"] += line_rev

    if unmapped:
        errors.append("Kein TCPOS-Mapping gefunden für: " + ", ".join(sorted(unmapped)))

    workbook = Workbook()
    ws = workbook.active
    ws.title = "TCPOS Export"

    # Header row
    cols = ["Artikel Nr.", "Artikel Bezeichnung", "Total Umsatz", "Stück", "MWST", "Profit Center"]
    ws.append(cols)
    _style_table_header(ws, 1, fill_color="1A3A6B")
    ws.row_dimensions[1].height = 18

    for branch_name in BSC_YOUNG_BOYS_BRANCHES.values():
        profit_center = BOX_TO_PC.get(branch_name, 0)
        products = branch_products.get(branch_name, {})
        for agg_key, agg in sorted(products.items(), key=lambda x: x[1]["bez"]):
            ws.append([
                agg["nr"],
                agg["bez"],
                _money(agg["revenue"]),
                int(agg["qty"]),
                MWST,
                profit_center,
            ])

    # Format
    ws.column_dimensions["A"].width = 14
    ws.column_dimensions["B"].width = 34
    ws.column_dimensions["C"].width = 16
    ws.column_dimensions["D"].width = 10
    ws.column_dimensions["E"].width = 8
    ws.column_dimensions["F"].width = 14
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    if ws.max_row > 1:
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=3, max_col=3):
            for cell in row:
                cell.number_format = '#,##0.00'

    output = BytesIO()
    workbook.save(output)
    return output.getvalue(), errors, events


def build_young_boys_combo_dashboard(req: RunRequest) -> Dict[str, Any]:
    """Analyse Combo-Deal Modifier-Auswahl (Food + Getränk) pro Box für BSC Young Boys."""
    from .tcpos_mapping import lookup_tcpos

    def _classify(mod_name: str) -> str:
        nr, _ = lookup_tcpos(mod_name)
        if nr is None:
            return "other"
        prefix = nr[:3]
        if prefix == "010":
            return "food"
        if prefix in ("020", "030", "040"):
            return "drink"
        return "other"

    def _rank(counts: Dict[str, int], total: int) -> list:
        return sorted(
            [{"name": k, "count": v, "pct": round(v / total * 100, 1) if total else 0.0}
             for k, v in counts.items()],
            key=lambda x: -x["count"],
        )

    orders, _events, errors = fetch_accounting_orders(req)
    orders = _deduplicate_retry_orders(orders)

    # Per-branch buckets: branch_name -> {total, food: {}, drink: {}}
    branch_data: Dict[str, Dict] = {}
    for b in BSC_YOUNG_BOYS_BRANCHES.values():
        branch_data[b] = {"total_combos": 0, "food": {}, "drink": {}}

    seen: set = set()
    total_combos = 0

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if not item_id or item_id in seen:
            continue
        seen.add(item_id)

        queried_branch_id = str(order.get("_queried_branch") or order.get("BranchUUID") or "")
        branch_name = _branch_label(queried_branch_id)
        bucket = branch_data.get(branch_name)

        for product in (order.get("OrderProducts") or []):
            if not isinstance(product, dict):
                continue
            name_de = _extract_de_name(product.get("Name") or "")
            if "combo" not in name_de.lower():
                continue
            prod_qty = int(_decimal(product.get("Quantity") or 1))
            total_combos += prod_qty
            if bucket is not None:
                bucket["total_combos"] += prod_qty

            for mod in (product.get("OrderProductModifiers") or []):
                if not isinstance(mod, dict):
                    continue
                mod_name = _parse_modifier_name(str(mod.get("Name") or ""))
                if not mod_name:
                    continue
                cat = _classify(mod_name)
                if bucket is not None:
                    if cat == "food":
                        bucket["food"][mod_name] = bucket["food"].get(mod_name, 0) + prod_qty
                    elif cat == "drink":
                        bucket["drink"][mod_name] = bucket["drink"].get(mod_name, 0) + prod_qty

    per_box = []
    for branch_name in BSC_YOUNG_BOYS_BRANCHES.values():
        b = branch_data[branch_name]
        total = b["total_combos"]
        per_box.append({
            "box": branch_name,
            "total_combos": total,
            "food": _rank(b["food"], total),
            "drink": _rank(b["drink"], total),
        })

    return {
        "total_combos": total_combos,
        "per_box": per_box,
        "errors": errors,
        "period": {"start": req.startDate, "end": req.endDate},
    }


_YB_UPSELL_KEYWORDS = ("mandelbärli", "ybächer")


def build_young_boys_match_report(req: RunRequest) -> Tuple[bytes, List[str], List[ProgressEvent]]:
    """Generate BSC Young Boys Match Report Excel — 1:1 match of ORDERMONKEY_Match_Report PDF."""
    orders, events, errors = fetch_accounting_orders(req)
    any_ok = any(event.status == "ok" for event in events)
    if not orders and errors and not any_ok:
        raise RuntimeError("Export failed - no rows collected. Errors: " + "; ".join(errors[:5]))

    orders = _deduplicate_retry_orders(orders)
    branches = list(BSC_YOUNG_BOYS_BRANCHES.values())

    # ── Data aggregation ──────────────────────────────────────────────────────
    branch_stats: Dict[str, Dict[str, Decimal]] = {
        b: {"kiosk_count": Decimal("0"), "kiosk_revenue": Decimal("0"),
            "app_count": Decimal("0"), "app_revenue": Decimal("0")}
        for b in branches
    }
    upsell_data: Dict[str, Dict[str, Dict[str, Decimal]]] = {}
    upsell_total_revenue = Decimal("0")
    seen_orders: set = set()

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if not item_id or item_id in seen_orders:
            continue
        seen_orders.add(item_id)

        queried_branch_id = str(order.get("_queried_branch") or order.get("BranchUUID") or "")
        branch_name = _branch_label(queried_branch_id)
        if branch_name not in branch_stats:
            continue

        device_raw = str((order.get("Device") or {}).get("DeviceType") or "")
        is_kiosk = device_raw.upper() == "KIOSK"
        revenue = _decimal(order.get("TotalAmount"))

        if is_kiosk:
            branch_stats[branch_name]["kiosk_count"] += Decimal("1")
            branch_stats[branch_name]["kiosk_revenue"] += revenue
        else:
            branch_stats[branch_name]["app_count"] += Decimal("1")
            branch_stats[branch_name]["app_revenue"] += revenue

        for product in (order.get("OrderProducts") or []):
            if not isinstance(product, dict):
                continue
            prod_name_raw = str(product.get("Name") or "")
            name_de = _extract_de_name(prod_name_raw)  # parse multilang JSON first
            if any(kw in name_de.lower() for kw in _YB_UPSELL_KEYWORDS):
                qty = _decimal(product.get("Quantity") or "1")
                unit_price = _decimal(product.get("UnitPrice") or "0")
                line_rev = qty * unit_price
                upsell_total_revenue += line_rev
                pd = upsell_data.setdefault(name_de, {})
                bd = pd.setdefault(branch_name, {"count": Decimal("0"), "revenue": Decimal("0")})
                bd["count"] += qty
                bd["revenue"] += line_rev

    # ── Totals ────────────────────────────────────────────────────────────────
    _D = Decimal
    _z = _D("0")

    total_kiosk_count = sum(branch_stats[b]["kiosk_count"] for b in branches)
    total_kiosk_rev   = sum(branch_stats[b]["kiosk_revenue"] for b in branches)
    total_app_count   = sum(branch_stats[b]["app_count"] for b in branches)
    total_app_rev     = sum(branch_stats[b]["app_revenue"] for b in branches)
    total_count = total_kiosk_count + total_app_count
    total_rev   = total_kiosk_rev + total_app_rev

    avg_order  = _money(total_rev / total_count) if total_count > _z else 0.0
    avg_kiosk  = _money(total_kiosk_rev / total_kiosk_count) if total_kiosk_count > _z else 0.0
    avg_app    = _money(total_app_rev / total_app_count) if total_app_count > _z else 0.0
    app_aufschlag = round(avg_app - avg_kiosk, 2)
    avg_per_box   = _money(total_rev / _D(len(branches))) if branches else 0.0
    avg_orders_per_box = round(float(total_count) / len(branches), 1) if branches else 0.0

    top_box = (max(branches,
                   key=lambda b: branch_stats[b]["kiosk_revenue"] + branch_stats[b]["app_revenue"])
               if branches else "–")
    top_box_rev = (_money(branch_stats[top_box]["kiosk_revenue"] + branch_stats[top_box]["app_revenue"])
                   if top_box != "–" else 0.0)

    total_upsell_pieces = sum(bd["count"] for pd in upsell_data.values() for bd in pd.values())
    avg_upsell_per_piece = (_money(upsell_total_revenue / total_upsell_pieces)
                            if total_upsell_pieces > _z else 0.0)

    # ── Date strings (fix: strip time component before parsing) ───────────────
    spieltag_str = ""
    if req.startDate:
        try:
            date_part = req.startDate.split("T")[0]
            spieltag_str = datetime.strptime(date_part, "%Y-%m-%d").strftime("%d.%m.%Y")
        except Exception:
            spieltag_str = req.startDate
    gen_str = datetime.now().strftime("%d.%m.%Y %H:%M")

    def _pct(part: Decimal, whole: Decimal) -> float:
        return round(float(part / whole * 100), 1) if whole > _z else 0.0

    def _chf_str(v: float) -> str:
        return f"CHF {v:,.2f}".replace(",", "'")

    # ── Colors (matching PDF exactly) ─────────────────────────────────────────
    RED       = "CC0000"  # header / section bars
    WHITE     = "FFFFFF"
    DARK      = "1A1A1A"  # total rows bg / near-black text
    PINK      = "FFE8E8"  # column header rows
    LIGHT_KPI = "F2F2F2"  # KPI tiles 2-6
    ALT_A     = "F5F5F5"  # alternating row A
    ALT_B     = "FFFFFF"  # alternating row B
    GRAY_TEXT = "888888"

    # ── Workbook / sheet setup ─────────────────────────────────────────────────
    wb = Workbook()
    ws = wb.active
    ws.title = "Match Report"
    ws.sheet_view.showGridLines = False

    # A4 portrait, fit to 1 page
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToHeight = 1
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    # Columns A-J (5 left + 5 right)
    col_widths = [23, 9, 14, 8, 9,   23, 9, 14, 8, 9]
    for i, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    row = 1

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _fill(r, c1, c2, color):
        for c in range(c1, c2 + 1):
            ws.cell(row=r, column=c).fill = PatternFill(fill_type="solid", fgColor=color)

    def _mc(r, c1, c2, value=None):
        ws.merge_cells(start_row=r, start_column=c1, end_row=r, end_column=c2)
        return ws.cell(row=r, column=c1, value=value)

    def _rh(r, h):
        ws.row_dimensions[r].height = h

    def _sec_hdr(r, c1, c2, title):
        _fill(r, c1, c2, RED)
        cell = _mc(r, c1, c2, title)
        cell.font = Font(bold=True, size=10, color=WHITE)
        cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)

    def _col_hdr(r, col, lbl, first=False):
        cell = ws.cell(row=r, column=col, value=lbl)
        cell.font = Font(bold=True, size=8, color=DARK)
        cell.fill = PatternFill(fill_type="solid", fgColor=PINK)
        cell.alignment = Alignment(
            horizontal="left" if first else "right",
            vertical="center",
            indent=1 if first else 0,
        )

    def _data_cell(r, col, val, bold=False, color=DARK, fmt=None, indent=False, right=False):
        cell = ws.cell(row=r, column=col, value=val)
        cell.font = Font(bold=bold, size=9, color=color)
        if indent:
            cell.alignment = Alignment(indent=1)
        elif right:
            cell.alignment = Alignment(horizontal="right")
        if fmt:
            cell.number_format = fmt

    # ── Row 1-2: Header ───────────────────────────────────────────────────────
    _fill(row, 1, 10, RED)
    _rh(row, 30)
    cell = _mc(row, 1, 10, "BSC YOUNG BOYS · MATCH REPORT")
    cell.font = Font(bold=True, size=16, color=WHITE)
    cell.alignment = Alignment(horizontal="center", vertical="center")
    row += 1

    _fill(row, 1, 10, DARK)
    _rh(row, 15)
    cell = _mc(row, 1, 10,
               f"Spieltag {spieltag_str}   ·   Kiosk & Mobile App   ·   Erstellt {gen_str}   ·   ORDERMONKEY")
    cell.font = Font(size=8, color="AAAAAA")
    cell.alignment = Alignment(horizontal="center", vertical="center")
    row += 1

    # ── KPI tiles row 1 (3 sub-rows: label / value / subtitle) ───────────────
    # Tile 1: RED bg (TOTAL UMSATZ). Tiles 2-3: light bg.
    tile_spans = [(1, 3), (4, 7), (8, 10)]
    kpi1 = [
        {
            "label": "TOTAL UMSATZ (CHF)",
            "value": _chf_str(_money(total_rev)),
            "sub":   "Kiosk & Mobile App · inkl. MwSt.",
            "bg": RED, "fg": WHITE, "label_c": "FFCCCC", "sub_c": "FFCCCC",
        },
        {
            "label": "BESTELLUNGEN TOTAL",
            "value": str(int(total_count)),
            "sub":   f"{int(total_kiosk_count)} Kiosk · {int(total_app_count)} App",
            "bg": LIGHT_KPI, "fg": DARK, "label_c": GRAY_TEXT, "sub_c": GRAY_TEXT,
        },
        {
            "label": "Ø BESTELLWERT",
            "value": _chf_str(avg_order),
            "sub":   f"Kiosk {_chf_str(avg_kiosk)} · App {_chf_str(avg_app)}",
            "bg": LIGHT_KPI, "fg": DARK, "label_c": GRAY_TEXT, "sub_c": GRAY_TEXT,
        },
    ]

    _rh(row, 12)
    for (c1, c2), t in zip(tile_spans, kpi1):
        _fill(row, c1, c2, t["bg"])
        cell = _mc(row, c1, c2, t["label"])
        cell.font = Font(bold=True, size=7, color=t["label_c"])
        cell.alignment = Alignment(horizontal="center", vertical="center")
    row += 1

    _rh(row, 24)
    for (c1, c2), t in zip(tile_spans, kpi1):
        _fill(row, c1, c2, t["bg"])
        cell = _mc(row, c1, c2, t["value"])
        cell.font = Font(bold=True, size=14, color=t["fg"])
        cell.alignment = Alignment(horizontal="center", vertical="center")
    row += 1

    _rh(row, 12)
    for (c1, c2), t in zip(tile_spans, kpi1):
        _fill(row, c1, c2, t["bg"])
        cell = _mc(row, c1, c2, t["sub"])
        cell.font = Font(size=7, color=t["sub_c"])
        cell.alignment = Alignment(horizontal="center", vertical="center")
    row += 1

    # thin gap between tile rows
    _fill(row, 1, 10, WHITE)
    _rh(row, 5)
    row += 1

    # ── KPI tiles row 2 ───────────────────────────────────────────────────────
    kpi2 = [
        {
            "label": "TOP BOX NACH UMSATZ",
            "value": top_box,
            "sub":   _chf_str(top_box_rev),
            "bg": LIGHT_KPI, "fg": DARK, "label_c": GRAY_TEXT, "sub_c": GRAY_TEXT,
        },
        {
            "label": "Ø UMSATZ PRO BOX (CHF)",
            "value": _chf_str(avg_per_box),
            "sub":   f"über {len(branches)} Boxen",
            "bg": LIGHT_KPI, "fg": DARK, "label_c": GRAY_TEXT, "sub_c": GRAY_TEXT,
        },
        {
            "label": "UPSELL UMSATZ (CHF)",
            "value": _chf_str(_money(upsell_total_revenue)),
            "sub":   f"{int(total_upsell_pieces)} Stück · Ø {_chf_str(avg_upsell_per_piece)}",
            "bg": LIGHT_KPI, "fg": DARK, "label_c": GRAY_TEXT, "sub_c": GRAY_TEXT,
        },
    ]

    _rh(row, 12)
    for (c1, c2), t in zip(tile_spans, kpi2):
        _fill(row, c1, c2, t["bg"])
        cell = _mc(row, c1, c2, t["label"])
        cell.font = Font(bold=True, size=7, color=t["label_c"])
        cell.alignment = Alignment(horizontal="center", vertical="center")
    row += 1

    _rh(row, 24)
    for (c1, c2), t in zip(tile_spans, kpi2):
        _fill(row, c1, c2, t["bg"])
        cell = _mc(row, c1, c2, t["value"])
        cell.font = Font(bold=True, size=14, color=t["fg"])
        cell.alignment = Alignment(horizontal="center", vertical="center")
    row += 1

    _rh(row, 12)
    for (c1, c2), t in zip(tile_spans, kpi2):
        _fill(row, c1, c2, t["bg"])
        cell = _mc(row, c1, c2, t["sub"])
        cell.font = Font(size=7, color=t["sub_c"])
        cell.alignment = Alignment(horizontal="center", vertical="center")
    row += 1

    _rh(row, 8)
    row += 1

    # ── UMSATZ PRO BOX (cols 1-5) + KANAL-SPLIT (cols 6-10) ─────────────────
    _sec_hdr(row, 1, 5, "UMSATZ PRO BOX")
    _sec_hdr(row, 6, 10, "KANAL-SPLIT")
    _rh(row, 20)
    row += 1

    for col, lbl in zip([1, 2, 3, 4, 5], ["Box", "Anzahl", "Warenwert CHF", "Anteil %", "Ø Bestellwert"]):
        _col_hdr(row, col, lbl, first=(col == 1))
    for col, lbl in zip([6, 7, 8, 9, 10], ["Kanal", "Anzahl", "Warenwert CHF", "Anteil %", "Ø Bestellwert"]):
        _col_hdr(row, col, lbl, first=(col == 6))
    _rh(row, 14)
    row += 1

    kanal_rows = [
        ("Kiosk",      int(total_kiosk_count), _money(total_kiosk_rev),
         _pct(total_kiosk_rev, total_rev), avg_kiosk),
        ("Mobile App", int(total_app_count),   _money(total_app_rev),
         _pct(total_app_rev, total_rev),   avg_app),
    ]

    n_section = max(len(branches), len(kanal_rows))
    for i in range(n_section):
        bg = ALT_A if i % 2 == 0 else ALT_B
        _rh(row, 14)

        if i < len(branches):
            branch = branches[i]
            b = branch_stats[branch]
            bc = b["kiosk_count"] + b["app_count"]
            br = b["kiosk_revenue"] + b["app_revenue"]
            avg_b = round(_money(br) / float(bc), 2) if bc > _z else 0.0
            _fill(row, 1, 5, bg)
            _data_cell(row, 1, branch, color=DARK, indent=True)
            _data_cell(row, 2, int(bc), color=DARK, right=True)
            _data_cell(row, 3, _money(br), color=DARK, right=True, fmt='#,##0.00')
            _data_cell(row, 4, _pct(br, total_rev), color=DARK, right=True, fmt='0.0"%"')
            _data_cell(row, 5, avg_b, color=DARK, right=True, fmt='#,##0.00')
        else:
            _fill(row, 1, 5, ALT_B)

        if i < len(kanal_rows):
            k = kanal_rows[i]
            _fill(row, 6, 10, bg)
            _data_cell(row, 6, k[0], color=DARK, indent=True)
            _data_cell(row, 7, k[1], color=DARK, right=True)
            _data_cell(row, 8, k[2], color=DARK, right=True, fmt='#,##0.00')
            _data_cell(row, 9, k[3], color=DARK, right=True, fmt='0.0"%"')
            _data_cell(row, 10, k[4], color=DARK, right=True, fmt='#,##0.00')
        else:
            _fill(row, 6, 10, ALT_B)

        row += 1

    # Total row — DARK background, WHITE text
    total_avg_order = round(float(_money(total_rev)) / float(total_count), 2) if total_count > _z else 0.0
    _fill(row, 1, 5, DARK)
    _data_cell(row, 1, "Total", bold=True, color=WHITE, indent=True)
    _data_cell(row, 2, int(total_count), bold=True, color=WHITE, right=True)
    _data_cell(row, 3, _money(total_rev), bold=True, color=WHITE, right=True, fmt='#,##0.00')
    _data_cell(row, 4, 100.0, bold=True, color=WHITE, right=True, fmt='0.0"%"')
    _data_cell(row, 5, total_avg_order, bold=True, color=WHITE, right=True, fmt='#,##0.00')

    _fill(row, 6, 10, DARK)
    _data_cell(row, 6, "Total", bold=True, color=WHITE, indent=True)
    _data_cell(row, 7, int(total_count), bold=True, color=WHITE, right=True)
    _data_cell(row, 8, _money(total_rev), bold=True, color=WHITE, right=True, fmt='#,##0.00')
    _data_cell(row, 9, 100.0, bold=True, color=WHITE, right=True, fmt='0.0"%"')
    _data_cell(row, 10, total_avg_order, bold=True, color=WHITE, right=True, fmt='#,##0.00')
    _rh(row, 15)
    row += 1

    _rh(row, 8)
    row += 1

    # ── UPSELL PRODUKTE (cols 1-5) + WEITERE KENNZAHLEN (cols 6-10) ──────────
    _sec_hdr(row, 1, 5, "UPSELL PRODUKTE")
    _sec_hdr(row, 6, 10, "WEITERE KENNZAHLEN")
    _rh(row, 20)
    row += 1

    # UPSELL: product × box matrix — cols: Produkt | Box6 | Box7 | Box8 | Box9
    branch_short = [b.split(" ", 1)[-1] if " " in b else b for b in branches]  # "Pizza", "Pommes"…
    upsell_hdr_labels = ["Produkt"] + branch_short
    for col, lbl in zip([1, 2, 3, 4, 5], upsell_hdr_labels[:5]):
        _col_hdr(row, col, lbl, first=(col == 1))

    # WEITERE: Kennzahl | Wert (merge cols 6-7 / 8-10)
    for col in [6, 7, 8, 9, 10]:
        ws.cell(row=row, column=col).fill = PatternFill(fill_type="solid", fgColor=PINK)
    cell_k = _mc(row, 6, 7, "Kennzahl")
    cell_k.font = Font(bold=True, size=8, color=DARK)
    cell_k.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    cell_v = _mc(row, 8, 10, "Wert")
    cell_v.font = Font(bold=True, size=8, color=DARK)
    cell_v.alignment = Alignment(horizontal="right", vertical="center")
    _rh(row, 14)
    row += 1

    upsell_products = list(upsell_data.keys())
    box_upsell_qty = {b: Decimal("0") for b in branches}
    for prod_name, pd in upsell_data.items():
        for bn, bd in pd.items():
            if bn in box_upsell_qty:
                box_upsell_qty[bn] += bd["count"]

    weitere_normal = [
        ("Ø Bestellwert",          _chf_str(avg_order)),
        ("Ø Upsell-Wert/Stück",    _chf_str(avg_upsell_per_piece)),
        ("Ø Bestellungen/Box",     f"{avg_orders_per_box:.1f}"),
        ("App-Aufschlag vs. Kiosk", f"CHF {app_aufschlag:+,.2f}".replace(",", "'")),
    ]

    n_data = max(len(upsell_products) if upsell_products else 1, len(weitere_normal))
    for i in range(n_data):
        bg = ALT_A if i % 2 == 0 else ALT_B
        _rh(row, 14)

        # left: upsell matrix
        if not upsell_products and i == 0:
            _fill(row, 1, 5, bg)
            cell = _mc(row, 1, 5, "– keine Upsells –")
            cell.font = Font(size=9, color=GRAY_TEXT, italic=True)
            cell.alignment = Alignment(horizontal="center")
        elif i < len(upsell_products):
            prod = upsell_products[i]
            _fill(row, 1, 5, bg)
            _data_cell(row, 1, prod, color=DARK, indent=True)
            for j, branch in enumerate(branches, start=2):
                qty_val = upsell_data[prod].get(branch, {}).get("count", Decimal("0"))
                val = int(qty_val) if qty_val > _z else "–"
                _data_cell(row, j, val, color=DARK, right=True)
        else:
            _fill(row, 1, 5, ALT_B)

        # right: weitere kennzahlen
        if i < len(weitere_normal):
            _fill(row, 6, 10, bg)
            for col in [6, 7, 8, 9, 10]:
                ws.cell(row=row, column=col).fill = PatternFill(fill_type="solid", fgColor=bg)
            cell_lbl = _mc(row, 6, 7, weitere_normal[i][0])
            cell_lbl.font = Font(size=9, color=DARK)
            cell_lbl.alignment = Alignment(indent=1)
            cell_val = _mc(row, 8, 10, weitere_normal[i][1])
            cell_val.font = Font(bold=True, size=9, color=DARK)
            cell_val.alignment = Alignment(horizontal="right")
        else:
            _fill(row, 6, 10, ALT_B)

        row += 1

    # Bottom totals row: TOTAL UPSELLS (left) + Ø UMSATZ PRO BOX highlighted (right)
    _fill(row, 1, 5, DARK)
    if upsell_products:
        _data_cell(row, 1, "TOTAL UPSELLS", bold=True, color=WHITE, indent=True)
        for j, branch in enumerate(branches, start=2):
            qty = int(box_upsell_qty[branch])
            _data_cell(row, j, qty if qty > 0 else "–", bold=True, color=WHITE, right=True)
    else:
        cell = _mc(row, 1, 5, "")
        _fill(row, 1, 5, DARK)

    _fill(row, 6, 10, DARK)
    for col in [6, 7, 8, 9, 10]:
        ws.cell(row=row, column=col).fill = PatternFill(fill_type="solid", fgColor=DARK)
    cell_lbl = _mc(row, 6, 7, "Ø UMSATZ PRO BOX")
    cell_lbl.font = Font(bold=True, size=9, color=WHITE)
    cell_lbl.alignment = Alignment(indent=1)
    cell_val = _mc(row, 8, 10, _chf_str(avg_per_box))
    cell_val.font = Font(bold=True, size=9, color=WHITE)
    cell_val.alignment = Alignment(horizontal="right")
    _rh(row, 15)
    row += 1

    _rh(row, 8)
    row += 1

    # ── DETAIL PRO BOX · KIOSK vs. MOBILE APP (full width) ───────────────────
    _fill(row, 1, 10, RED)
    cell = _mc(row, 1, 10, "DETAIL PRO BOX · KIOSK vs. MOBILE APP")
    cell.font = Font(bold=True, size=10, color=WHITE)
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    _rh(row, 20)
    row += 1

    detail_hdrs = ["Box", "Kiosk Anz.", "Kiosk CHF", "App Anz.", "App CHF",
                   "Total Anz.", "Total CHF", "Ø Bestellwert", "% Umsatz", "App-Anteil"]
    for col, lbl in enumerate(detail_hdrs, start=1):
        _col_hdr(row, col, lbl, first=(col == 1))
    _rh(row, 14)
    row += 1

    for i, branch in enumerate(branches):
        bg = ALT_A if i % 2 == 0 else ALT_B
        b = branch_stats[branch]
        kc = int(b["kiosk_count"]); kr = _money(b["kiosk_revenue"])
        ac = int(b["app_count"]);   ar = _money(b["app_revenue"])
        tc = kc + ac; tr = round(kr + ar, 2)
        avg_o   = round(tr / tc, 2) if tc > 0 else 0.0
        pct_u   = _pct(b["kiosk_revenue"] + b["app_revenue"], total_rev)
        app_ant = _pct(b["app_revenue"], b["kiosk_revenue"] + b["app_revenue"])
        _fill(row, 1, 10, bg)
        for col, val in enumerate([branch, kc, kr, ac, ar, tc, tr, avg_o, pct_u, app_ant], start=1):
            fmt = None
            if col in (3, 5, 7, 8): fmt = '#,##0.00'
            elif col in (9, 10):    fmt = '0.0"%"'
            _data_cell(row, col, val, color=DARK, fmt=fmt,
                       indent=(col == 1), right=(col != 1))
        _rh(row, 14)
        row += 1

    # Total row — DARK background, WHITE text
    _fill(row, 1, 10, DARK)
    t_avg    = round(float(_money(total_rev)) / float(total_count), 2) if total_count > _z else 0.0
    t_app_ant = _pct(total_app_rev, total_rev)
    totals = ["Total", int(total_kiosk_count), _money(total_kiosk_rev),
              int(total_app_count), _money(total_app_rev),
              int(total_count), _money(total_rev), t_avg, 100.0, t_app_ant]
    for col, val in enumerate(totals, start=1):
        fmt = None
        if col in (3, 5, 7, 8): fmt = '#,##0.00'
        elif col in (9, 10):    fmt = '0.0"%"'
        _data_cell(row, col, val, bold=True, color=WHITE, fmt=fmt,
                   indent=(col == 1), right=(col != 1))
    _rh(row, 15)
    row += 1

    # ── Footer ────────────────────────────────────────────────────────────────
    _fill(row, 1, 10, RED)
    _rh(row, 3)
    row += 1
    _rh(row, 13)
    cell = _mc(row, 1, 10,
               "erstellt durch ORDERMONKEY · «Anzahl» = Bestellungen, alle Werte inkl. MwSt.")
    cell.font = Font(size=7, color=GRAY_TEXT, italic=True)
    cell.alignment = Alignment(horizontal="center")

    ws.freeze_panes = "A4"

    output = BytesIO()
    wb.save(output)
    return output.getvalue(), errors, events


# ─────────────────────────────────────────────────────────────────────────────
#  BSC Young Boys – Season Dashboard  (JSON, no file)
# ─────────────────────────────────────────────────────────────────────────────

def build_young_boys_season_dashboard(req: RunRequest) -> Dict[str, Any]:
    """Return per-match KPI data as a plain dict for the frontend dashboard."""
    from datetime import timezone
    try:
        import zoneinfo
        _TZ = zoneinfo.ZoneInfo("Europe/Zurich")
    except Exception:
        _TZ = None  # fallback: treat as UTC

    WEEKDAYS_DE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
    BOX_ORDER   = list(BSC_YOUNG_BOYS_BRANCHES.values())  # canonical box order

    orders, events, errors = fetch_accounting_orders(req)
    any_ok = any(e.status == "ok" for e in events)
    if not orders and errors and not any_ok:
        return {"matches": [], "season": {}, "errors": errors}

    orders = _deduplicate_retry_orders(orders)
    seen_orders: set = set()

    # date_str -> match bucket
    matches: Dict[str, Dict] = {}

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if not item_id or item_id in seen_orders:
            continue
        seen_orders.add(item_id)

        queried_branch_id = str(order.get("_queried_branch") or order.get("BranchUUID") or "")
        branch_name = _branch_label(queried_branch_id)
        if branch_name not in BSC_YOUNG_BOYS_BRANCHES.values():
            continue

        # Parse timestamp → Swiss local date
        create_raw = str(order.get("CreateDate") or "")
        try:
            dt_utc = datetime.fromisoformat(create_raw.replace("Z", "+00:00"))
            dt_local = dt_utc.astimezone(_TZ) if _TZ else dt_utc
        except Exception:
            continue

        date_str = dt_local.strftime("%Y-%m-%d")
        hour     = dt_local.hour

        revenue  = _decimal(order.get("TotalAmount") or "0")
        device   = str((order.get("Device") or {}).get("DeviceType") or "")
        is_kiosk = device.upper() == "KIOSK"

        m = matches.setdefault(date_str, {
            "date": date_str,
            "weekday": WEEKDAYS_DE[dt_local.weekday()],
            "orders": 0,
            "revenue": Decimal("0"),
            "kiosk_orders": 0, "kiosk_revenue": Decimal("0"),
            "app_orders":   0, "app_revenue":   Decimal("0"),
            "by_hour": defaultdict(int),
            "by_box": {b: {"orders": 0, "revenue": Decimal("0")} for b in BOX_ORDER},
            "products": defaultdict(Decimal),
        })

        m["orders"] += 1
        m["revenue"] += revenue
        if is_kiosk:
            m["kiosk_orders"] += 1
            m["kiosk_revenue"] += revenue
        else:
            m["app_orders"] += 1
            m["app_revenue"] += revenue
        m["by_hour"][hour] += 1
        if branch_name in m["by_box"]:
            m["by_box"][branch_name]["orders"]  += 1
            m["by_box"][branch_name]["revenue"] += revenue

        for product in (order.get("OrderProducts") or []):
            if not isinstance(product, dict):
                continue
            name = _extract_de_name(product.get("Name") or "")
            qty  = _decimal(product.get("Quantity") or "1")
            if name and qty > 0:
                m["products"][name] += qty

    # ── Serialise matches ──────────────────────────────────────────────────────
    result_matches = []
    for date_str, m in sorted(matches.items()):
        n = m["orders"]
        rev = float(m["revenue"])
        k_n = m["kiosk_orders"]
        a_n = m["app_orders"]
        k_rev = float(m["kiosk_revenue"])
        a_rev = float(m["app_revenue"])

        # peak hour (busiest single hour)
        peak_hour = max(m["by_hour"], key=m["by_hour"].get) if m["by_hour"] else None
        peak_orders = m["by_hour"][peak_hour] if peak_hour is not None else 0

        # hourly timeline: list[{hour, orders}] sorted
        timeline = [
            {"hour": h, "orders": cnt}
            for h, cnt in sorted(m["by_hour"].items())
        ]

        top_products = [
            {"name": name, "qty": float(qty)}
            for name, qty in sorted(m["products"].items(), key=lambda x: -x[1])[:5]
        ]

        by_box = {
            box: {"orders": v["orders"], "revenue": round(float(v["revenue"]), 2)}
            for box, v in m["by_box"].items()
        }

        result_matches.append({
            "date": date_str,
            "weekday": m["weekday"],
            "orders": n,
            "revenue": round(rev, 2),
            "avg_order": round(rev / n, 2) if n else 0,
            "kiosk_orders": k_n,
            "app_orders": a_n,
            "kiosk_pct": round(k_n / n * 100, 1) if n else 0,
            "app_pct": round(a_n / n * 100, 1) if n else 0,
            "kiosk_avg": round(k_rev / k_n, 2) if k_n else 0,
            "app_avg": round(a_rev / a_n, 2) if a_n else 0,
            "peak_hour": peak_hour,
            "peak_hour_orders": peak_orders,
            "timeline": timeline,
            "top_products": top_products,
            "by_box": by_box,
        })

    # ── Season summary ─────────────────────────────────────────────────────────
    season: Dict[str, Any] = {}
    if result_matches:
        total_rev    = sum(m["revenue"] for m in result_matches)
        total_orders = sum(m["orders"] for m in result_matches)
        best  = max(result_matches, key=lambda m: m["revenue"])
        worst = min(result_matches, key=lambda m: m["revenue"])

        # aggregate top products across all matches
        all_products: Dict[str, float] = defaultdict(float)
        for m in matches.values():
            for name, qty in m["products"].items():
                all_products[name] += float(qty)
        top_overall = sorted(all_products.items(), key=lambda x: -x[1])[:5]

        total_kiosk = sum(m["kiosk_orders"] for m in result_matches)
        total_app   = sum(m["app_orders"]   for m in result_matches)

        season = {
            "match_count": len(result_matches),
            "total_revenue": round(total_rev, 2),
            "total_orders": total_orders,
            "avg_revenue_per_match": round(total_rev / len(result_matches), 2),
            "avg_order_value": round(total_rev / total_orders, 2) if total_orders else 0,
            "best_match":  {"date": best["date"],  "revenue": best["revenue"],  "weekday": best["weekday"]},
            "worst_match": {"date": worst["date"], "revenue": worst["revenue"], "weekday": worst["weekday"]},
            "kiosk_pct": round(total_kiosk / total_orders * 100, 1) if total_orders else 0,
            "app_pct":   round(total_app   / total_orders * 100, 1) if total_orders else 0,
            "top_products_overall": [{"name": n, "qty": round(q, 1)} for n, q in top_overall],
        }

    return {"matches": result_matches, "season": season, "errors": errors}


def build_camping_bad_ragaz_season_overview(req: RunRequest) -> Tuple[bytes, List[str], List[ProgressEvent]]:
    """Saison-Overview für Camping Bad Ragaz: Summary-Sheet + monatliche Produktsheets.

    Gefiltert: UnitPrice == 0 (Kasse) und DeviceType LIGHTSPEED werden ignoriert.
    """
    from openpyxl.chart import BarChart, Reference

    try:
        import zoneinfo
        _TZ = zoneinfo.ZoneInfo("Europe/Zurich")
    except Exception:
        _TZ = None

    MONTH_DE = [
        "", "Januar", "Februar", "März", "April", "Mai", "Juni",
        "Juli", "August", "September", "Oktober", "November", "Dezember",
    ]

    # Classify a product name as drink vs food
    DRINK_SIGNALS = [
        "pet", "0.5l", "0.33l", "1dl", "2dl", "3dl", "4dl", "5dl",
        "vitamin well", "red bull", "arkina", "rivella", "ice tea",
        "apfelschorle", "rhäzünser", "sinalco", "mineralwasser",
        "coca", "fanta", "sprite", "bier", "wein", "wine", "rosé", "rose",
        "weisswein", "rotwein", "prosecco", "hugo", "heidii", "spiegelberg",
        "feldschlösschen", "panache",
    ]

    def _is_drink(name: str) -> bool:
        n = name.lower()
        return any(s in n for s in DRINK_SIGNALS)

    orders, events, errors = fetch_accounting_orders(req)
    any_ok = any(e.status == "ok" for e in events)
    if not orders and errors and not any_ok:
        raise RuntimeError("Export failed – no rows collected. Errors: " + "; ".join(errors[:5]))

    orders = _deduplicate_retry_orders(orders)
    seen_orders: set[str] = set()

    # month_key -> product_name -> {qty, revenue}
    monthly_products: Dict[str, Dict[str, Dict]] = {}
    # month_key -> {orders, revenue, food_orders, upsell_orders, tips, kiosk_orders, app_orders}
    monthly_stats: Dict[str, Dict] = {}
    # month_key -> {orders, revenue} for Lightspeed (traditional POS)
    ls_monthly_stats: Dict[str, Dict] = {}
    all_drink_qty = Decimal("0")
    all_drink_revenue = Decimal("0")

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if not item_id or item_id in seen_orders:
            continue
        seen_orders.add(item_id)

        device_type = str((order.get("Device") or {}).get("DeviceType") or "").upper()

        create_raw = str(order.get("CreateDate") or "")
        try:
            dt_utc = datetime.fromisoformat(create_raw.replace("Z", "+00:00"))
            dt_local = dt_utc.astimezone(_TZ) if _TZ else dt_utc
        except Exception:
            continue

        month_key = dt_local.strftime("%Y-%m")

        # Track Lightspeed separately instead of skipping
        if device_type == "LIGHTSPEED":
            if month_key not in ls_monthly_stats:
                ls_monthly_stats[month_key] = {"orders": 0, "revenue": Decimal("0")}
            ls_rev = Decimal("0")
            ls_has_paid = False
            for product in (order.get("OrderProducts") or []):
                if not isinstance(product, dict):
                    continue
                unit_price = _decimal(product.get("UnitPrice"))
                if unit_price <= Decimal("0"):
                    continue
                qty = _decimal(product.get("Quantity"))
                if qty <= 0:
                    continue
                mod_total = _modifier_total(product)
                rev = (unit_price * qty) + mod_total - _decimal(product.get("DiscountAmount"))
                if rev > Decimal("0"):
                    ls_rev += rev
                    ls_has_paid = True
            if ls_has_paid:
                ls_monthly_stats[month_key]["orders"] += 1
                ls_monthly_stats[month_key]["revenue"] += ls_rev
            continue

        if month_key not in monthly_products:
            monthly_products[month_key] = {}
        if month_key not in monthly_stats:
            monthly_stats[month_key] = {
                "orders": 0, "revenue": Decimal("0"),
                "food_orders": 0, "upsell_orders": 0,
                "tips": Decimal("0"),
                "kiosk_orders": 0, "app_orders": 0,
            }

        order_has_paid = False
        order_has_food = False
        order_has_drink = False
        order_revenue = Decimal("0")

        for product in (order.get("OrderProducts") or []):
            if not isinstance(product, dict):
                continue
            unit_price = _decimal(product.get("UnitPrice"))
            if unit_price <= Decimal("0"):
                continue

            name = _extract_de_name(product.get("Name") or "")
            qty = _decimal(product.get("Quantity"))
            if not name or qty <= 0:
                continue

            mod_total = _modifier_total(product)
            revenue = (unit_price * qty) + mod_total - _decimal(product.get("DiscountAmount"))
            if revenue < Decimal("0"):
                revenue = Decimal("0")

            order_has_paid = True
            order_revenue += revenue

            if _is_drink(name):
                order_has_drink = True
                all_drink_qty += qty
                all_drink_revenue += revenue
            else:
                order_has_food = True

            if name not in monthly_products[month_key]:
                monthly_products[month_key][name] = {"qty": Decimal("0"), "revenue": Decimal("0")}
            monthly_products[month_key][name]["qty"] += qty
            monthly_products[month_key][name]["revenue"] += revenue

        if order_has_paid:
            monthly_stats[month_key]["orders"] += 1
            monthly_stats[month_key]["revenue"] += order_revenue
            monthly_stats[month_key]["tips"] += _decimal(order.get("TipAmount"))
            if device_type == "KIOSK":
                monthly_stats[month_key]["kiosk_orders"] += 1
            else:
                monthly_stats[month_key]["app_orders"] += 1
            if order_has_food:
                monthly_stats[month_key]["food_orders"] += 1
                if order_has_drink:
                    monthly_stats[month_key]["upsell_orders"] += 1

    # ── Build Workbook ────────────────────────────────────────────────────────
    GREEN       = "1B6B3A"
    LIGHT_GREEN = "E8F5E9"
    AMBER       = "D97706"
    BLUE        = "1E40AF"
    WHITE       = "FFFFFF"
    TOTAL_BG    = "D5E8D4"
    MONEY_FMT   = '#,##0.00'
    PCT_FMT     = '0.0%'

    H_FILL  = PatternFill(fill_type="solid", fgColor=GREEN)
    H_FONT  = Font(bold=True, color=WHITE)
    LG_FILL = PatternFill(fill_type="solid", fgColor=LIGHT_GREEN)
    T_FILL  = PatternFill(fill_type="solid", fgColor=TOTAL_BG)

    workbook = Workbook()
    workbook.remove(workbook.active)

    sorted_months = sorted(monthly_stats.keys())

    # ── Pre-compute season totals ─────────────────────────────────────────────
    total_orders      = sum(s["orders"]       for s in monthly_stats.values())
    total_revenue     = sum(s["revenue"]      for s in monthly_stats.values())
    total_tips        = sum(s["tips"]         for s in monthly_stats.values())
    total_food_orders = sum(s["food_orders"]  for s in monthly_stats.values())
    total_upsell      = sum(s["upsell_orders"] for s in monthly_stats.values())
    total_upsell_rate = Decimal(total_upsell) / total_food_orders if total_food_orders else Decimal("0")
    avg_drink_price   = all_drink_revenue / all_drink_qty if all_drink_qty > 0 else Decimal("5.00")
    food_no_drink     = total_food_orders - total_upsell

    # ── Summary Sheet ─────────────────────────────────────────────────────────
    ws = workbook.create_sheet(title="📊 Saison Summary")
    ws.sheet_view.showGridLines = False

    # Title
    ws["A1"] = "Camping Bad Ragaz – Saison Übersicht"
    ws["A1"].font = Font(bold=True, size=18, color=GREEN)
    ws.merge_cells("A1:H1")
    ws.row_dimensions[1].height = 30

    # ── Section 1: Monatsübersicht ─────────────────────────────────────────
    SEC1_ROW = 3
    ws.cell(row=SEC1_ROW, column=1, value="Monatsübersicht").font = Font(bold=True, size=12, color=GREEN)

    HDR_ROW = SEC1_ROW + 1
    for col, h in enumerate(["Monat", "Bestellungen", "Umsatz (CHF)", "Trinkgeld (CHF)", "Ø Bestellwert", "Essen-Orders", "Upsell-Orders", "Upsell-Rate", "Kiosk Orders", "App Orders"], start=1):
        c = ws.cell(row=HDR_ROW, column=col, value=h)
        c.font = H_FONT; c.fill = H_FILL; c.alignment = Alignment(horizontal="center")

    DATA_START = HDR_ROW + 1
    for i, mk in enumerate(sorted_months):
        row = DATA_START + i
        s = monthly_stats[mk]
        yr, mn = int(mk[:4]), int(mk[5:7])
        n       = s["orders"]
        rev     = s["revenue"]
        tips    = s["tips"]
        avg_ov  = rev / n if n else Decimal("0")
        fo      = s["food_orders"]
        uo      = s["upsell_orders"]
        ur      = Decimal(uo) / fo if fo else Decimal("0")

        ws.cell(row=row, column=1, value=f"{MONTH_DE[mn]} {yr}")
        ws.cell(row=row, column=2, value=n)
        c = ws.cell(row=row, column=3, value=_money(rev));   c.number_format = MONEY_FMT
        c = ws.cell(row=row, column=4, value=_money(tips));  c.number_format = MONEY_FMT
        c = ws.cell(row=row, column=5, value=_money(avg_ov)); c.number_format = MONEY_FMT
        ws.cell(row=row, column=6, value=fo)
        ws.cell(row=row, column=7, value=uo)
        c = ws.cell(row=row, column=8, value=float(ur));     c.number_format = PCT_FMT
        ws.cell(row=row, column=9, value=s.get("kiosk_orders", 0))
        ws.cell(row=row, column=10, value=s.get("app_orders", 0))

        if i % 2 == 0:
            for col in range(1, 11):
                ws.cell(row=row, column=col).fill = LG_FILL

    TOT_ROW = DATA_START + len(sorted_months)
    avg_all = total_revenue / total_orders if total_orders else Decimal("0")
    total_kiosk_orders = sum(s.get("kiosk_orders", 0) for s in monthly_stats.values())
    total_app_orders   = sum(s.get("app_orders", 0) for s in monthly_stats.values())
    vals_t = [("TOTAL", True, None), (total_orders, True, None),
              (_money(total_revenue), True, MONEY_FMT), (_money(total_tips), True, MONEY_FMT),
              (_money(avg_all), True, MONEY_FMT),
              (total_food_orders, True, None), (total_upsell, True, None),
              (float(total_upsell_rate), True, PCT_FMT),
              (total_kiosk_orders, True, None), (total_app_orders, True, None)]
    for col, (val, bold, fmt) in enumerate(vals_t, start=1):
        c = ws.cell(row=TOT_ROW, column=col, value=val)
        c.font = Font(bold=bold); c.fill = T_FILL
        if fmt: c.number_format = fmt

    # Column widths (summary table)
    for col_letter, width in [("A", 18), ("B", 14), ("C", 16), ("D", 16), ("E", 16), ("F", 14), ("G", 16), ("H", 14), ("I", 14), ("J", 14)]:
        ws.column_dimensions[col_letter].width = width

    # ── Chart 1: Umsatz pro Monat ─────────────────────────────────────────────
    chart_rev = BarChart()
    chart_rev.type = "col"
    chart_rev.title = "Umsatz pro Monat (CHF)"
    chart_rev.y_axis.title = "CHF"
    chart_rev.style = 2
    chart_rev.width = 20; chart_rev.height = 12
    chart_rev.add_data(Reference(ws, min_col=3, max_col=3, min_row=HDR_ROW, max_row=TOT_ROW - 1), titles_from_data=True)
    chart_rev.set_categories(Reference(ws, min_col=1, min_row=DATA_START, max_row=TOT_ROW - 1))
    ws.add_chart(chart_rev, "I3")

    # ── Chart 2: Upsell-Rate pro Monat ───────────────────────────────────────
    chart_up = BarChart()
    chart_up.type = "col"
    chart_up.title = "Upsell-Rate pro Monat"
    chart_up.y_axis.numFmt = '0%'
    chart_up.style = 2
    chart_up.width = 20; chart_up.height = 12
    chart_up.add_data(Reference(ws, min_col=8, max_col=8, min_row=HDR_ROW, max_row=TOT_ROW - 1), titles_from_data=True)
    chart_up.set_categories(Reference(ws, min_col=1, min_row=DATA_START, max_row=TOT_ROW - 1))
    ws.add_chart(chart_up, "I23")

    # ── Section 2: Upselling Analyse ──────────────────────────────────────────
    UP_SEC = TOT_ROW + 2
    ws.cell(row=UP_SEC, column=1, value="Upselling Analyse").font = Font(bold=True, size=12, color=GREEN)

    UP_HDR = UP_SEC + 1
    for col, h in enumerate(["Kennzahl", "Wert"], start=1):
        c = ws.cell(row=UP_HDR, column=col, value=h)
        c.font = H_FONT; c.fill = H_FILL; c.alignment = Alignment(horizontal="center")

    upsell_data = [
        ("Saison Total Essen-Orders",         total_food_orders,             None,     False),
        ("davon mit Getränk (Upsell)",         total_upsell,                  None,     False),
        ("Essen-Orders OHNE Getränk",          food_no_drink,                 None,     False),
        ("Aktuelle Upsell-Rate",               float(total_upsell_rate),      PCT_FMT,  True),
        ("Ø Getränkepreis (CHF)",              _money(avg_drink_price),       MONEY_FMT, False),
        ("─── Upsell-Potenzial ───",           "",                            None,     False),
        ("Zusatz-Umsatz bei 40% Ziel (CHF)",   _money(max(Decimal("0"), Decimal("0.4") * total_food_orders - total_upsell) * avg_drink_price), MONEY_FMT, True),
        ("Zusatz-Umsatz bei 60% Ziel (CHF)",   _money(max(Decimal("0"), Decimal("0.6") * total_food_orders - total_upsell) * avg_drink_price), MONEY_FMT, True),
        ("Zusatz-Umsatz bei 80% Ziel (CHF)",   _money(max(Decimal("0"), Decimal("0.8") * total_food_orders - total_upsell) * avg_drink_price), MONEY_FMT, True),
    ]

    for i, (label, val, fmt, bold) in enumerate(upsell_data):
        row = UP_HDR + 1 + i
        c1 = ws.cell(row=row, column=1, value=label)
        c2 = ws.cell(row=row, column=2, value=val)
        if bold:
            c1.font = Font(bold=True); c2.font = Font(bold=True, color=GREEN)
        if fmt:
            c2.number_format = fmt
        if i % 2 == 0:
            c1.fill = LG_FILL; c2.fill = LG_FILL

    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 18

    # ── Section 3: Top 10 Produkte Saison ────────────────────────────────────
    all_products: Dict[str, Dict] = {}
    for prods in monthly_products.values():
        for name, vals in prods.items():
            if name not in all_products:
                all_products[name] = {"qty": Decimal("0"), "revenue": Decimal("0")}
            all_products[name]["qty"] += vals["qty"]
            all_products[name]["revenue"] += vals["revenue"]

    top10 = sorted(all_products.items(), key=lambda x: -x[1]["qty"])[:10]

    TOP_SEC = UP_HDR + len(upsell_data) + 2
    ws.cell(row=TOP_SEC, column=1, value="Top 10 Produkte – Saison").font = Font(bold=True, size=12, color=GREEN)

    TOP_HDR = TOP_SEC + 1
    for col, h in enumerate(["Produkt", "Anzahl", "Umsatz (CHF)"], start=1):
        c = ws.cell(row=TOP_HDR, column=col, value=h)
        c.font = H_FONT; c.fill = H_FILL; c.alignment = Alignment(horizontal="center")

    TOP_DATA = TOP_HDR + 1
    for i, (name, vals) in enumerate(top10):
        row = TOP_DATA + i
        ws.cell(row=row, column=1, value=name)
        ws.cell(row=row, column=2, value=float(vals["qty"]))
        c = ws.cell(row=row, column=3, value=_money(vals["revenue"]))
        c.number_format = MONEY_FMT
        if i % 2 == 0:
            for col in range(1, 4):
                ws.cell(row=row, column=col).fill = LG_FILL

    # ── Chart 3: Top 10 Produkte (horizontal bar) ─────────────────────────────
    chart_top = BarChart()
    chart_top.type = "bar"
    chart_top.title = "Top 10 Produkte (Anzahl)"
    chart_top.x_axis.title = "Anzahl"
    chart_top.style = 2
    chart_top.width = 22; chart_top.height = 14
    chart_top.add_data(Reference(ws, min_col=2, max_col=2, min_row=TOP_HDR, max_row=TOP_DATA + 9), titles_from_data=True)
    chart_top.set_categories(Reference(ws, min_col=1, min_row=TOP_DATA, max_row=TOP_DATA + 9))
    ws.add_chart(chart_top, f"E{TOP_SEC}")

    # ── Section 4: Platform Vergleich OMK vs Lightspeed ──────────────────────
    PLAT_SEC = TOP_DATA + len(top10) + 2
    ws.cell(row=PLAT_SEC, column=1, value="Platform Vergleich – OMK vs Lightspeed").font = Font(bold=True, size=12, color=GREEN)

    all_months_sorted = sorted(set(list(monthly_stats.keys()) + list(ls_monthly_stats.keys())))
    PLAT_HDR = PLAT_SEC + 1
    plat_hdrs = ["Monat", "OMK Orders", "OMK Umsatz (CHF)", "OMK Ø Basket", "LS Orders", "LS Umsatz (CHF)", "LS Ø Basket", "OMK Anteil %"]
    for col, h in enumerate(plat_hdrs, start=1):
        c = ws.cell(row=PLAT_HDR, column=col, value=h)
        c.font = H_FONT; c.fill = H_FILL; c.alignment = Alignment(horizontal="center")

    PLAT_DATA = PLAT_HDR + 1
    total_ls_orders = 0
    total_ls_rev = Decimal("0")
    for i, mk in enumerate(all_months_sorted):
        row = PLAT_DATA + i
        yr, mn = int(mk[:4]), int(mk[5:7])
        omk_s = monthly_stats.get(mk, {})
        ls_s  = ls_monthly_stats.get(mk, {})
        omk_n   = omk_s.get("orders", 0)
        omk_rev = omk_s.get("revenue", Decimal("0"))
        ls_n    = ls_s.get("orders", 0)
        ls_rev  = ls_s.get("revenue", Decimal("0"))
        omk_avg = _money(omk_rev / omk_n) if omk_n else 0.0
        ls_avg  = _money(ls_rev / ls_n) if ls_n else 0.0
        total_n = omk_n + ls_n
        omk_pct = round(omk_n / total_n * 100, 1) if total_n else 0.0
        total_ls_orders += ls_n
        total_ls_rev += ls_rev

        ws.cell(row=row, column=1, value=f"{MONTH_DE[mn]} {yr}")
        ws.cell(row=row, column=2, value=omk_n)
        c = ws.cell(row=row, column=3, value=_money(omk_rev)); c.number_format = MONEY_FMT
        c = ws.cell(row=row, column=4, value=omk_avg); c.number_format = MONEY_FMT
        ws.cell(row=row, column=5, value=ls_n)
        c = ws.cell(row=row, column=6, value=_money(ls_rev)); c.number_format = MONEY_FMT
        c = ws.cell(row=row, column=7, value=ls_avg); c.number_format = MONEY_FMT
        c = ws.cell(row=row, column=8, value=omk_pct); c.number_format = "0.0%"
        if i % 2 == 0:
            for col in range(1, 9):
                ws.cell(row=row, column=col).fill = LG_FILL

    PLAT_TOT = PLAT_DATA + len(all_months_sorted)
    total_comb = total_orders + total_ls_orders
    omk_avg_all = _money(total_revenue / total_orders) if total_orders else 0.0
    ls_avg_all  = _money(total_ls_rev / total_ls_orders) if total_ls_orders else 0.0
    omk_pct_all = round(total_orders / total_comb * 100, 1) if total_comb else 0.0
    plat_totals = [("TOTAL", True, None), (total_orders, True, None),
                   (_money(total_revenue), True, MONEY_FMT), (omk_avg_all, True, MONEY_FMT),
                   (total_ls_orders, True, None), (_money(total_ls_rev), True, MONEY_FMT),
                   (ls_avg_all, True, MONEY_FMT), (omk_pct_all, True, "0.0%")]
    for col, (val, bold, fmt) in enumerate(plat_totals, start=1):
        c = ws.cell(row=PLAT_TOT, column=col, value=val)
        c.font = Font(bold=bold); c.fill = T_FILL
        if fmt: c.number_format = fmt

    note_row = PLAT_TOT + 1
    note = ws.cell(row=note_row, column=1, value="LS = Lightspeed (traditionelles Kassensystem) · OMK = ORDERMONKEY Kiosk/App")
    note.font = Font(size=8, italic=True, color="888888")

    # ── Monthly Sheets ────────────────────────────────────────────────────────
    for month_key in sorted_months:
        yr, mn = int(month_key[:4]), int(month_key[5:7])
        ws_m = workbook.create_sheet(title=f"{MONTH_DE[mn]} {yr}")

        for col, label in enumerate(["Produkt", "Anzahl", "Umsatz (CHF)"], start=1):
            c = ws_m.cell(row=1, column=col, value=label)
            c.font = H_FONT; c.fill = H_FILL; c.alignment = Alignment(horizontal="center")

        products = monthly_products[month_key]
        row_idx = 2
        for name, vals in sorted(products.items(), key=lambda x: -x[1]["qty"]):
            ws_m.cell(row=row_idx, column=1, value=name)
            ws_m.cell(row=row_idx, column=2, value=float(vals["qty"]))
            c = ws_m.cell(row=row_idx, column=3, value=_money(vals["revenue"]))
            c.number_format = '#,##0.00'
            row_idx += 1

        tq = sum(v["qty"] for v in products.values())
        tr = sum(v["revenue"] for v in products.values())
        ws_m.cell(row=row_idx, column=1, value="TOTAL").font = Font(bold=True)
        ws_m.cell(row=row_idx, column=2, value=float(tq)).font = Font(bold=True)
        c = ws_m.cell(row=row_idx, column=3, value=_money(tr))
        c.font = Font(bold=True); c.number_format = '#,##0.00'

        month_tips = monthly_stats.get(month_key, {}).get("tips", Decimal("0"))
        row_idx += 1
        ws_m.cell(row=row_idx, column=1, value="Trinkgeld").font = Font(bold=True, color="1B6B3A")
        c = ws_m.cell(row=row_idx, column=3, value=_money(month_tips))
        c.font = Font(bold=True, color="1B6B3A"); c.number_format = '#,##0.00'

        ws_m.column_dimensions["A"].width = 38
        ws_m.column_dimensions["B"].width = 10
        ws_m.column_dimensions["C"].width = 16

    if not workbook.sheetnames:
        ws_e = workbook.create_sheet(title="Keine Daten")
        ws_e.cell(row=1, column=1, value="Keine Bestellungen im gewählten Zeitraum gefunden.")

    output = BytesIO()
    workbook.save(output)
    return output.getvalue(), errors, events


def build_mit_und_ohne_report(req: RunRequest) -> Tuple[bytes, List[str], List[ProgressEvent]]:
    """KPI-Report für Mit & Ohne: Standortübersicht, Yaprak-Breakdown, Monatstrend."""
    from openpyxl.chart import BarChart, Reference
    import json as _json

    try:
        import zoneinfo
        _TZ = zoneinfo.ZoneInfo("Europe/Zurich")
    except Exception:
        _TZ = None

    MONTH_DE = [
        "", "Januar", "Februar", "März", "April", "Mai", "Juni",
        "Juli", "August", "September", "Oktober", "November", "Dezember",
    ]

    MUO_DRINK_SIGNALS = [
        "ayran", "coca", "cola", "fanta", "sprite", "rivella",
        "valser", "wasser", "san benedetto", "red bull", "eistee",
        "ice tea", "mineralwasser", "getränk",
    ]
    YAPRAK_SIGNALS = ("yaprak",)
    YAPRAK_SIZES = ("120g", "150g", "180g")

    def _is_drink_muo(name: str) -> bool:
        n = name.lower()
        return any(s in n for s in MUO_DRINK_SIGNALS)

    def _modifier_size(product: Dict[str, Any]) -> str | None:
        for mod in (product.get("OrderProductModifiers") or []):
            if not isinstance(mod, dict):
                continue
            name_raw = str(mod.get("Name") or "")
            try:
                parsed = _json.loads(name_raw)
                if isinstance(parsed, dict):
                    for v in parsed.values():
                        if isinstance(v, str) and v.strip() in YAPRAK_SIZES:
                            return v.strip()
            except Exception:
                pass
            for size in YAPRAK_SIZES:
                if size in name_raw:
                    return size
        return None

    branch_ids = list(MIT_UND_OHNE_BRANCHES.keys())
    branch_names = MIT_UND_OHNE_BRANCHES

    def _new_bs() -> Dict[str, Any]:
        return {
            "orders": 0,
            "revenue": Decimal("0"),
            "tips": Decimal("0"),
            "food_orders": 0,
            "upsell_orders": 0,
            "yaprak_120": 0,
            "yaprak_150": 0,
            "yaprak_180": 0,
            "device": defaultdict(int),
            "payment": defaultdict(lambda: Decimal("0")),
            "products": {},
        }

    branch_stats: Dict[str, Dict[str, Any]] = {bid: _new_bs() for bid in branch_ids}
    monthly_all: Dict[str, Dict[str, Any]] = {}
    branch_monthly: Dict[str, Dict[str, Dict[str, Any]]] = {bid: {} for bid in branch_ids}

    orders, events, errors = fetch_accounting_orders(req)
    any_ok = any(e.status == "ok" for e in events)
    if not orders and errors and not any_ok:
        raise RuntimeError("Export failed – no rows collected. Errors: " + "; ".join(errors[:5]))

    orders = _deduplicate_retry_orders(orders)
    seen_orders: set[str] = set()
    all_drink_qty = Decimal("0")
    all_drink_revenue = Decimal("0")

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if not item_id or item_id in seen_orders:
            continue
        seen_orders.add(item_id)

        branch_uuid = _normalize_branch_id(str(order.get("BranchUUID") or ""))
        if branch_uuid not in branch_stats:
            continue

        create_raw = str(order.get("CreateDate") or "")
        try:
            dt_utc = datetime.fromisoformat(create_raw.replace("Z", "+00:00"))
            dt_local = dt_utc.astimezone(_TZ) if _TZ else dt_utc
        except Exception:
            continue

        month_key = dt_local.strftime("%Y-%m")
        if month_key not in monthly_all:
            monthly_all[month_key] = {"orders": 0, "revenue": Decimal("0")}
        if month_key not in branch_monthly[branch_uuid]:
            branch_monthly[branch_uuid][month_key] = {"orders": 0, "revenue": Decimal("0")}

        device_type = str((order.get("Device") or {}).get("DeviceType") or "").strip().upper() or "UNBEKANNT"
        payment_method = str(order.get("PaymentMethod") or "").strip() or "Unbekannt"
        tip_amount = _decimal(order.get("TipAmount"))

        bs = branch_stats[branch_uuid]
        order_has_paid = False
        order_has_food = False
        order_has_drink = False
        order_revenue = Decimal("0")

        for product in (order.get("OrderProducts") or []):
            if not isinstance(product, dict):
                continue
            unit_price = _decimal(product.get("UnitPrice"))
            if unit_price <= Decimal("0"):
                continue

            name = _extract_de_name(product.get("Name") or "")
            qty = _decimal(product.get("Quantity"))
            if not name or qty <= 0:
                continue

            mod_total = _modifier_total(product)
            revenue = (unit_price * qty) + mod_total - _decimal(product.get("DiscountAmount"))
            if revenue < Decimal("0"):
                revenue = Decimal("0")

            order_has_paid = True
            order_revenue += revenue

            if _is_drink_muo(name):
                order_has_drink = True
                all_drink_qty += qty
                all_drink_revenue += revenue
            else:
                order_has_food = True
                name_lower = name.lower()
                if any(s in name_lower for s in YAPRAK_SIGNALS):
                    size = _modifier_size(product)
                    if size == "120g":
                        bs["yaprak_120"] += int(qty)
                    elif size == "150g":
                        bs["yaprak_150"] += int(qty)
                    elif size == "180g":
                        bs["yaprak_180"] += int(qty)

            if name not in bs["products"]:
                bs["products"][name] = {"qty": Decimal("0"), "revenue": Decimal("0")}
            bs["products"][name]["qty"] += qty
            bs["products"][name]["revenue"] += revenue

        if order_has_paid:
            bs["orders"] += 1
            bs["revenue"] += order_revenue
            bs["tips"] += tip_amount
            bs["device"][device_type] += 1
            bs["payment"][payment_method] += order_revenue
            monthly_all[month_key]["orders"] += 1
            monthly_all[month_key]["revenue"] += order_revenue
            branch_monthly[branch_uuid][month_key]["orders"] += 1
            branch_monthly[branch_uuid][month_key]["revenue"] += order_revenue
            if order_has_food:
                bs["food_orders"] += 1
                if order_has_drink:
                    bs["upsell_orders"] += 1

    # ── Totals ────────────────────────────────────────────────────────────────
    total_orders = sum(bs["orders"] for bs in branch_stats.values())
    total_revenue = sum(bs["revenue"] for bs in branch_stats.values())
    total_tips = sum(bs["tips"] for bs in branch_stats.values())
    total_food_orders = sum(bs["food_orders"] for bs in branch_stats.values())
    total_upsell = sum(bs["upsell_orders"] for bs in branch_stats.values())
    total_upsell_rate = Decimal(total_upsell) / total_food_orders if total_food_orders else Decimal("0")
    avg_basket = total_revenue / total_orders if total_orders else Decimal("0")
    avg_drink_price = all_drink_revenue / all_drink_qty if all_drink_qty > 0 else Decimal("5.00")
    total_yaprak_120 = sum(bs["yaprak_120"] for bs in branch_stats.values())
    total_yaprak_150 = sum(bs["yaprak_150"] for bs in branch_stats.values())
    total_yaprak_180 = sum(bs["yaprak_180"] for bs in branch_stats.values())
    total_yaprak = total_yaprak_120 + total_yaprak_150 + total_yaprak_180

    sorted_months = sorted(monthly_all.keys())
    date_range_str = ""
    if sorted_months:
        s_yr, s_mn = int(sorted_months[0][:4]), int(sorted_months[0][5:7])
        e_yr, e_mn = int(sorted_months[-1][:4]), int(sorted_months[-1][5:7])
        date_range_str = f"{MONTH_DE[s_mn]} {s_yr} – {MONTH_DE[e_mn]} {e_yr}"

    # ── Workbook styles ───────────────────────────────────────────────────────
    GREEN        = "1B6B3A"
    LIGHT_GREEN  = "E8F5E9"
    ALT_ROW      = "F1F8E9"
    TOTAL_BG     = "C8E6C9"
    WHITE        = "FFFFFF"
    TILE_BG_HEX  = "F0FAF4"
    MONEY_FMT    = '#,##0.00'
    PCT_FMT      = '0.0%'
    INT_FMT      = '#,##0'

    H_FILL   = PatternFill(fill_type="solid", fgColor=GREEN)
    H_FONT   = Font(bold=True, color=WHITE, size=10)
    LG_FILL  = PatternFill(fill_type="solid", fgColor=LIGHT_GREEN)
    ALT_FILL = PatternFill(fill_type="solid", fgColor=ALT_ROW)
    T_FILL   = PatternFill(fill_type="solid", fgColor=TOTAL_BG)
    TILE_FILL = PatternFill(fill_type="solid", fgColor=TILE_BG_HEX)

    def _m(v: Any) -> float:
        """Safe money formatter: converts anything to Decimal before quantizing."""
        if not isinstance(v, Decimal):
            v = _decimal(v)
        return _m(v)

    def _hdr(ws_target, row: int, col: int, value: str, align: str = "center") -> None:
        c = ws_target.cell(row=row, column=col, value=value)
        c.font = H_FONT; c.fill = H_FILL
        c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=True)

    def _alt_fill(ws_target, row: int, ncols: int, idx: int) -> None:
        fill = LG_FILL if idx % 2 == 0 else ALT_FILL
        for col in range(1, ncols + 1):
            ws_target.cell(row=row, column=col).fill = fill

    workbook = Workbook()
    workbook.remove(workbook.active)

    # ── Sheet 1: Standort-Übersicht ───────────────────────────────────────────
    ws = workbook.create_sheet(title="📊 Standort-Übersicht")
    ws.sheet_view.showGridLines = False
    ws.page_setup.paperSize = 9
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1

    ws["A1"] = "Mit & Ohne – KPI Report"
    ws["A1"].font = Font(bold=True, size=22, color=GREEN)
    ws.merge_cells("A1:J1")
    ws.row_dimensions[1].height = 38

    ws["A2"] = date_range_str
    ws["A2"].font = Font(italic=True, size=11, color="555555")
    ws.merge_cells("A2:J2")
    ws.row_dimensions[2].height = 18

    # KPI tiles (row 4-6)
    tiles = [
        ("Gesamtumsatz", _m(total_revenue), MONEY_FMT),
        ("Bestellungen", total_orders, INT_FMT),
        ("Ø Bestellwert", _m(avg_basket), MONEY_FMT),
        ("Trinkgeld Total", _m(total_tips), MONEY_FMT),
        ("Upsell-Rate", float(total_upsell_rate), PCT_FMT),
    ]
    for i, (label, val, fmt) in enumerate(tiles):
        col = i * 2 + 1
        c_lbl = ws.cell(row=4, column=col, value=label)
        c_lbl.font = Font(size=9, color="666666", bold=True)
        c_lbl.fill = TILE_FILL
        c_lbl.alignment = Alignment(horizontal="center")
        ws.merge_cells(start_row=4, start_column=col, end_row=4, end_column=col + 1)
        c_val = ws.cell(row=5, column=col, value=val)
        c_val.font = Font(bold=True, size=15, color=GREEN)
        c_val.fill = TILE_FILL
        c_val.number_format = fmt
        c_val.alignment = Alignment(horizontal="center", vertical="center")
        ws.merge_cells(start_row=5, start_column=col, end_row=5, end_column=col + 1)
    ws.row_dimensions[4].height = 14
    ws.row_dimensions[5].height = 28

    # Section 1: Branch summary
    SEC1 = 7
    ws.cell(row=SEC1, column=1, value="Standort-Übersicht").font = Font(bold=True, size=12, color=GREEN)
    HDR1 = SEC1 + 1
    s1_hdrs = ["Standort", "Bestellungen", "Umsatz (CHF)", "Ø Bestellwert", "Trinkgeld", "Essen-Orders", "Upsell-Orders", "Upsell-Rate", "Yaprak Total"]
    for col, h in enumerate(s1_hdrs, start=1):
        _hdr(ws, HDR1, col, h)
    ws.row_dimensions[HDR1].height = 28

    D1 = HDR1 + 1
    for i, bid in enumerate(branch_ids):
        bs = branch_stats[bid]
        row = D1 + i
        n = bs["orders"]
        rev = bs["revenue"]
        avg_b = rev / n if n else Decimal("0")
        fo = bs["food_orders"]
        uo = bs["upsell_orders"]
        ur = Decimal(uo) / fo if fo else Decimal("0")
        yq = bs["yaprak_120"] + bs["yaprak_150"] + bs["yaprak_180"]

        ws.cell(row=row, column=1, value=branch_names[bid])
        ws.cell(row=row, column=2, value=n)
        c = ws.cell(row=row, column=3, value=_m(rev)); c.number_format = MONEY_FMT
        c = ws.cell(row=row, column=4, value=_m(avg_b)); c.number_format = MONEY_FMT
        c = ws.cell(row=row, column=5, value=_m(bs["tips"])); c.number_format = MONEY_FMT
        ws.cell(row=row, column=6, value=fo)
        ws.cell(row=row, column=7, value=uo)
        c = ws.cell(row=row, column=8, value=float(ur)); c.number_format = PCT_FMT
        ws.cell(row=row, column=9, value=yq)
        _alt_fill(ws, row, 9, i)

    TOT1 = D1 + len(branch_ids)
    tot1_vals = [
        ("TOTAL", None), (total_orders, INT_FMT), (_m(total_revenue), MONEY_FMT),
        (_m(avg_basket), MONEY_FMT), (_m(total_tips), MONEY_FMT),
        (total_food_orders, None), (total_upsell, None),
        (float(total_upsell_rate), PCT_FMT), (total_yaprak, None),
    ]
    for col, (val, fmt) in enumerate(tot1_vals, start=1):
        c = ws.cell(row=TOT1, column=col, value=val)
        c.font = Font(bold=True); c.fill = T_FILL
        if fmt: c.number_format = fmt

    col_widths = [("A", 16), ("B", 14), ("C", 16), ("D", 16), ("E", 15), ("F", 13), ("G", 14), ("H", 13), ("I", 13)]
    for ltr, w in col_widths:
        ws.column_dimensions[ltr].width = w

    chart_rev = BarChart()
    chart_rev.type = "col"; chart_rev.title = "Umsatz pro Standort (CHF)"
    chart_rev.y_axis.title = "CHF"; chart_rev.style = 2
    chart_rev.width = 22; chart_rev.height = 14
    chart_rev.add_data(Reference(ws, min_col=3, max_col=3, min_row=HDR1, max_row=TOT1 - 1), titles_from_data=True)
    chart_rev.set_categories(Reference(ws, min_col=1, min_row=D1, max_row=TOT1 - 1))
    ws.add_chart(chart_rev, "K7")

    # Section 2: Upsell analysis
    UP_SEC = TOT1 + 2
    ws.cell(row=UP_SEC, column=1, value="Upselling Analyse").font = Font(bold=True, size=12, color=GREEN)
    UP_HDR = UP_SEC + 1
    for col, h in enumerate(["Kennzahl", "Wert"], start=1):
        _hdr(ws, UP_HDR, col, h)

    food_no_drink = total_food_orders - total_upsell
    upsell_rows = [
        ("Total Essen-Orders (alle Standorte)", total_food_orders, None, False),
        ("davon mit Getränk (Upsell)", total_upsell, None, False),
        ("Essen-Orders OHNE Getränk", food_no_drink, None, False),
        ("Aktuelle Upsell-Rate", float(total_upsell_rate), PCT_FMT, True),
        ("Ø Getränkepreis (CHF)", _m(avg_drink_price), MONEY_FMT, False),
        ("─── Upsell-Potenzial ───", "", None, False),
        ("Zusatz-Umsatz bei 40% Ziel",
         _m(max(Decimal("0"), Decimal("0.4") * total_food_orders - total_upsell) * avg_drink_price),
         MONEY_FMT, True),
        ("Zusatz-Umsatz bei 60% Ziel",
         _m(max(Decimal("0"), Decimal("0.6") * total_food_orders - total_upsell) * avg_drink_price),
         MONEY_FMT, True),
        ("Zusatz-Umsatz bei 80% Ziel",
         _m(max(Decimal("0"), Decimal("0.8") * total_food_orders - total_upsell) * avg_drink_price),
         MONEY_FMT, True),
    ]
    for i, (label, val, fmt, bold) in enumerate(upsell_rows):
        row = UP_HDR + 1 + i
        c1 = ws.cell(row=row, column=1, value=label)
        c2 = ws.cell(row=row, column=2, value=val)
        if bold:
            c1.font = Font(bold=True); c2.font = Font(bold=True, color=GREEN)
        if fmt:
            c2.number_format = fmt
        if i % 2 == 0:
            c1.fill = LG_FILL; c2.fill = LG_FILL
    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 18

    # ── Sheet 2: Yaprak Breakdown ─────────────────────────────────────────────
    ws2 = workbook.create_sheet(title="🥙 Yaprak Breakdown")
    ws2.sheet_view.showGridLines = False
    ws2.page_setup.paperSize = 9; ws2.page_setup.orientation = "landscape"

    ws2["A1"] = "Yaprak Grössenbreakdown"
    ws2["A1"].font = Font(bold=True, size=18, color=GREEN)
    ws2.merge_cells("A1:J1"); ws2.row_dimensions[1].height = 32

    ws2["A2"] = date_range_str
    ws2["A2"].font = Font(italic=True, size=10, color="555555")
    ws2.merge_cells("A2:J2")

    HDR_Y = 4
    y_hdrs = ["Standort", "120g Qty", "120g Anteil", "150g Qty", "150g Anteil", "180g Qty", "180g Anteil", "Total Qty", "Total Anteil", "Yaprak Umsatz"]
    for col, h in enumerate(y_hdrs, start=1):
        _hdr(ws2, HDR_Y, col, h)
    ws2.row_dimensions[HDR_Y].height = 30

    D_Y = HDR_Y + 1
    for i, bid in enumerate(branch_ids):
        bs = branch_stats[bid]
        row = D_Y + i
        q120, q150, q180 = bs["yaprak_120"], bs["yaprak_150"], bs["yaprak_180"]
        qt = q120 + q150 + q180
        p120 = q120 / qt if qt else 0
        p150 = q150 / qt if qt else 0
        p180 = q180 / qt if qt else 0
        pt_of_total = qt / total_yaprak if total_yaprak else 0
        yaprak_rev = sum(
            (vals["revenue"] for name, vals in bs["products"].items()
             if any(s in name.lower() for s in YAPRAK_SIGNALS)),
            Decimal("0"),
        )

        ws2.cell(row=row, column=1, value=branch_names[bid])
        ws2.cell(row=row, column=2, value=q120)
        c = ws2.cell(row=row, column=3, value=p120); c.number_format = PCT_FMT
        ws2.cell(row=row, column=4, value=q150)
        c = ws2.cell(row=row, column=5, value=p150); c.number_format = PCT_FMT
        ws2.cell(row=row, column=6, value=q180)
        c = ws2.cell(row=row, column=7, value=p180); c.number_format = PCT_FMT
        ws2.cell(row=row, column=8, value=qt)
        c = ws2.cell(row=row, column=9, value=pt_of_total); c.number_format = PCT_FMT
        c = ws2.cell(row=row, column=10, value=_m(yaprak_rev)); c.number_format = MONEY_FMT
        _alt_fill(ws2, row, 10, i)

    TOT_Y = D_Y + len(branch_ids)
    total_yaprak_rev = sum(
        (sum(
            (vals["revenue"] for name, vals in bs["products"].items()
             if any(s in name.lower() for s in YAPRAK_SIGNALS)),
            Decimal("0"),
        ) for bs in branch_stats.values()),
        Decimal("0"),
    )
    p120_t = total_yaprak_120 / total_yaprak if total_yaprak else 0
    p150_t = total_yaprak_150 / total_yaprak if total_yaprak else 0
    p180_t = total_yaprak_180 / total_yaprak if total_yaprak else 0
    ty_vals = [
        ("TOTAL", None), (total_yaprak_120, None), (p120_t, PCT_FMT),
        (total_yaprak_150, None), (p150_t, PCT_FMT),
        (total_yaprak_180, None), (p180_t, PCT_FMT),
        (total_yaprak, None), (1.0 if total_yaprak else 0, PCT_FMT),
        (_m(total_yaprak_rev), MONEY_FMT),
    ]
    for col, (val, fmt) in enumerate(ty_vals, start=1):
        c = ws2.cell(row=TOT_Y, column=col, value=val)
        c.font = Font(bold=True); c.fill = T_FILL
        if fmt: c.number_format = fmt

    chart_y = BarChart()
    chart_y.type = "col"; chart_y.grouping = "stacked"
    chart_y.title = "Yaprak Grössenverteilung pro Standort"
    chart_y.y_axis.title = "Anzahl"; chart_y.style = 2
    chart_y.width = 22; chart_y.height = 14
    chart_y.add_data(Reference(ws2, min_col=2, max_col=2, min_row=HDR_Y, max_row=TOT_Y - 1), titles_from_data=True)
    chart_y.add_data(Reference(ws2, min_col=4, max_col=4, min_row=HDR_Y, max_row=TOT_Y - 1), titles_from_data=True)
    chart_y.add_data(Reference(ws2, min_col=6, max_col=6, min_row=HDR_Y, max_row=TOT_Y - 1), titles_from_data=True)
    chart_y.set_categories(Reference(ws2, min_col=1, min_row=D_Y, max_row=TOT_Y - 1))
    ws2.add_chart(chart_y, f"A{TOT_Y + 2}")

    for ltr, w in [("A", 16), ("B", 9), ("C", 12), ("D", 9), ("E", 12), ("F", 9), ("G", 12), ("H", 10), ("I", 12), ("J", 16)]:
        ws2.column_dimensions[ltr].width = w

    # ── Sheet 3: Monthly Trend ────────────────────────────────────────────────
    ws3 = workbook.create_sheet(title="📅 Monatstrend")
    ws3.sheet_view.showGridLines = False
    ws3.page_setup.paperSize = 9; ws3.page_setup.orientation = "landscape"

    ws3["A1"] = "Monatstrend – Umsatz pro Standort (CHF)"
    ws3["A1"].font = Font(bold=True, size=16, color=GREEN)
    ws3.merge_cells(f"A1:{get_column_letter(len(branch_ids) + 2)}1")
    ws3.row_dimensions[1].height = 30
    ws3["A2"] = date_range_str
    ws3["A2"].font = Font(italic=True, size=10, color="555555")

    HDR_T = 4
    t_hdrs = ["Monat"] + [branch_names[bid] for bid in branch_ids] + ["Total"]
    for col, h in enumerate(t_hdrs, start=1):
        _hdr(ws3, HDR_T, col, h)
    ws3.row_dimensions[HDR_T].height = 28

    D_T = HDR_T + 1
    for i, mk in enumerate(sorted_months):
        row = D_T + i
        yr, mn = int(mk[:4]), int(mk[5:7])
        ws3.cell(row=row, column=1, value=f"{MONTH_DE[mn]} {yr}")
        month_total = Decimal("0")
        for j, bid in enumerate(branch_ids):
            rev = branch_monthly[bid].get(mk, {}).get("revenue", Decimal("0"))
            month_total += rev
            c = ws3.cell(row=row, column=j + 2, value=_m(rev)); c.number_format = MONEY_FMT
        c = ws3.cell(row=row, column=len(branch_ids) + 2, value=_m(month_total))
        c.number_format = MONEY_FMT; c.font = Font(bold=True)
        _alt_fill(ws3, row, len(branch_ids) + 2, i)

    TOT_T = D_T + len(sorted_months)
    ws3.cell(row=TOT_T, column=1, value="TOTAL").font = Font(bold=True)
    ws3.cell(row=TOT_T, column=1).fill = T_FILL
    for j, bid in enumerate(branch_ids):
        c = ws3.cell(row=TOT_T, column=j + 2, value=_m(branch_stats[bid]["revenue"]))
        c.font = Font(bold=True); c.fill = T_FILL; c.number_format = MONEY_FMT
    c = ws3.cell(row=TOT_T, column=len(branch_ids) + 2, value=_m(total_revenue))
    c.font = Font(bold=True); c.fill = T_FILL; c.number_format = MONEY_FMT

    ws3.column_dimensions["A"].width = 18
    for j in range(len(branch_ids)):
        ws3.column_dimensions[get_column_letter(j + 2)].width = 16
    ws3.column_dimensions[get_column_letter(len(branch_ids) + 2)].width = 14

    chart_t = BarChart()
    chart_t.type = "col"; chart_t.title = "Monatlicher Umsatz pro Standort (CHF)"
    chart_t.y_axis.title = "CHF"; chart_t.style = 2; chart_t.grouping = "clustered"
    chart_t.width = 28; chart_t.height = 16
    for j in range(len(branch_ids)):
        chart_t.add_data(Reference(ws3, min_col=j + 2, max_col=j + 2, min_row=HDR_T, max_row=TOT_T - 1), titles_from_data=True)
    chart_t.set_categories(Reference(ws3, min_col=1, min_row=D_T, max_row=TOT_T - 1))
    ws3.add_chart(chart_t, f"A{TOT_T + 2}")

    # ── Sheet 4: Payment & Devices ────────────────────────────────────────────
    ws4 = workbook.create_sheet(title="💳 Zahlungen & Geräte")
    ws4.sheet_view.showGridLines = False

    ws4["A1"] = "Zahlungsmethoden & Gerätenutzung"
    ws4["A1"].font = Font(bold=True, size=16, color=GREEN)
    ws4.merge_cells("A1:H1"); ws4.row_dimensions[1].height = 30
    ws4["A2"] = date_range_str
    ws4["A2"].font = Font(italic=True, size=10, color="555555")

    ws4.cell(row=4, column=1, value="Zahlungsmethoden pro Standort (CHF)").font = Font(bold=True, size=12, color=GREEN)
    all_pay_methods = sorted({pm for bs in branch_stats.values() for pm in bs["payment"].keys()})
    HDR_P = 5
    for col, h in enumerate(["Standort"] + all_pay_methods + ["Total"], start=1):
        _hdr(ws4, HDR_P, col, h)
    ws4.row_dimensions[HDR_P].height = 28

    D_P = HDR_P + 1
    for i, bid in enumerate(branch_ids):
        bs = branch_stats[bid]
        row = D_P + i
        ws4.cell(row=row, column=1, value=branch_names[bid])
        total_branch_pay = Decimal("0")
        for j, pm in enumerate(all_pay_methods):
            val = bs["payment"].get(pm, Decimal("0"))
            total_branch_pay += val
            c = ws4.cell(row=row, column=j + 2, value=_m(val)); c.number_format = MONEY_FMT
        c = ws4.cell(row=row, column=len(all_pay_methods) + 2, value=_m(total_branch_pay))
        c.number_format = MONEY_FMT; c.font = Font(bold=True)
        _alt_fill(ws4, row, len(all_pay_methods) + 2, i)

    TOT_P = D_P + len(branch_ids)
    ws4.cell(row=TOT_P, column=1, value="TOTAL").font = Font(bold=True)
    ws4.cell(row=TOT_P, column=1).fill = T_FILL
    for j, pm in enumerate(all_pay_methods):
        val = sum(bs["payment"].get(pm, Decimal("0")) for bs in branch_stats.values())
        c = ws4.cell(row=TOT_P, column=j + 2, value=_m(val))
        c.font = Font(bold=True); c.fill = T_FILL; c.number_format = MONEY_FMT
    c = ws4.cell(row=TOT_P, column=len(all_pay_methods) + 2, value=_m(total_revenue))
    c.font = Font(bold=True); c.fill = T_FILL; c.number_format = MONEY_FMT

    # Device section
    DEV_SEC = TOT_P + 2
    ws4.cell(row=DEV_SEC, column=1, value="Gerätenutzung pro Standort (Anzahl Bestellungen)").font = Font(bold=True, size=12, color=GREEN)
    all_devices = sorted({dev for bs in branch_stats.values() for dev in bs["device"].keys()})
    HDR_D = DEV_SEC + 1
    for col, h in enumerate(["Standort"] + all_devices + ["Total"], start=1):
        _hdr(ws4, HDR_D, col, h)

    D_D = HDR_D + 1
    for i, bid in enumerate(branch_ids):
        bs = branch_stats[bid]
        row = D_D + i
        ws4.cell(row=row, column=1, value=branch_names[bid])
        for j, dev in enumerate(all_devices):
            ws4.cell(row=row, column=j + 2, value=bs["device"].get(dev, 0))
        ws4.cell(row=row, column=len(all_devices) + 2, value=bs["orders"]).font = Font(bold=True)
        _alt_fill(ws4, row, len(all_devices) + 2, i)

    TOT_D = D_D + len(branch_ids)
    ws4.cell(row=TOT_D, column=1, value="TOTAL").font = Font(bold=True)
    ws4.cell(row=TOT_D, column=1).fill = T_FILL
    for j, dev in enumerate(all_devices):
        val = sum(bs["device"].get(dev, 0) for bs in branch_stats.values())
        c = ws4.cell(row=TOT_D, column=j + 2, value=val)
        c.font = Font(bold=True); c.fill = T_FILL
    c = ws4.cell(row=TOT_D, column=len(all_devices) + 2, value=total_orders)
    c.font = Font(bold=True); c.fill = T_FILL

    ws4.column_dimensions["A"].width = 18
    for j in range(max(len(all_pay_methods), len(all_devices)) + 2):
        ws4.column_dimensions[get_column_letter(j + 2)].width = 15

    # ── Sheets 5-9: Per-Branch ────────────────────────────────────────────────
    for bid in branch_ids:
        bs = branch_stats[bid]
        bname = branch_names[bid]
        ws_b = workbook.create_sheet(title=f"🏪 {bname}")
        ws_b.sheet_view.showGridLines = False

        ws_b.cell(row=1, column=1, value=f"Mit & Ohne – {bname}").font = Font(bold=True, size=14, color=GREEN)
        ws_b.merge_cells("A1:D1"); ws_b.row_dimensions[1].height = 28
        ws_b.cell(row=2, column=1, value=date_range_str).font = Font(italic=True, size=10, color="555555")
        ws_b.merge_cells("A2:D2")

        n_b = bs["orders"]
        fo_b = bs["food_orders"]
        uo_b = bs["upsell_orders"]
        ur_b = float(Decimal(uo_b) / fo_b if fo_b else Decimal("0"))
        kpi_line = (
            f"Bestellungen: {n_b}  |  Umsatz: CHF {_m(bs['revenue']):,.2f}  |  "
            f"Trinkgeld: CHF {_m(bs['tips']):,.2f}  |  Upsell-Rate: {ur_b:.1%}"
        )
        ws_b.cell(row=3, column=1, value=kpi_line).font = Font(size=10, color="333333")
        ws_b.merge_cells("A3:D3")

        for col, h in enumerate(["Produkt", "Anzahl", "Umsatz (CHF)", "Anteil"], start=1):
            _hdr(ws_b, 5, col, h)
        ws_b.row_dimensions[5].height = 22

        products_sorted = sorted(bs["products"].items(), key=lambda x: -x[1]["qty"])
        total_b_rev = bs["revenue"] if bs["revenue"] > Decimal("0") else Decimal("1")
        for i, (name, vals) in enumerate(products_sorted):
            row = 6 + i
            ws_b.cell(row=row, column=1, value=name)
            ws_b.cell(row=row, column=2, value=float(vals["qty"]))
            c = ws_b.cell(row=row, column=3, value=_m(vals["revenue"])); c.number_format = MONEY_FMT
            c = ws_b.cell(row=row, column=4, value=float(vals["revenue"] / total_b_rev)); c.number_format = PCT_FMT
            _alt_fill(ws_b, row, 4, i)

        TOT_B = 6 + len(products_sorted)
        ws_b.cell(row=TOT_B, column=1, value="TOTAL").font = Font(bold=True)
        ws_b.cell(row=TOT_B, column=1).fill = T_FILL
        ws_b.cell(row=TOT_B, column=2, value=float(sum(v["qty"] for v in bs["products"].values()))).font = Font(bold=True)
        ws_b.cell(row=TOT_B, column=2).fill = T_FILL
        c = ws_b.cell(row=TOT_B, column=3, value=_m(bs["revenue"]))
        c.font = Font(bold=True); c.fill = T_FILL; c.number_format = MONEY_FMT
        c = ws_b.cell(row=TOT_B, column=4, value=1.0)
        c.font = Font(bold=True); c.fill = T_FILL; c.number_format = PCT_FMT

        tip_row = TOT_B + 1
        TIP_FILL = PatternFill(fill_type="solid", fgColor=TILE_BG_HEX)
        ws_b.cell(row=tip_row, column=1, value="Trinkgeld").font = Font(bold=True, color=GREEN)
        ws_b.cell(row=tip_row, column=1).fill = TIP_FILL
        c = ws_b.cell(row=tip_row, column=3, value=_m(bs["tips"]))
        c.font = Font(bold=True, color=GREEN); c.number_format = MONEY_FMT; c.fill = TIP_FILL

        q120, q150, q180 = bs["yaprak_120"], bs["yaprak_150"], bs["yaprak_180"]
        if q120 + q150 + q180 > 0:
            yr_start = tip_row + 2
            ws_b.cell(row=yr_start - 1, column=1, value="Yaprak Grössenverteilung").font = Font(bold=True, size=10, color=GREEN)
            qt_b = q120 + q150 + q180
            for j, (size, qty) in enumerate([("120g", q120), ("150g", q150), ("180g", q180)]):
                r = yr_start + j
                ws_b.cell(row=r, column=1, value=size)
                ws_b.cell(row=r, column=2, value=qty)
                c = ws_b.cell(row=r, column=4, value=qty / qt_b if qt_b else 0); c.number_format = PCT_FMT
                _alt_fill(ws_b, r, 4, j)

        for ltr, w in [("A", 38), ("B", 10), ("C", 16), ("D", 10)]:
            ws_b.column_dimensions[ltr].width = w

    if not workbook.sheetnames:
        ws_e = workbook.create_sheet(title="Keine Daten")
        ws_e.cell(row=1, column=1, value="Keine Bestellungen im gewählten Zeitraum gefunden.")

    output = BytesIO()
    workbook.save(output)
    return output.getvalue(), errors, events


def build_accounting_workbook(req: RunRequest) -> Tuple[bytes, List[str], List[ProgressEvent]]:
    orders, events, errors = fetch_accounting_orders(req)
    any_ok = any(event.status == "ok" for event in events)
    if not orders and errors and not any_ok:
        raise RuntimeError("Export failed - no rows collected. Errors: " + "; ".join(errors[:5]))

    orders = _deduplicate_retry_orders(orders)
    summary_rows, storno_rows, payment_rows, detail_rows = _summarize_orders(orders)

    workbook = Workbook()
    summary_sheet = workbook.active
    summary_sheet.title = "Summary"
    summary_sheet.merge_cells("A1:K1")
    summary_sheet["A1"] = f"{_org_label(req.orgId)} Accounting Summary"
    summary_sheet["A1"].font = Font(bold=True, size=16)
    summary_sheet["A1"].alignment = Alignment(horizontal="center")
    summary_sheet["A2"] = "Zeitraum"
    summary_sheet["B2"] = f"{req.startDate or '-'} bis {req.endDate or '-'}"
    summary_sheet["A3"] = "Erstellt am"
    summary_sheet["B3"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    summary_sheet["A5"] = "Gesamt und pro Betrieb"
    summary_sheet["A5"].font = Font(bold=True, size=12)
    summary_sheet.freeze_panes = "A6"

    summary_columns = [
        "Scope",
        "Brutto Verkäufe (vor Storno)",
        "Stornierungen / Gutschriften (Brutto)",
        "Brutto Total (nach Storno)",
        "Netto Total (nach Storno)",
        "Total zu zahlende Mehrwertsteuer 8.1% (nach Storno)",
        "Total zu zahlende Mehrwertsteuer 2.6% (nach Storno)",
        "Total Umsatz mit 8.1 % Mehrwertsteuer (nach Storno)",
        "Total Umsatz mit 2.6 % Mehrwertsteuer (nach Storno)",
        "Total Rabatte",
        "Total Trinkgelder",
    ]
    summary_table_header_row = 6
    summary_sheet.append(summary_columns)
    _style_table_header(summary_sheet, summary_table_header_row)

    summary_data_start = summary_sheet.max_row + 1
    for row in summary_rows:
        summary_sheet.append([row[column] for column in summary_columns])
    summary_data_end = summary_sheet.max_row
    _apply_currency_format(
        summary_sheet, summary_data_start, summary_data_end, range(2, len(summary_columns) + 1)
    )
    if summary_data_start <= summary_data_end:
        for cell in summary_sheet[summary_data_start]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(fill_type="solid", fgColor="F7E4D5")

    storno_title_row = summary_sheet.max_row + 2
    summary_sheet.cell(
        row=storno_title_row,
        column=1,
        value="Stornierungen / Gutschriften nach Betrieb (Stückpreis × stornierte Menge)",
    )
    summary_sheet.cell(row=storno_title_row, column=1).font = Font(bold=True, size=12)
    storno_header_row = storno_title_row + 1
    storno_columns = [
        "Scope",
        "Anzahl Stornierungen",
        "Storno Brutto",
        "Storno Netto",
        "Storno Mehrwertsteuer 8.1%",
        "Storno Mehrwertsteuer 2.6%",
        "Storno Umsatz 8.1 % (Brutto)",
        "Storno Umsatz 2.6 % (Brutto)",
    ]
    summary_sheet.append(storno_columns)
    _style_table_header(summary_sheet, storno_header_row, fill_color="9B2D20")
    storno_data_start = summary_sheet.max_row + 1
    for row in storno_rows:
        summary_sheet.append([row[column] for column in storno_columns])
    storno_data_end = summary_sheet.max_row
    _apply_currency_format(summary_sheet, storno_data_start, storno_data_end, range(3, len(storno_columns) + 1))
    if storno_data_start <= storno_data_end:
        for cell in summary_sheet[storno_data_start]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(fill_type="solid", fgColor="F3D9D5")

    payment_title_row = summary_sheet.max_row + 2
    summary_sheet.cell(row=payment_title_row, column=1, value="Zahlungsmethoden nach Betrieb")
    summary_sheet.cell(row=payment_title_row, column=1).font = Font(bold=True, size=12)
    payment_header_row = payment_title_row + 1
    summary_sheet.append(["Scope", "PaymentMethod", "Total"])
    _style_table_header(summary_sheet, payment_header_row, fill_color="6B6152")
    payment_data_start = summary_sheet.max_row + 1
    for row in payment_rows:
        summary_sheet.append([row["Scope"], row["PaymentMethod"], row["Total Zahlungsmethode"]])
    payment_data_end = summary_sheet.max_row
    _apply_currency_format(summary_sheet, payment_data_start, payment_data_end, [3])

    details_sheet = workbook.create_sheet("Details")
    detail_columns = [
        "BranchName",
        "BranchUUID",
        "ItemId",
        "CreateDate",
        "OrderNumber",
        "OrderType",
        "DeviceType",
        "OrderStatus",
        "PaymentMethod",
        "PaymentReferenceId",
        "TotalAmount",
        "SubTotal",
        "DiscountAmount",
        "TaxAmount",
        "TipAmount",
        "DeliveryCost",
        "ProductName",
        "ProductId",
        "ProductVariationName",
        "CategoryName",
        "Quantity",
        "UnitPrice",
        "LineDiscountAmount",
        "ModifierTotal",
        "TaxRate",
        "LineGrossRevenue",
        "LineNetRevenue",
        "LineTaxAmount",
        "RefundedQuantity",
        "RefundGrossAmount",
        "RefundNetAmount",
        "RefundTaxAmount",
        "RefundedReason",
        "RefundedTime",
    ]
    details_sheet.append(detail_columns)
    _style_table_header(details_sheet, 1, fill_color="1E1B16")
    for row in detail_rows:
        details_sheet.append([row.get(column) for column in detail_columns])
    details_sheet.freeze_panes = "A2"
    details_sheet.auto_filter.ref = details_sheet.dimensions
    if detail_rows:
        money_detail_columns = [
            detail_columns.index(name) + 1
            for name in (
                "TotalAmount",
                "SubTotal",
                "DiscountAmount",
                "TaxAmount",
                "TipAmount",
                "Quantity",
                "UnitPrice",
                "ModifierTotal",
                "TaxRate",
                "LineGrossRevenue",
                "LineNetRevenue",
                "LineTaxAmount",
                "RefundedQuantity",
                "RefundGrossAmount",
                "RefundNetAmount",
                "RefundTaxAmount",
            )
        ]
        _apply_currency_format(details_sheet, 2, details_sheet.max_row, money_detail_columns)

    for sheet in (summary_sheet, details_sheet):
        for index, column_cells in enumerate(sheet.columns, start=1):
            max_length = max(len(str(cell.value or "")) for cell in column_cells)
            sheet.column_dimensions[get_column_letter(index)].width = min(max_length + 2, 40)

    output = BytesIO()
    workbook.save(output)
    return output.getvalue(), errors, events


# ─────────────────────────────────────────────────────────────────────────────
#  Burgermeister – Order Export (one sheet per branch)
# ─────────────────────────────────────────────────────────────────────────────

def build_burgermeister_export(req: RunRequest) -> Tuple[bytes, List[str], List[ProgressEvent]]:
    """
    Export Burgermeister orders as XLSX with one sheet per branch.
    Columns: CreateDate, OrderNumber, TotalAmount, SubTotal, DiscountAmount,
             TaxAmount, TipAmount, PaymentMethod, OrderType.
    """
    orders, events, errors = fetch_accounting_orders(req)
    any_ok = any(event.status == "ok" for event in events)
    if not orders and errors and not any_ok:
        raise RuntimeError("Export failed – no rows collected. Errors: " + "; ".join(errors[:5]))

    orders = _deduplicate_retry_orders(orders)

    # Group by branch name (canonical order from BURGERMEISTER_BRANCHES)
    branch_order: Dict[str, List[Dict[str, Any]]] = {
        name: [] for name in BURGERMEISTER_BRANCHES.values()
    }
    for order in orders:
        branch_id = str(order.get("_queried_branch") or order.get("BranchUUID") or "")
        branch_name = _branch_label(branch_id)
        if branch_name in branch_order:
            branch_order[branch_name].append(order)

    HEADER = [
        "CreateDate", "OrderNumber", "TotalAmount", "SubTotal",
        "DiscountAmount", "TaxAmount", "TipAmount", "PaymentMethod", "OrderType",
    ]
    FILL_HDR = PatternFill(fill_type="solid", fgColor="CC0000")
    FONT_HDR = Font(bold=True, color="FFFFFF", size=10)
    FILL_ALT = PatternFill(fill_type="solid", fgColor="FFF5F5")

    wb = Workbook()
    wb.remove(wb.active)  # remove default empty sheet

    for branch_name, branch_orders in branch_order.items():
        ws = wb.create_sheet(title=branch_name[:31])
        ws.sheet_view.showGridLines = False
        ws.freeze_panes = "A2"

        # Header row
        for col, hdr in enumerate(HEADER, start=1):
            cell = ws.cell(row=1, column=col, value=hdr)
            cell.fill = FILL_HDR
            cell.font = FONT_HDR
            cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 18
        ws.auto_filter.ref = f"A1:{get_column_letter(len(HEADER))}1"

        # Sort by CreateDate ascending
        sorted_orders = sorted(branch_orders, key=lambda o: str(o.get("CreateDate") or ""))

        for row_idx, order in enumerate(sorted_orders, start=2):
            # Parse CreateDate
            raw_date = str(order.get("CreateDate") or "")
            try:
                dt = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
                create_date_str = dt.strftime("%d.%m.%Y %H:%M")
            except Exception:
                create_date_str = raw_date

            row_values = [
                create_date_str,
                order.get("OrderNumber"),
                _money(_decimal(order.get("TotalAmount"))),
                _money(_decimal(order.get("SubTotal"))),
                _money(_decimal(order.get("DiscountAmount"))),
                _money(_decimal(order.get("TaxAmount"))),
                _money(_decimal(order.get("TipAmount"))),
                order.get("PaymentMethod"),
                order.get("OrderType"),
            ]
            bg = FILL_ALT if row_idx % 2 == 0 else None
            for col, val in enumerate(row_values, start=1):
                cell = ws.cell(row=row_idx, column=col, value=val)
                cell.font = Font(size=9)
                if bg:
                    cell.fill = bg
                if col in (3, 4, 5, 6, 7):
                    cell.alignment = Alignment(horizontal="right")
                    cell.number_format = '#,##0.00'

        # Auto column widths
        for col_idx, col_cells in enumerate(ws.columns, start=1):
            max_len = max((len(str(c.value or "")) for c in col_cells), default=8)
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 2, 30)

    if not wb.sheetnames:
        ws = wb.create_sheet("Keine Daten")
        ws.cell(row=1, column=1, value="Keine Bestellungen im gewählten Zeitraum.")

    bm_output = BytesIO()
    wb.save(bm_output)
    return bm_output.getvalue(), errors, events

# ─── No Junk Modifier Report ──────────────────────────────────────────────────

def _parse_modifier_name(raw: str) -> str:
    """Extract display name from a modifier Name field (JSON or plain string)."""
    import json as _json
    raw = (raw or "").strip()
    try:
        parsed = _json.loads(raw)
        if isinstance(parsed, dict):
            for lang in ("de", "en", "fr", "it"):
                v = parsed.get(lang, "")
                if isinstance(v, str) and v.strip():
                    return v.strip()
            for v in parsed.values():
                if isinstance(v, str) and v.strip():
                    return v.strip()
    except Exception:
        pass
    return raw


def _aggregate_modifier_stats(orders: list) -> Dict[str, Any]:
    """Aggregate modifier statistics for a list of (already-deduplicated) orders."""
    mod_stats: Dict[str, Dict] = {}
    prod_stats: Dict[str, Dict] = {}
    total_order_ids: set = set()
    orders_with_mod_ids: set = set()

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if not item_id:
            continue
        total_order_ids.add(item_id)

        order_has_modifier = False
        for product in (order.get("OrderProducts") or []):
            if not isinstance(product, dict):
                continue
            unit_price = _decimal(product.get("UnitPrice"))
            if unit_price <= Decimal("0"):
                continue
            product_name = _extract_de_name(product.get("Name") or "")
            if not product_name:
                continue

            if product_name not in prod_stats:
                prod_stats[product_name] = {"order_ids": set(), "modifiers": {}}
            prod_stats[product_name]["order_ids"].add(item_id)

            for mod in (product.get("OrderProductModifiers") or []):
                if not isinstance(mod, dict):
                    continue
                mod_name = _parse_modifier_name(str(mod.get("Name") or ""))
                if not mod_name:
                    continue
                mod_rev = _decimal(mod.get("Price") or 0) * _decimal(mod.get("Quantity") or 1)

                if mod_name not in mod_stats:
                    mod_stats[mod_name] = {
                        "count": 0, "revenue": Decimal("0"),
                        "order_ids": set(), "products": set(),
                    }
                mod_stats[mod_name]["count"] += 1
                mod_stats[mod_name]["revenue"] += mod_rev
                mod_stats[mod_name]["order_ids"].add(item_id)
                mod_stats[mod_name]["products"].add(product_name)
                order_has_modifier = True

                pm = prod_stats[product_name]["modifiers"]
                if mod_name not in pm:
                    pm[mod_name] = {"count": 0, "revenue": Decimal("0")}
                pm[mod_name]["count"] += 1
                pm[mod_name]["revenue"] += mod_rev

        if order_has_modifier:
            orders_with_mod_ids.add(item_id)

    total_orders = len(total_order_ids)
    paid_rev = sum(
        (s["revenue"] for s in mod_stats.values() if s["revenue"] > Decimal("0")),
        Decimal("0"),
    )

    return {
        "modifier_overview": sorted(
            [
                {
                    "name": name,
                    "count": s["count"],
                    "revenue": float(_money(s["revenue"])),
                    "order_count": len(s["order_ids"]),
                    "order_share_pct": round(len(s["order_ids"]) / total_orders * 100, 1) if total_orders else 0.0,
                    "products": sorted(s["products"]),
                }
                for name, s in mod_stats.items()
            ],
            key=lambda x: -x["count"],
        ),
        "product_matrix": sorted(
            [
                {
                    "product": name,
                    "total_orders": len(s["order_ids"]),
                    "modifiers": sorted(
                        [
                            {
                                "name": mn,
                                "count": mv["count"],
                                "pct": round(mv["count"] / len(s["order_ids"]) * 100, 1) if s["order_ids"] else 0.0,
                                "revenue": float(_money(mv["revenue"])),
                            }
                            for mn, mv in s["modifiers"].items()
                        ],
                        key=lambda x: -x["count"],
                    ),
                }
                for name, s in prod_stats.items()
            ],
            key=lambda x: -x["total_orders"],
        ),
        "summary": {
            "total_orders": total_orders,
            "orders_with_modifiers": len(orders_with_mod_ids),
            "modifier_rate_pct": round(len(orders_with_mod_ids) / total_orders * 100, 1) if total_orders else 0.0,
            "unique_modifiers": len(mod_stats),
            "paid_revenue": float(_money(paid_rev)),
        },
    }


def build_no_junk_modifier_data(req: RunRequest) -> Dict[str, Any]:
    """Fetch orders for No Junk and aggregate modifier statistics (overall + per branch)."""
    orders, _events, errors = fetch_accounting_orders(req)
    orders = _deduplicate_retry_orders(orders)

    # Deduplicate by ItemId across all branches
    seen: set = set()
    unique_orders: list = []
    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if item_id and item_id not in seen:
            seen.add(item_id)
            unique_orders.append(order)

    overall = _aggregate_modifier_stats(unique_orders)

    # Group by queried branch for per-branch sheets
    branch_groups: Dict[str, list] = {}
    for order in unique_orders:
        bid = str(order.get("_queried_branch") or order.get("BranchUUID") or "unknown")
        branch_groups.setdefault(bid, []).append(order)

    per_branch = []
    for bid, b_orders in sorted(branch_groups.items()):
        b_stats = _aggregate_modifier_stats(b_orders)
        per_branch.append({
            "branch_id": bid,
            "branch_name": _branch_label(bid),
            **b_stats,
        })

    return {
        **overall,
        "per_branch": per_branch,
        "client_name": _org_label(req.orgId),
        "errors": errors,
        "period": {"start": req.startDate, "end": req.endDate},
    }


def build_no_junk_modifier_excel(req: RunRequest) -> Tuple[bytes, str, List[str], List[ProgressEvent]]:
    """Build a multi-sheet Excel workbook from the modifier data."""
    data = build_no_junk_modifier_data(req)
    client_name = data["client_name"]
    errors = data["errors"]

    wb = Workbook()

    RED       = "E3051B"
    WHITE     = "FFFFFF"
    H_FONT    = Font(bold=True, color=WHITE, size=10)
    H_FILL    = PatternFill(fill_type="solid", fgColor=RED)
    ALT       = PatternFill(fill_type="solid", fgColor="FFF8F8")
    T_FILL    = PatternFill(fill_type="solid", fgColor="FECACA")
    MONEY_FMT = "#,##0.00"
    PCT_FMT   = "0.0"

    # Sheet 1: Modifier Ubersicht
    ws1 = wb.active
    ws1.title = "Modifier Uebersicht"

    s = data["summary"]
    ws1.cell(row=1, column=1, value=f"{client_name} - Modifier Report").font = Font(bold=True, size=14, color=RED)
    ws1.cell(row=2, column=1, value=f"Zeitraum: {data['period']['start']} - {data['period']['end']}").font = Font(size=9, color="888888")
    ws1.cell(row=3, column=1, value=(
        f"Total Bestellungen: {s['total_orders']}  |  Mit Modifiern: {s['orders_with_modifiers']}"
        f"  |  Modifier-Rate: {s['modifier_rate_pct']}%  |  Unique Modifier: {s['unique_modifiers']}"
        f"  |  Paid Revenue: CHF {s['paid_revenue']:,.2f}"
    )).font = Font(size=9, color="888888")

    hdr1 = ["Modifier", "Anzahl", "In Bestellungen", "Bestellungs-Anteil %", "Umsatz (CHF)", "Produkte"]
    for col, h in enumerate(hdr1, start=1):
        c = ws1.cell(row=5, column=col, value=h)
        c.font = H_FONT
        c.fill = H_FILL
        c.alignment = Alignment(horizontal="center")

    for i, row_data in enumerate(data["modifier_overview"]):
        row = 6 + i
        fill = ALT if i % 2 == 0 else None
        vals = [
            row_data["name"],
            row_data["count"],
            row_data["order_count"],
            row_data["order_share_pct"],
            row_data["revenue"],
            ", ".join(row_data["products"]),
        ]
        for col, val in enumerate(vals, start=1):
            c = ws1.cell(row=row, column=col, value=val)
            if fill:
                c.fill = fill
            if col == 5:
                c.number_format = MONEY_FMT

    tot_row = 6 + len(data["modifier_overview"])
    for col, val in enumerate(
        ["TOTAL", sum(r["count"] for r in data["modifier_overview"]), "", "", s["paid_revenue"], ""],
        start=1,
    ):
        c = ws1.cell(row=tot_row, column=col, value=val)
        c.font = Font(bold=True)
        c.fill = T_FILL
        if col == 5:
            c.number_format = MONEY_FMT

    for col_letter, width in [("A", 30), ("B", 10), ("C", 18), ("D", 22), ("E", 16), ("F", 50)]:
        ws1.column_dimensions[col_letter].width = width

    # Sheet 2: Produkt x Modifier Matrix
    ws2 = wb.create_sheet("Produkt x Modifier")
    ws2.cell(row=1, column=1, value="No Junk - Produkt x Modifier Matrix").font = Font(bold=True, size=14, color=RED)
    ws2.cell(row=2, column=1, value=f"Zeitraum: {data['period']['start']} - {data['period']['end']}").font = Font(size=9, color="888888")

    hdr2 = ["Produkt", "Total Bestellungen", "Modifier", "Anzahl", "Anteil %", "Umsatz (CHF)"]
    for col, h in enumerate(hdr2, start=1):
        c = ws2.cell(row=4, column=col, value=h)
        c.font = H_FONT
        c.fill = H_FILL
        c.alignment = Alignment(horizontal="center")

    row = 5
    for prod in data["product_matrix"]:
        first = True
        for mod in prod["modifiers"]:
            fill = ALT if row % 2 == 0 else None
            ws2.cell(row=row, column=1, value=prod["product"] if first else "").font = Font(bold=True) if first else Font()
            ws2.cell(row=row, column=2, value=prod["total_orders"] if first else "")
            ws2.cell(row=row, column=3, value=mod["name"])
            ws2.cell(row=row, column=4, value=mod["count"])
            c5 = ws2.cell(row=row, column=5, value=mod["pct"])
            c5.number_format = PCT_FMT
            c6 = ws2.cell(row=row, column=6, value=mod["revenue"])
            c6.number_format = MONEY_FMT
            if fill:
                for col in range(1, 7):
                    ws2.cell(row=row, column=col).fill = fill
            first = False
            row += 1
        row += 1

    for col_letter, width in [("A", 28), ("B", 18), ("C", 30), ("D", 10), ("E", 12), ("F", 16)]:
        ws2.column_dimensions[col_letter].width = width

    # Sheets 3+: one sheet per branch
    for branch in data.get("per_branch", []):
        # Excel sheet names max 31 chars
        sheet_name = branch["branch_name"][:31] or branch["branch_id"][:31]
        wsb = wb.create_sheet(sheet_name)

        bs = branch["summary"]
        wsb.cell(row=1, column=1, value=f"{client_name} — {branch['branch_name']}").font = Font(bold=True, size=14, color=RED)
        wsb.cell(row=2, column=1, value=f"Zeitraum: {data['period']['start']} - {data['period']['end']}").font = Font(size=9, color="888888")
        wsb.cell(row=3, column=1, value=(
            f"Total Bestellungen: {bs['total_orders']}  |  Mit Modifiern: {bs['orders_with_modifiers']}"
            f"  |  Modifier-Rate: {bs['modifier_rate_pct']}%  |  Unique Modifier: {bs['unique_modifiers']}"
            f"  |  Paid Revenue: CHF {bs['paid_revenue']:,.2f}"
        )).font = Font(size=9, color="888888")

        for col, h in enumerate(hdr1, start=1):
            c = wsb.cell(row=5, column=col, value=h)
            c.font = H_FONT
            c.fill = H_FILL
            c.alignment = Alignment(horizontal="center")

        for i, row_data in enumerate(branch["modifier_overview"]):
            row = 6 + i
            fill = ALT if i % 2 == 0 else None
            vals = [
                row_data["name"],
                row_data["count"],
                row_data["order_count"],
                row_data["order_share_pct"],
                row_data["revenue"],
                ", ".join(row_data["products"]),
            ]
            for col, val in enumerate(vals, start=1):
                c = wsb.cell(row=row, column=col, value=val)
                if fill:
                    c.fill = fill
                if col == 5:
                    c.number_format = MONEY_FMT

        tot_row = 6 + len(branch["modifier_overview"])
        for col, val in enumerate(
            ["TOTAL", sum(r["count"] for r in branch["modifier_overview"]), "", "", bs["paid_revenue"], ""],
            start=1,
        ):
            c = wsb.cell(row=tot_row, column=col, value=val)
            c.font = Font(bold=True)
            c.fill = T_FILL
            if col == 5:
                c.number_format = MONEY_FMT

        for col_letter, width in [("A", 30), ("B", 10), ("C", 18), ("D", 22), ("E", 16), ("F", 50)]:
            wsb.column_dimensions[col_letter].width = width

    output = BytesIO()
    wb.save(output)
    return output.getvalue(), client_name, errors, []


def build_leopold_dashboard(req: RunRequest) -> Dict[str, Any]:
    """Device-type split dashboard for Leopold, Saas: KIOSK vs Handheld."""
    req.cookie = (req.cookie or "").strip()

    orders, _events, errors = fetch_accounting_orders(req)
    orders = _deduplicate_retry_orders(orders)

    # ── per-device-type buckets ────────────────────────────────────────────────
    dt_keys = ("KIOSK", "HANDHELD", "OTHER")
    buckets: Dict[str, Dict] = {
        k: {
            "order_count": 0,
            "revenue": Decimal("0"),
            "basket_sizes": [],
            "payment_methods": {},
            "products": {},
            "hourly": {str(h): 0 for h in range(24)},
        }
        for k in dt_keys
    }
    daily: Dict[str, Decimal] = {}       # date -> total revenue all devices
    daily_counts: Dict[str, int] = {}    # date -> order count

    seen: set = set()

    for order in orders:
        item_id = str(order.get("ItemId") or "")
        if not item_id or item_id in seen:
            continue
        seen.add(item_id)

        raw_dt = str((order.get("Device") or {}).get("DeviceType") or "").strip().upper()
        if raw_dt == "KIOSK":
            bucket_key = "KIOSK"
        elif raw_dt == "HANDHELD":
            bucket_key = "HANDHELD"
        else:
            bucket_key = "OTHER"

        bucket = buckets[bucket_key]
        bucket["order_count"] += 1

        # revenue
        total = _decimal(order.get("TotalAmount"))
        bucket["revenue"] += total
        basket = _money(total)
        bucket["basket_sizes"].append(basket)

        # daily aggregates
        create_date = str(order.get("CreateDate") or "")
        date_key = create_date[:10]  # YYYY-MM-DD
        if date_key:
            daily[date_key] = daily.get(date_key, Decimal("0")) + total
            daily_counts[date_key] = daily_counts.get(date_key, 0) + 1

        # hourly
        if len(create_date) >= 13:
            try:
                hour = str(int(create_date[11:13]))
                if hour in bucket["hourly"]:
                    bucket["hourly"][hour] += 1
            except ValueError:
                pass

        # payment methods
        pm = str(order.get("PaymentMethod") or "unknown").lower()
        bucket["payment_methods"][pm] = bucket["payment_methods"].get(pm, 0) + 1

        # top products
        for product in (order.get("OrderProducts") or []):
            if not isinstance(product, dict):
                continue
            name = _extract_de_name(product.get("Name") or "")
            qty = int(_decimal(product.get("Quantity") or 1))
            if name:
                bucket["products"][name] = bucket["products"].get(name, 0) + qty

    def _summarize_bucket(b: Dict) -> Dict:
        count = b["order_count"]
        rev = b["revenue"]
        sizes = b["basket_sizes"]
        avg_basket = round(sum(sizes) / len(sizes), 2) if sizes else 0.0
        median_basket = round(sorted(sizes)[len(sizes) // 2], 2) if sizes else 0.0

        top_products = sorted(
            [{"name": k, "qty": v} for k, v in b["products"].items()],
            key=lambda x: -x["qty"],
        )[:15]

        pm_sorted = sorted(
            [{"method": k, "count": v} for k, v in b["payment_methods"].items()],
            key=lambda x: -x["count"],
        )

        hourly_sorted = [{"hour": int(h), "count": c} for h, c in sorted(b["hourly"].items(), key=lambda x: int(x[0]))]

        return {
            "order_count": count,
            "revenue": _money(rev),
            "avg_basket": avg_basket,
            "median_basket": median_basket,
            "payment_methods": pm_sorted,
            "top_products": top_products,
            "hourly": hourly_sorted,
        }

    # daily series sorted by date
    daily_series = sorted(
        [{"date": d, "revenue": _money(v), "orders": daily_counts.get(d, 0)} for d, v in daily.items()],
        key=lambda x: x["date"],
    )

    total_orders = sum(b["order_count"] for b in buckets.values())
    total_revenue = _money(sum(b["revenue"] for b in buckets.values()))

    return {
        "period": {"start": req.startDate, "end": req.endDate},
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "kiosk": _summarize_bucket(buckets["KIOSK"]),
        "handheld": _summarize_bucket(buckets["HANDHELD"]),
        "other": _summarize_bucket(buckets["OTHER"]),
        "daily_series": daily_series,
        "errors": errors,
    }


# ---------------------------------------------------------------------------
# Discount / Voucher Report
# ---------------------------------------------------------------------------

DISCOUNT_QUERY_TEMPLATE = """query findData {
  PlOrders(Model: {PageNumber: {{PAGE_NUMBER}}, Filter: "{ 'OrganizationId': '{{ORG_ID}}', 'BranchUUID': '{{BRANCH_UUID}}' ,'CreateDate': {'$lte': ISODate('{{END_DATE}}'), '$gte': ISODate('{{START_DATE}}') }, 'DiscountAmount': { '$gt': 0 } }", Sort: "{CreateDate: -1}", PageSize: {{PAGE_SIZE}}}) {
    Data {
      ItemId
      CreateDate
      OrderNumber
      BranchUUID
      TotalAmount
      DiscountAmount
      OrderStatus
      OrderProducts {
        Name
        UnitPrice
        UnitPriceWithoutDiscount
        Quantity
        Discount {
          DiscountId
          DiscountName
          DiscountValue
          DiscountType
        }
      }
    }
    TotalCount
    Success
    ErrorMessage
  }
}"""


def _build_discount_payload(req: RunRequest, branch_uuid: str, page_number: int) -> Dict[str, Any]:
    replacements = {
        "{{ORG_ID}}": req.orgId or "",
        "{{BRANCH_UUID}}": branch_uuid,
        "{{PAGE_NUMBER}}": str(page_number),
        "{{PAGE_SIZE}}": str(req.pageSize),
        "{{START_DATE}}": req.startDate or "",
        "{{END_DATE}}": req.endDate or "",
    }
    query = DISCOUNT_QUERY_TEMPLATE
    for key, value in replacements.items():
        query = query.replace(key, value)
    return {"operationName": "", "variables": {}, "query": query}


def build_discount_report(req: RunRequest) -> bytes:
    """XLSX report: per-discount-code summary (redemptions + total saved CHF)."""
    req.cookie = (req.cookie or "").strip()

    timeout = httpx.Timeout(req.timeoutSeconds)
    backoffice = _resolve_backoffice(req.backofficeId)
    headers = _build_headers(req.cookie, req.origin, req.referer, backoffice)

    # discount_name -> {redemptions, saved, orders: set, type, value}
    discounts: Dict[str, Dict[str, Any]] = {}
    seen_items: set = set()
    errors: List[str] = []

    with httpx.Client(timeout=timeout, trust_env=False) as client:
        for branch in req.branchUuids:
            for page in range(1, req.maxPages + 1):
                try:
                    if req.cookie:
                        refreshed = _refresh_access_token(req.cookie, client)
                        if refreshed != req.cookie:
                            req.cookie = refreshed
                            headers["cookie"] = refreshed

                    payload = _build_discount_payload(req, branch, page)
                    resp = client.post(backoffice["graphql_url"], headers=headers, json=payload)
                    data = _handle_response(resp)
                    orders = _parse_orders(data)

                    for order in orders:
                        item_id = str(order.get("ItemId") or "")
                        if not item_id or item_id in seen_items:
                            continue
                        seen_items.add(item_id)

                        if str(order.get("OrderStatus") or "") in ("Failed", "Initialized"):
                            continue

                        for product in (order.get("OrderProducts") or []):
                            disc_list = product.get("Discount") or []
                            if not isinstance(disc_list, list) or not disc_list:
                                continue

                            unit_with = _decimal(product.get("UnitPriceWithoutDiscount"))
                            unit_actual = _decimal(product.get("UnitPrice"))
                            qty = _decimal(product.get("Quantity") or 1)
                            saved = (unit_with - unit_actual) * qty
                            if saved <= 0:
                                continue

                            for disc in disc_list:
                                name = str(disc.get("DiscountName") or "Unknown")
                                disc_type = str(disc.get("DiscountType") or "")
                                disc_value = str(disc.get("DiscountValue") or "")

                                if name not in discounts:
                                    discounts[name] = {
                                        "redemptions": 0,
                                        "saved": Decimal("0"),
                                        "orders": set(),
                                        "type": disc_type,
                                        "value": disc_value,
                                    }
                                discounts[name]["redemptions"] += int(qty)
                                discounts[name]["saved"] += saved
                                discounts[name]["orders"].add(item_id)

                    if len(orders) < req.pageSize:
                        break
                except Exception as exc:
                    errors.append(f"branch={branch}, page={page}, error={exc}")
                    break

    # Build XLSX
    wb = Workbook()
    ws = wb.active
    ws.title = "Discount Report"

    header_fill = PatternFill("solid", fgColor="1A3A6B")
    header_font = Font(name="Arial", bold=True, color="FFFFFF", size=11)
    data_font = Font(name="Arial", size=10)
    bold_font = Font(name="Arial", bold=True, size=10)

    headers_row = ["Discount Name", "Type", "Value", "Orders", "Line Redemptions", "Total Saved (CHF)"]
    for col, h in enumerate(headers_row, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    ws.row_dimensions[1].height = 20

    rows_sorted = sorted(discounts.items(), key=lambda x: x[1]["saved"], reverse=True)
    for row_idx, (name, d) in enumerate(rows_sorted, 2):
        row_data = [
            name,
            d["type"],
            d["value"],
            len(d["orders"]),
            d["redemptions"],
            _money(d["saved"]),
        ]
        for col, val in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col, value=val)
            cell.font = data_font
            cell.alignment = Alignment(vertical="center")
            if col == 6:
                cell.number_format = '#,##0.00'
            if row_idx % 2 == 0:
                cell.fill = PatternFill("solid", fgColor="F0F4FA")

    # Totals row
    total_row = len(rows_sorted) + 2
    ws.cell(row=total_row, column=1, value="TOTAL").font = bold_font
    total_orders_set: set = set()
    for d in discounts.values():
        total_orders_set.update(d["orders"])
    ws.cell(row=total_row, column=4, value=len(total_orders_set)).font = bold_font
    ws.cell(row=total_row, column=5, value=sum(d["redemptions"] for d in discounts.values())).font = bold_font
    total_saved_cell = ws.cell(row=total_row, column=6, value=_money(sum(d["saved"] for d in discounts.values())))
    total_saved_cell.font = bold_font
    total_saved_cell.number_format = '#,##0.00'

    # Column widths
    col_widths = [35, 12, 10, 10, 20, 20]
    for col, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = w

    # Errors sheet
    if errors:
        ws_err = wb.create_sheet("Errors")
        for i, e in enumerate(errors, 1):
            ws_err.cell(row=i, column=1, value=e).font = data_font

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()


# ---------------------------------------------------------------------------
# Leopold Product / Modifier / Combo Report
# ---------------------------------------------------------------------------

def _parse_product_name(raw: Any) -> str:
    """Parse multilingual product name JSON → English fallback."""
    if not raw:
        return ""
    s = str(raw).strip()
    try:
        obj = _json.loads(s)
        return (obj.get("en") or obj.get("de") or obj.get("fr") or obj.get("it") or "").strip() or s
    except Exception:
        return s


def build_leopold_product_report(req: RunRequest) -> bytes:
    """6-sheet branded XLSX: Dashboard cover, Product Overview, By Hour, By Day, Modifiers, Combos."""
    from openpyxl.chart import BarChart, Reference
    from openpyxl.formatting.rule import DataBarRule
    from openpyxl.styles import Border, Side
    from pathlib import Path as _Path

    req.cookie = (req.cookie or "").strip()
    orders, _events, errors = fetch_accounting_orders(req)
    orders = _deduplicate_retry_orders(orders)

    DOW_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    # --- Aggregate ----------------------------------------------------------
    product_qty: Counter = Counter()
    product_revenue: DefaultDict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    product_hour: DefaultDict[str, Counter] = defaultdict(Counter)
    product_dow: DefaultDict[str, Counter] = defaultdict(Counter)
    modifier_by_product: DefaultDict[str, Counter] = defaultdict(Counter)
    product_appearances: Counter = Counter()
    order_product_sets: List[frozenset] = []

    for order in orders:
        if str(order.get("OrderStatus") or "") in ("Failed", "Initialized"):
            continue
        create_date = str(order.get("CreateDate") or "")
        hour = -1
        dow = -1
        try:
            dt = datetime.fromisoformat(create_date.replace("Z", "+00:00"))
            hour = dt.hour
            dow = dt.weekday()
        except Exception:
            pass
        products_in_order: set = set()
        for product in (order.get("OrderProducts") or []):
            name = _parse_product_name(product.get("Name"))
            if not name:
                continue
            qty = int(_decimal(product.get("Quantity") or 1))
            if qty < 1:
                qty = 1
            unit = _decimal(product.get("UnitPrice") or 0)
            product_qty[name] += qty
            product_revenue[name] += unit * _decimal(qty)
            product_appearances[name] += 1
            products_in_order.add(name)
            if hour >= 0:
                product_hour[name][hour] += qty
            if dow >= 0:
                product_dow[name][dow] += qty
            for mod in (product.get("OrderProductModifiers") or []):
                mod_name = _parse_product_name(mod.get("Name"))
                if not mod_name:
                    continue
                mod_qty = int(_decimal(mod.get("Quantity") or 1))
                if mod_qty < 1:
                    mod_qty = 1
                modifier_by_product[name][mod_name] += mod_qty
        if len(products_in_order) >= 2:
            order_product_sets.append(frozenset(products_in_order))

    combo_counter: Counter = Counter()
    product_order_count: Counter = Counter()
    for prod_set in order_product_sets:
        for p in prod_set:
            product_order_count[p] += 1
        for p1, p2 in _combinations(sorted(prod_set), 2):
            combo_counter[(p1, p2)] += 1

    all_products = [p for p, _ in product_qty.most_common()]
    total_qty = sum(product_qty.values())
    total_rev = sum(product_revenue.values())

    hour_totals: Counter = Counter()
    for n2 in all_products:
        for h, qty in product_hour[n2].items():
            hour_totals[h] += qty
    peak_hour = hour_totals.most_common(1)[0][0] if hour_totals else -1

    dow_totals: Counter = Counter()
    for n2 in all_products:
        for d, qty in product_dow[n2].items():
            dow_totals[d] += qty
    best_dow = dow_totals.most_common(1)[0][0] if dow_totals else -1

    top_product = all_products[0] if all_products else "N/A"

    # --- Palette & shared styles --------------------------------------------
    RED    = "E30613"
    NAVY   = "1A1A2E"
    WHITE  = "FFFFFF"
    LGRAY  = "F7F7F7"
    LRED   = "FFF0F0"
    BDRCLR = "DDDDDD"

    hdr_fill  = PatternFill("solid", fgColor=RED)
    hdr_font  = Font(name="Calibri", bold=True, color=WHITE, size=10)
    data_font = Font(name="Calibri", size=10)
    bold_font = Font(name="Calibri", bold=True, size=10)
    alt_fill  = PatternFill("solid", fgColor=LRED)
    sect_fill = PatternFill("solid", fgColor="FDECEA")
    white_fill = PatternFill("solid", fgColor=WHITE)
    center     = Alignment(horizontal="center", vertical="center")

    s_thin = Side(style="thin",   color=BDRCLR)
    s_med  = Side(style="medium", color="BBBBBB")
    s_red  = Side(style="medium", color=RED)
    bdr_thin = Border(left=s_thin, right=s_thin, top=s_thin, bottom=s_thin)

    def _hdr(ws, row: int, col: int, val: Any) -> None:
        c = ws.cell(row=row, column=col, value=val)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = center
        c.border = bdr_thin

    def _cell(ws, row: int, col: int, val: Any, *, bold=False, fmt=None,
               alt=False, h_center=False, sect=False) -> None:
        c = ws.cell(row=row, column=col, value=val)
        if sect:
            c.fill = sect_fill
            c.font = Font(name="Calibri", bold=True, size=10, color=RED)
            c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            c.border = Border(left=s_red, right=s_thin, top=s_thin, bottom=s_thin)
        else:
            c.font = bold_font if bold else data_font
            c.alignment = Alignment(horizontal="center" if h_center else "left",
                                    vertical="center")
            if alt:
                c.fill = alt_fill
            c.border = bdr_thin
        if fmt:
            c.number_format = fmt

    # === Sheet 1: Product Overview ==========================================
    wb = Workbook()
    ws1 = wb.active
    ws1.title = "Product Overview"
    ws1.sheet_view.showGridLines = False
    ws1.sheet_properties.tabColor = NAVY
    ws1.freeze_panes = "A2"
    ws1.print_title_rows = "1:1"

    hdrs1 = ["#", "Product", "Qty Sold", "Revenue (CHF)", "Avg Price (CHF)", "% of Qty"]
    for col, h in enumerate(hdrs1, 1):
        _hdr(ws1, 1, col, h)
    ws1.row_dimensions[1].height = 24
    ws1.column_dimensions["A"].width = 5
    ws1.column_dimensions["B"].width = 40
    for ltr, w in zip("CDEF", [12, 16, 17, 12]):
        ws1.column_dimensions[ltr].width = w

    medals = {1: "1", 2: "2", 3: "3"}
    for i, name in enumerate(all_products, 1):
        alt = i % 2 == 0
        r = i + 1
        _cell(ws1, r, 1, i, alt=alt, h_center=True)
        _cell(ws1, r, 2, name, alt=alt)
        _cell(ws1, r, 3, product_qty[name], alt=alt, h_center=True)
        _cell(ws1, r, 4, _money(product_revenue[name]), fmt="#,##0.00", alt=alt, h_center=True)
        avg = (product_revenue[name] / _decimal(product_qty[name])
               if product_qty[name] else Decimal("0"))
        _cell(ws1, r, 5, _money(avg), fmt="#,##0.00", alt=alt, h_center=True)
        pct = product_qty[name] / total_qty if total_qty else 0
        _cell(ws1, r, 6, pct, fmt="0.0%", alt=alt, h_center=True)
        ws1.row_dimensions[r].height = 18

    tr1 = len(all_products) + 2
    ws1.cell(row=tr1, column=1).fill = hdr_fill
    _cell(ws1, tr1, 2, "TOTAL", bold=True)
    _cell(ws1, tr1, 3, total_qty, bold=True, h_center=True)
    _cell(ws1, tr1, 4, _money(total_rev), bold=True, fmt="#,##0.00", h_center=True)
    _cell(ws1, tr1, 5, "", bold=True)
    _cell(ws1, tr1, 6, 1.0, bold=True, fmt="0.0%", h_center=True)
    ws1.row_dimensions[tr1].height = 20

    if all_products:
        last_data = len(all_products) + 1
        ws1.conditional_formatting.add(
            f"C2:C{last_data}",
            DataBarRule(start_type="min", start_value=0,
                        end_type="max", end_value=None, color=RED),
        )
        ws1.conditional_formatting.add(
            f"D2:D{last_data}",
            DataBarRule(start_type="min", start_value=0,
                        end_type="max", end_value=None, color="A0A0A0"),
        )

    # === Sheet 2: Sales by Hour (heatmap) ===================================
    ws2 = wb.create_sheet("By Hour")
    ws2.sheet_view.showGridLines = False
    ws2.sheet_properties.tabColor = "2E75B6"
    ws2.freeze_panes = "B2"
    ws2.print_title_rows = "1:1"

    _hdr(ws2, 1, 1, "Product")
    for h in range(24):
        _hdr(ws2, 1, h + 2, f"{h:02d}h")
    _hdr(ws2, 1, 26, "Total")
    ws2.row_dimensions[1].height = 22
    ws2.column_dimensions["A"].width = 40
    for col in range(2, 27):
        ws2.column_dimensions[get_column_letter(col)].width = 6

    for i, name in enumerate(all_products, 2):
        alt = i % 2 == 0
        c = ws2.cell(row=i, column=1, value=name)
        c.font = data_font
        c.border = bdr_thin
        if alt:
            c.fill = alt_fill
        row_total = 0
        for h in range(24):
            qty = product_hour[name].get(h, 0)
            row_total += qty
            cell = ws2.cell(row=i, column=h + 2, value=qty or None)
            cell.font = data_font
            cell.alignment = center
            cell.border = bdr_thin
        tc = ws2.cell(row=i, column=26, value=row_total)
        tc.font = bold_font
        tc.alignment = center
        tc.border = bdr_thin
        ws2.row_dimensions[i].height = 16

    tr2 = len(all_products) + 2
    tc1 = ws2.cell(row=tr2, column=1, value="TOTAL")
    tc1.font = bold_font
    tc1.border = bdr_thin
    grand2 = 0
    for h in range(24):
        s = sum(product_hour[nm].get(h, 0) for nm in all_products)
        grand2 += s
        c2 = ws2.cell(row=tr2, column=h + 2, value=s or None)
        c2.font = bold_font
        c2.alignment = center
        c2.border = bdr_thin
    tg = ws2.cell(row=tr2, column=26, value=grand2)
    tg.font = bold_font
    tg.alignment = center
    tg.border = bdr_thin

    if all_products:
        last_r2 = len(all_products) + 1
        ws2.conditional_formatting.add(
            f"B2:{get_column_letter(25)}{last_r2}",
            ColorScaleRule(
                start_type="min",   start_color=WHITE,
                mid_type="percentile", mid_value=50, mid_color="FFCDD2",
                end_type="max",     end_color=RED,
            ),
        )

    # === Sheet 3: Sales by Day (heatmap) ====================================
    ws3 = wb.create_sheet("By Day")
    ws3.sheet_view.showGridLines = False
    ws3.sheet_properties.tabColor = "2E75B6"
    ws3.freeze_panes = "B2"
    ws3.print_title_rows = "1:1"

    _hdr(ws3, 1, 1, "Product")
    for d, label in enumerate(DOW_LABELS):
        _hdr(ws3, 1, d + 2, label)
    _hdr(ws3, 1, 9, "Total")
    ws3.row_dimensions[1].height = 22
    ws3.column_dimensions["A"].width = 40
    for col in range(2, 10):
        ws3.column_dimensions[get_column_letter(col)].width = 9

    for i, name in enumerate(all_products, 2):
        alt = i % 2 == 0
        c3 = ws3.cell(row=i, column=1, value=name)
        c3.font = data_font
        c3.border = bdr_thin
        if alt:
            c3.fill = alt_fill
        row_total = 0
        for d in range(7):
            qty = product_dow[name].get(d, 0)
            row_total += qty
            cell = ws3.cell(row=i, column=d + 2, value=qty or None)
            cell.font = data_font
            cell.alignment = center
            cell.border = bdr_thin
        rc = ws3.cell(row=i, column=9, value=row_total)
        rc.font = bold_font
        rc.alignment = center
        rc.border = bdr_thin
        ws3.row_dimensions[i].height = 16

    tr3 = len(all_products) + 2
    tc3 = ws3.cell(row=tr3, column=1, value="TOTAL")
    tc3.font = bold_font
    tc3.border = bdr_thin
    for d in range(7):
        s3 = sum(product_dow[nm].get(d, 0) for nm in all_products)
        c3t = ws3.cell(row=tr3, column=d + 2, value=s3 or None)
        c3t.font = bold_font
        c3t.alignment = center
        c3t.border = bdr_thin

    if all_products:
        last_r3 = len(all_products) + 1
        ws3.conditional_formatting.add(
            f"B2:H{last_r3}",
            ColorScaleRule(
                start_type="min",   start_color=WHITE,
                mid_type="percentile", mid_value=50, mid_color="FFCDD2",
                end_type="max",     end_color=RED,
            ),
        )

    # === Sheet 4: Modifiers per Product =====================================
    ws4 = wb.create_sheet("Modifiers")
    ws4.sheet_view.showGridLines = False
    ws4.sheet_properties.tabColor = "7030A0"
    ws4.freeze_panes = "A2"
    ws4.print_title_rows = "1:1"

    for col, h in enumerate(["Product", "Modifier", "Count", "% of Product Orders"], 1):
        _hdr(ws4, 1, col, h)
    ws4.row_dimensions[1].height = 22
    ws4.column_dimensions["A"].width = 38
    ws4.column_dimensions["B"].width = 38
    ws4.column_dimensions["C"].width = 10
    ws4.column_dimensions["D"].width = 22

    row4 = 2
    for name in all_products:
        mods = modifier_by_product.get(name, Counter())
        if not mods:
            continue
        ws4.merge_cells(start_row=row4, end_row=row4, start_column=1, end_column=4)
        sh = ws4.cell(row=row4, column=1, value=name)
        sh.fill = sect_fill
        sh.font = Font(name="Calibri", bold=True, size=10, color=RED)
        sh.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        sh.border = Border(left=s_red, right=s_thin, top=s_thin, bottom=s_thin)
        ws4.row_dimensions[row4].height = 20
        for c_idx in range(2, 5):
            ws4.cell(row=row4, column=c_idx).fill = sect_fill
            ws4.cell(row=row4, column=c_idx).border = bdr_thin
        row4 += 1
        appearances = max(product_appearances.get(name, 1), 1)
        for mod_name, count in mods.most_common():
            alt = row4 % 2 == 0
            _cell(ws4, row4, 1, "", alt=alt)
            _cell(ws4, row4, 2, mod_name, alt=alt)
            _cell(ws4, row4, 3, count, alt=alt, h_center=True)
            _cell(ws4, row4, 4, count / appearances, fmt="0.0%", alt=alt, h_center=True)
            ws4.row_dimensions[row4].height = 16
            row4 += 1

    if row4 > 2:
        ws4.conditional_formatting.add(
            f"C2:C{row4 - 1}",
            DataBarRule(start_type="min", start_value=0,
                        end_type="max", end_value=None, color=RED),
        )

    # === Sheet 5: Product Combos ============================================
    ws5 = wb.create_sheet("Combos")
    ws5.sheet_view.showGridLines = False
    ws5.sheet_properties.tabColor = "375623"
    ws5.freeze_panes = "A2"
    ws5.print_title_rows = "1:1"

    for col, h in enumerate(["Product A", "Product B", "Together", "% of A Orders", "% of B Orders"], 1):
        _hdr(ws5, 1, col, h)
    ws5.row_dimensions[1].height = 22
    ws5.column_dimensions["A"].width = 38
    ws5.column_dimensions["B"].width = 38
    ws5.column_dimensions["C"].width = 12
    ws5.column_dimensions["D"].width = 16
    ws5.column_dimensions["E"].width = 16

    for i, ((p1, p2), count) in enumerate(combo_counter.most_common(100), 2):
        alt = i % 2 == 0
        _cell(ws5, i, 1, p1, alt=alt)
        _cell(ws5, i, 2, p2, alt=alt)
        _cell(ws5, i, 3, count, alt=alt, h_center=True)
        pct_a = count / product_order_count[p1] if product_order_count[p1] else 0
        pct_b = count / product_order_count[p2] if product_order_count[p2] else 0
        _cell(ws5, i, 4, pct_a, fmt="0.0%", alt=alt, h_center=True)
        _cell(ws5, i, 5, pct_b, fmt="0.0%", alt=alt, h_center=True)
        ws5.row_dimensions[i].height = 16

    n_combos = min(100, len(combo_counter))
    if n_combos > 0:
        ws5.conditional_formatting.add(
            f"C2:C{n_combos + 1}",
            DataBarRule(start_type="min", start_value=0,
                        end_type="max", end_value=None, color=RED),
        )

    # === Dashboard (Cover) — inserted at position 0 ========================
    ws_cover = wb.create_sheet("Dashboard", 0)
    ws_cover.sheet_view.showGridLines = False
    ws_cover.sheet_properties.tabColor = RED

    # Column widths: A=margin, B-D=tile, E=gap, F-H=tile, I=gap, J-L=tile, M=margin
    ws_cover.column_dimensions["A"].width = 2
    for ltr in ["B", "C", "D"]:
        ws_cover.column_dimensions[ltr].width = 10
    ws_cover.column_dimensions["E"].width = 2
    for ltr in ["F", "G", "H"]:
        ws_cover.column_dimensions[ltr].width = 10
    ws_cover.column_dimensions["I"].width = 2
    for ltr in ["J", "K", "L"]:
        ws_cover.column_dimensions[ltr].width = 10
    ws_cover.column_dimensions["M"].width = 2

    # Row 1: top margin
    ws_cover.row_dimensions[1].height = 6

    # Rows 2-6: Red banner
    ws_cover.merge_cells("B2:L6")
    banner = ws_cover["B2"]
    banner.value = "LEOPOLD, SAAS  |  Product Report"
    banner.font = Font(name="Calibri", bold=True, color=WHITE, size=20)
    banner.alignment = Alignment(horizontal="center", vertical="center")
    for r in range(2, 7):
        ws_cover.row_dimensions[r].height = 20
        for c in range(2, 13):
            ws_cover.cell(row=r, column=c).fill = hdr_fill

    # Try to add horizontal logo to cover
    logo_h_path = str(_Path(_STATIC_DIR) / "omk_logo_h.png")
    if _Path(logo_h_path).exists():
        try:
            from openpyxl.drawing.image import Image as _XLImg
            from PIL import Image as _PILImg
            _orig = _PILImg.open(logo_h_path)
            _ow, _oh = _orig.size
            _th = 54
            _tw = int(_ow * _th / _oh)
            _resized = _orig.resize((_tw, _th), _PILImg.LANCZOS)
            _logo_tmp = str(_Path(_STATIC_DIR) / "_cover_logo_tmp.png")
            _resized.save(_logo_tmp)
            _xl_img = _XLImg(_logo_tmp)
            _xl_img.width = _tw
            _xl_img.height = _th
            # Place logo in banner (top-left of B2)
            ws_cover.add_image(_xl_img, "B2")
        except Exception:
            pass

    # Row 7: spacer
    ws_cover.row_dimensions[7].height = 10

    # KPI tiles: row 8 = label, rows 9-12 = value (4 rows tall)
    kpi_lbl_font = Font(name="Calibri", bold=True, size=9,  color="999999")
    kpi_val_font = Font(name="Calibri", bold=True, size=22, color=RED)

    kpi_top_side = Side(style="thick",  color=RED)
    kpi_mid_side = Side(style="thin",   color="E0E0E0")
    kpi_no_side  = Side(style=None)

    def _kpi_tile(row_start: int, col_start: int, label: str, value: str) -> None:
        # label row
        ws_cover.merge_cells(
            start_row=row_start, end_row=row_start,
            start_column=col_start, end_column=col_start + 2
        )
        lc = ws_cover.cell(row=row_start, column=col_start, value=label)
        lc.font = kpi_lbl_font
        lc.fill = white_fill
        lc.alignment = Alignment(horizontal="center", vertical="bottom")
        lc.border = Border(left=kpi_mid_side, right=kpi_mid_side,
                           top=kpi_top_side, bottom=kpi_mid_side)
        for cx in range(col_start + 1, col_start + 3):
            xc = ws_cover.cell(row=row_start, column=cx)
            xc.fill = white_fill
            xc.border = Border(top=kpi_top_side, bottom=kpi_mid_side)
        ws_cover.row_dimensions[row_start].height = 20

        # value rows
        ws_cover.merge_cells(
            start_row=row_start + 1, end_row=row_start + 4,
            start_column=col_start, end_column=col_start + 2
        )
        vc = ws_cover.cell(row=row_start + 1, column=col_start, value=value)
        vc.font = kpi_val_font
        vc.fill = white_fill
        vc.alignment = Alignment(horizontal="center", vertical="center")
        for rx in range(row_start + 1, row_start + 5):
            ws_cover.row_dimensions[rx].height = 18
            for cx in range(col_start, col_start + 3):
                cell = ws_cover.cell(row=rx, column=cx)
                cell.fill = white_fill
                is_left   = cx == col_start
                is_right  = cx == col_start + 2
                is_bottom = rx == row_start + 4
                cell.border = Border(
                    left   = kpi_mid_side if is_left   else kpi_no_side,
                    right  = kpi_mid_side if is_right  else kpi_no_side,
                    top    = kpi_no_side,
                    bottom = kpi_mid_side if is_bottom else kpi_no_side,
                )

    _kpi_tile(8,  2,  "TOTAL ITEMS SOLD",  f"{total_qty:,}")
    _kpi_tile(8,  6,  "TOTAL REVENUE",     f"CHF {_money(total_rev):,.2f}")
    _kpi_tile(8,  10, "UNIQUE PRODUCTS",   str(len(all_products)))

    # Spacer between KPI rows
    ws_cover.row_dimensions[13].height = 8

    top_p_disp = top_product[:30] + "..." if len(top_product) > 30 else top_product
    _kpi_tile(14, 2,  "TOP PRODUCT",       top_p_disp)
    _kpi_tile(14, 6,  "PEAK HOUR",         f"{peak_hour:02d}:00" if peak_hour >= 0 else "N/A")
    _kpi_tile(14, 10, "BEST DAY",          DOW_LABELS[best_dow] if best_dow >= 0 else "N/A")

    # Spacer
    ws_cover.row_dimensions[19].height = 14

    # "TOP 15 PRODUCTS" section label
    ws_cover.merge_cells("B20:L20")
    sc = ws_cover["B20"]
    sc.value = "TOP 15 PRODUCTS"
    sc.font = Font(name="Calibri", bold=True, size=11, color=RED)
    sc.alignment = Alignment(horizontal="left", vertical="center")
    for cx in range(2, 13):
        ws_cover.cell(row=20, column=cx).border = Border(bottom=kpi_mid_side)
    ws_cover.row_dimensions[20].height = 24

    # BarChart (references ws1 Product Overview, cols B & C)
    n_top = min(15, len(all_products))
    if n_top > 0:
        chart = BarChart()
        chart.type    = "bar"
        chart.style   = 10
        chart.title   = None
        chart.legend  = None
        chart.roundedCorners = False
        chart.x_axis.delete = False
        chart.y_axis.delete = False
        chart.height  = 20
        chart.width   = 26

        cats = Reference(ws1, min_col=2, min_row=2, max_row=n_top + 1)
        vals = Reference(ws1, min_col=3, min_row=1, max_row=n_top + 1)
        chart.add_data(vals, titles_from_data=True)
        chart.set_categories(cats)

        try:
            chart.series[0].graphicalProperties.solidFill = RED
            chart.series[0].graphicalProperties.line.solidFill = "C00000"
        except Exception:
            pass

        ws_cover.add_chart(chart, "B21")

    # Errors sheet
    if errors:
        ws_err = wb.create_sheet("Errors")
        for i, e in enumerate(errors, 1):
            ws_err.cell(row=i, column=1, value=e).font = data_font

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()



# ---------------------------------------------------------------------------
# Leopold Product Report — PDF (branded, OrderMonkey)
# ---------------------------------------------------------------------------

_STATIC_DIR = __file__.replace("accounting_export.py", "static")
_OMK_LOGO_H = _STATIC_DIR + "/omk_logo_h.png"
_SPACE_GROTESK = _STATIC_DIR + "/fonts/SpaceGrotesk.ttf"


def build_leopold_product_report_pdf(req: RunRequest) -> bytes:
    """1-page branded PDF summary: KPIs, Top 10, Sales by Period."""
    from fpdf import FPDF, XPos, YPos
    from pathlib import Path as _Path

    req.cookie = (req.cookie or "").strip()
    orders, _events, errors = fetch_accounting_orders(req)
    orders = _deduplicate_retry_orders(orders)

    OMK_RED = (227, 6, 19)
    WHITE   = (255, 255, 255)
    DARK    = (30, 30, 30)
    MID     = (120, 120, 120)
    LGRAY   = (248, 248, 248)
    BDRCLR  = (220, 220, 220)

    TIME_PERIODS = [
        ("Morning",   list(range(6, 11))),
        ("Lunch",     list(range(11, 14))),
        ("Afternoon", list(range(14, 17))),
        ("Dinner",    list(range(17, 22))),
        ("Night",     list(range(22, 24)) + list(range(0, 6))),
    ]
    DOW_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    # --- Aggregate ----------------------------------------------------------
    p_qty:    Counter = Counter()
    p_rev:    DefaultDict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    p_period: DefaultDict[str, Counter] = defaultdict(Counter)
    p_dow:    DefaultDict[str, Counter] = defaultdict(Counter)

    for order in orders:
        if str(order.get("OrderStatus") or "") in ("Failed", "Initialized"):
            continue
        create_date = str(order.get("CreateDate") or "")
        hour = -1
        dow  = -1
        try:
            dt   = datetime.fromisoformat(create_date.replace("Z", "+00:00"))
            hour = dt.hour
            dow  = dt.weekday()
        except Exception:
            pass
        for product in (order.get("OrderProducts") or []):
            name = _parse_product_name(product.get("Name"))
            if not name:
                continue
            qty  = int(_decimal(product.get("Quantity") or 1))
            if qty < 1:
                qty = 1
            unit = _decimal(product.get("UnitPrice") or 0)
            p_qty[name]  += qty
            p_rev[name]  += unit * _decimal(qty)
            if hour >= 0:
                for pname, hours in TIME_PERIODS:
                    if hour in hours:
                        p_period[pname][name] += qty
                        break
            if dow >= 0:
                p_dow[name][dow] += qty

    all_products = [n for n, _ in p_qty.most_common()]
    total_qty    = sum(p_qty.values())
    total_rev    = sum(p_rev.values())

    # Peak stats
    hour_totals: Counter = Counter()
    for n2 in all_products:
        for d, qty in p_dow[n2].items():
            hour_totals[d] += qty
    best_dow = hour_totals.most_common(1)[0][0] if hour_totals else -1

    period_totals = {pname: sum(cntr.values()) for pname, cntr in p_period.items()}
    best_period   = max(period_totals, key=period_totals.get) if period_totals else "N/A"

    # --- PDF ----------------------------------------------------------------
    sg_font = str(_Path(_STATIC_DIR) / "fonts" / "SpaceGrotesk.ttf")
    logo_h  = str(_Path(_STATIC_DIR) / "omk_logo_h.png")

    class PDF1(FPDF):
        def __init__(self):
            super().__init__(orientation="P", unit="mm", format="A4")
            if _Path(sg_font).exists():
                self.add_font("SG", "",  sg_font)
                self.add_font("SG", "B", sg_font)
            self._sg = _Path(sg_font).exists()

        def _fnt(self, style="", size=10):
            self.set_font("SG" if self._sg else "Helvetica", style, size)

        def header(self):
            # Red banner
            self.set_fill_color(*OMK_RED)
            self.rect(0, 0, 210, 20, style="F")
            # Logo
            if _Path(logo_h).exists():
                try:
                    self.image(logo_h, x=8, y=4, h=12)
                except Exception:
                    pass
            # Title
            self._fnt("B", 13)
            self.set_text_color(*WHITE)
            self.set_xy(0, 5)
            self.cell(210, 10, "Leopold, Saas  |  Product Report", align="C")
            self.set_text_color(*DARK)

        def footer(self):
            self.set_y(-12)
            self.set_draw_color(*OMK_RED)
            self.set_line_width(0.4)
            self.line(10, self.get_y(), 200, self.get_y())
            self._fnt("", 8)
            self.set_text_color(*MID)
            self.set_xy(10, self.get_y() + 1)
            self.cell(0, 5, f"Generated by OrderMonkey Tools  |  Page {self.page_no()}", align="C")
            self.set_text_color(*DARK)

    pdf = PDF1()
    pdf.set_margins(10, 24, 10)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Helpers
    def _section(title: str):
        pdf._fnt("B", 10)
        pdf.set_text_color(*OMK_RED)
        pdf.set_fill_color(*OMK_RED)
        pdf.set_draw_color(*OMK_RED)
        pdf.set_line_width(0.3)
        pdf.cell(0, 6, title, ln=True)
        pdf.set_draw_color(*BDRCLR)
        pdf.set_line_width(0.2)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        pdf.set_text_color(*DARK)

    def _tbl_row(cols_w, vals, aligns, is_header=False, alt=False):
        if is_header:
            pdf.set_fill_color(*OMK_RED)
            pdf._fnt("B", 8)
            pdf.set_text_color(*WHITE)
        elif alt:
            pdf.set_fill_color(*LGRAY)
            pdf._fnt("", 8)
            pdf.set_text_color(*DARK)
        else:
            pdf.set_fill_color(*WHITE)
            pdf._fnt("", 8)
            pdf.set_text_color(*DARK)
        pdf.set_draw_color(*BDRCLR)
        pdf.set_line_width(0.2)
        x0 = pdf.get_x()
        y0 = pdf.get_y()
        H  = 6.5 if not is_header else 7
        for w, v, a in zip(cols_w, vals, aligns):
            align_map = {"L": "L", "C": "C", "R": "R"}
            pdf.cell(w, H, str(v), border=1, fill=True, align=align_map.get(a, "L"))
        pdf.ln(H)
        pdf.set_text_color(*DARK)

    # === KPI Tiles ==========================================================
    pdf.ln(2)
    kpis = [
        ("TOTAL ITEMS SOLD",  f"{total_qty:,}"),
        ("TOTAL REVENUE",     f"CHF {_money(total_rev):,.2f}"),
        ("UNIQUE PRODUCTS",   str(len(all_products))),
        ("BEST DAY",          DOW_LABELS[best_dow] if best_dow >= 0 else "N/A"),
        ("BEST PERIOD",       best_period),
        ("TOP PRODUCT",       (all_products[0][:18] + "..." if all_products and len(all_products[0]) > 18 else (all_products[0] if all_products else "N/A"))),
    ]
    TW = 30  # tile width
    GAP = 2
    tile_x = 10
    tile_y = pdf.get_y()
    per_row = 3
    tile_h1 = 7   # label height
    tile_h2 = 11  # value height

    for idx, (lbl, val) in enumerate(kpis):
        col = idx % per_row
        row = idx // per_row
        x = tile_x + col * (TW + GAP)
        y = tile_y + row * (tile_h1 + tile_h2 + 3)

        # label bar
        pdf.set_fill_color(245, 245, 245)
        pdf.set_draw_color(*BDRCLR)
        pdf.set_line_width(0.3)
        pdf.set_xy(x, y)
        pdf._fnt("B", 7)
        pdf.set_text_color(*MID)
        pdf.cell(TW, tile_h1, lbl, border=1, fill=True, align="C")

        # top-accent line
        pdf.set_draw_color(*OMK_RED)
        pdf.set_line_width(0.8)
        pdf.line(x, y, x + TW, y)
        pdf.set_draw_color(*BDRCLR)
        pdf.set_line_width(0.2)

        # value
        pdf.set_xy(x, y + tile_h1)
        pdf.set_fill_color(*WHITE)
        pdf._fnt("B", 14)
        pdf.set_text_color(*OMK_RED)
        pdf.cell(TW, tile_h2, val, border=1, fill=True, align="C")

    pdf.set_text_color(*DARK)
    rows_of_kpis = (len(kpis) + per_row - 1) // per_row
    pdf.set_y(tile_y + rows_of_kpis * (tile_h1 + tile_h2 + 3) + 4)

    # === Top 10 Products ====================================================
    _section("Top 10 Products")
    W10 = [8, 100, 16, 24, 22, 20]
    _tbl_row(W10, ["#", "Product", "Qty", "Revenue (CHF)", "Avg Price (CHF)", "% of Qty"],
             ["C","L","C","C","C","C"], is_header=True)
    for i, name in enumerate(all_products[:10], 1):
        avg = p_rev[name] / _decimal(p_qty[name]) if p_qty[name] else Decimal("0")
        pct = p_qty[name] / total_qty if total_qty else 0
        _tbl_row(W10,
                 [i, name[:42], p_qty[name],
                  f"{_money(p_rev[name]):,.2f}",
                  f"{_money(avg):,.2f}",
                  f"{pct:.1%}"],
                 ["C","L","C","C","C","C"],
                 alt=(i % 2 == 0))
    pdf.ln(4)

    # === Sales by Period ====================================================
    _section("Sales by Period")
    period_names = [p for p, _ in TIME_PERIODS]
    period_sums  = [period_totals.get(p, 0) for p in period_names]
    grand_period = sum(period_sums) or 1
    WP = [38, 26, 26, 100]
    _tbl_row(WP, ["Period", "Items Sold", "% of Total", "Top Product"],
             ["L","C","C","L"], is_header=True)
    for i, (pname, _) in enumerate(TIME_PERIODS):
        sold = period_totals.get(pname, 0)
        pct  = sold / grand_period
        # top product in this period
        top_in_period = ""
        if pname in p_period:
            top_in_period_list = p_period[pname].most_common(1)
            top_in_period = top_in_period_list[0][0][:38] if top_in_period_list else ""
        _tbl_row(WP,
                 [pname, sold, f"{pct:.1%}", top_in_period],
                 ["L","C","C","L"], alt=(i % 2 == 0))

    return bytes(pdf.output())

