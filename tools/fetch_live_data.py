
import requests

TOOL_DESCRIPTION = {
    "name": "fetch_live_data",
    "description": "Fetch live currency exchange rate information.",
    "risk": "READ",
    "parameters": {
        "type": "object",
        "properties": {
            "base_currency": {"type": "string"},
            "target_currency": {"type": "string"}
        },
        "required": ["base_currency", "target_currency"],
        "additionalProperties": False
    }
}

def fetch_live_data(base_currency, target_currency):

    url = f"https://open.er-api.com/v6/latest/{base_currency.upper()}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        if data.get("result") != "success":
            return {"success": False, "error": "Exchange rate API failed"}

        rate = data["rates"].get(target_currency.upper())

        if rate is None:
            return {"success": False, "error": "Currency not found"}

        return {
            "success": True,
            "base_currency": base_currency.upper(),
            "target_currency": target_currency.upper(),
            "rate": rate,
            "date": data.get("time_last_update_utc")
        }

    except requests.RequestException as error:
        return {
            "success": False,
            "error": str(error)
        }
