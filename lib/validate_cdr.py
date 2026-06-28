import json
from datetime import datetime, timezone

REQUIRED_FIELDS = [
    "id","start_date_time","end_date_time","cdr_token",
    "auth_method","cdr_location","currency","total_cost",
    "total_energy","total_time"
]

VALID_CURRENCIES = ["EUR","GBP","DKK","SEK","NOK","CHF","PLN","CZK"]

def validate_cdr(raw: str) -> dict:
    results = []

    try:
        cdr = json.loads(raw)
    except Exception:
        return {"overall":"INVALID","results":[{"field":"JSON","status":"fail","message":"Cannot parse — invalid JSON"}],"summary":"Fix JSON syntax first."}

    # Required fields
    for f in REQUIRED_FIELDS:
        if cdr.get(f) in [None, "", []]:
            results.append({"field":f,"status":"fail","message":f'Required field "{f}" is missing'})
        else:
            results.append({"field":f,"status":"pass","message":f'"{f}" present'})

    # Timestamps
    start_str, end_str = cdr.get("start_date_time"), cdr.get("end_date_time")
    if start_str and end_str:
        try:
            start = datetime.fromisoformat(start_str.replace("Z","+00:00"))
            end   = datetime.fromisoformat(end_str.replace("Z","+00:00"))
            if end <= start:
                results.append({"field":"timestamps","status":"fail","message":"end_date_time must be after start_date_time"})
            else:
                hrs = (end - start).total_seconds() / 3600
                if hrs > 24:
                    results.append({"field":"timestamps","status":"warning","message":f"Session is {hrs:.1f}h long — unusually long"})
                else:
                    results.append({"field":"timestamps","status":"pass","message":f"Duration: {hrs:.2f}h"})
        except:
            results.append({"field":"timestamps","status":"fail","message":"Timestamp format invalid — use ISO 8601"})

    # Energy
    energy = cdr.get("total_energy")
    if energy is not None:
        if not isinstance(energy, (int,float)) or energy < 0:
            results.append({"field":"total_energy","status":"fail","message":"Must be a positive number (kWh)"})
        elif energy == 0:
            results.append({"field":"total_energy","status":"warning","message":"0 kWh — was energy actually delivered?"})
        elif energy > 300:
            results.append({"field":"total_energy","status":"warning","message":f"{energy} kWh exceeds typical EV battery capacity"})
        else:
            results.append({"field":"total_energy","status":"pass","message":f"{energy} kWh delivered"})

    # Cost
    cost = cdr.get("total_cost")
    if cost is not None:
        val = cost.get("excl_vat", cost) if isinstance(cost, dict) else cost
        if isinstance(val, (int,float)):
            if val < 0:
                results.append({"field":"total_cost","status":"fail","message":"Negative cost — use a Credit CDR for refunds"})
            elif val > 500:
                results.append({"field":"total_cost","status":"warning","message":f"€{val} is unusually high — verify tariff"})
            else:
                results.append({"field":"total_cost","status":"pass","message":f"Cost: €{val}"})

    # Currency
    currency = cdr.get("currency")
    if currency and currency not in VALID_CURRENCIES:
        results.append({"field":"currency","status":"warning","message":f'"{currency}" is unusual — verify partner contract'})

    # Location
    loc = cdr.get("cdr_location")
    if isinstance(loc, dict):
        if not loc.get("id"):
            results.append({"field":"cdr_location.id","status":"fail","message":"Location ID missing"})
        if not loc.get("country"):
            results.append({"field":"cdr_location.country","status":"fail","message":"Country code missing"})
        if not loc.get("evse_uid"):
            results.append({"field":"cdr_location.evse_uid","status":"warning","message":"EVSE UID missing — needed for disputes"})

    # Charging periods
    periods = cdr.get("charging_periods")
    if not periods:
        results.append({"field":"charging_periods","status":"warning","message":"No charging_periods — recommended for tariff reconciliation"})
    else:
        results.append({"field":"charging_periods","status":"pass","message":f"{len(periods)} period(s) present"})

    fails    = sum(1 for r in results if r["status"] == "fail")
    warnings = sum(1 for r in results if r["status"] == "warning")
    overall  = "INVALID" if fails else ("WARNING" if warnings else "VALID")
    summary  = (f"{fails} critical issue(s). CDR rejected for settlement."
                if fails else f"{warnings} warning(s) — review before settling."
                if warnings else "All checks passed. Ready for settlement.")

    return {"overall":overall,"results":results,"summary":summary}


SAMPLE_VALID = """{
  "id": "CDR-2025-04-24-001",
  "start_date_time": "2025-04-24T08:14:00Z",
  "end_date_time": "2025-04-24T09:02:00Z",
  "cdr_token": {"uid": "RFID-DE-0042", "type": "RFID"},
  "auth_method": "WHITELIST",
  "cdr_location": {"id": "LOC-IONITY-001", "country": "DE", "evse_uid": "EVSE-001"},
  "currency": "EUR",
  "charging_periods": [{"start_date_time": "2025-04-24T08:14:00Z", "dimensions": [{"type": "ENERGY", "volume": 42.3}]}],
  "total_cost": {"excl_vat": 21.15, "incl_vat": 25.17},
  "total_energy": 42.3,
  "total_time": 0.8
}"""

SAMPLE_INVALID = """{
  "id": "CDR-BAD-001",
  "start_date_time": "2025-04-24T10:00:00Z",
  "end_date_time": "2025-04-24T09:30:00Z",
  "currency": "XYZ",
  "total_cost": -5.20,
  "total_energy": 0,
  "total_time": 0
}"""