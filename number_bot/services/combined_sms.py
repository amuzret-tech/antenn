import aiohttp
from config import GRIZZLY_API_KEY, PROFIT_MARGIN, DOLLAR_TO_TOMAN

BASE_URL = "https://api.grizzlysms.com/stubs/handler_api.php"

# فقط برای پرچم (نام کشور از API می‌آید)
# اگر id در این لیست نبود، 🏳️ نشان داده می‌شود
FLAG_BY_ID = {
    "0": "🇷🇺", "1": "🇺🇦", "2": "🇰🇿", "3": "🇨🇳", "4": "🇵🇭", "5": "🇲🇲",
    "6": "🇮🇩", "7": "🇲🇾", "8": "🇰🇪", "9": "🇹🇿", "10": "🇻🇳", "11": "🇰🇬",
    "12": "🇺🇸", "13": "🇮🇱", "14": "🇭🇰", "15": "🇵🇱", "16": "🇬🇧", "17": "🇲🇬",
    "18": "🇨🇩", "19": "🇳🇬", "20": "🇲🇴", "21": "🇪🇬", "22": "🇮🇳", "23": "🇮🇪",
    "24": "🇰🇭", "25": "🇱🇦", "26": "🇭🇹", "27": "🇨🇮", "28": "🇬🇲", "29": "🇷🇸",
    "30": "🇾🇪", "31": "🇿🇦", "32": "🇷🇴", "33": "🇨🇴", "34": "🇪🇪", "35": "🇦🇿",
    "36": "🇨🇦", "37": "🇲🇦", "38": "🇬🇭", "39": "🇦🇷", "40": "🇺🇿", "41": "🇨🇲",
    "42": "🇹🇩", "43": "🇩🇪", "44": "🇱🇹", "45": "🇭🇷", "46": "🇸🇪", "47": "🇮🇶",
    "48": "🇳🇱", "49": "🇱🇻", "50": "🇦🇹", "51": "🇧🇾", "52": "🇹🇭", "53": "🇸🇦",
    "54": "🇲🇽", "55": "🇹🇼", "56": "🇪🇸", "57": "🇮🇷", "58": "🇩🇿", "59": "🇸🇮",
    "60": "🇧🇩", "61": "🇸🇳", "62": "🇹🇷", "63": "🇨🇿", "64": "🇱🇰", "65": "🇵🇪",
    "66": "🇵🇰", "67": "🇳🇿", "68": "🇬🇳", "69": "🇲🇱", "70": "🇻🇪", "71": "🇪🇹",
    "72": "🇲🇳", "73": "🇧🇷", "74": "🇦🇫", "75": "🇺🇬", "76": "🇦🇴", "77": "🇨🇾",
    "78": "🇫🇷", "79": "🇵🇬", "80": "🇲🇿", "81": "🇳🇵", "82": "🇧🇪", "83": "🇧🇬",
    "84": "🇭🇺", "85": "🇲🇩", "86": "🇮🇹", "87": "🇵🇾", "88": "🇭🇳", "89": "🇹🇳",
    "90": "🇳🇮", "91": "🇹🇱", "92": "🇧🇴", "93": "🇨🇷", "94": "🇬🇹", "95": "🇦🇪",
    "96": "🇿🇼", "97": "🇵🇷", "98": "🇸🇩", "99": "🇹🇬", "100": "🇰🇼", "101": "🇸🇻",
    "102": "🇱🇾", "103": "🇯🇲", "104": "ترین", "105": "🇪🇨", "106": "سوازیلند",
    "109": "🇩🇴", "114": "🇵🇹", "117": "🇦🇺", "128": "🇬🇪", "129": "🇬🇷",
    "131": "🇱🇧", "141": "🇫🇮", "163": "🇳🇴", "175": "🇦🇺", "187": "🇺🇸",
}


async def _get(params: dict):
    if not GRIZZLY_API_KEY:
        raise RuntimeError("GRIZZLY_API_KEY تنظیم نشده")
    params = {"api_key": GRIZZLY_API_KEY, **params}
    async with aiohttp.ClientSession() as session:
        async with session.get(
            BASE_URL,
            params=params,
            timeout=aiohttp.ClientTimeout(total=45),
        ) as resp:
            text = await resp.text()
            t = text.strip()
            if t.startswith("{") or t.startswith("["):
                import json
                return json.loads(t)
            return t


def _pick_name(info: dict, lang: str) -> str:
    """نام کشور از پاسخ Grizzly بر اساس زبان کاربر"""
    if not isinstance(info, dict):
        return str(info)
    lang = (lang or "fa").lower()
    if lang == "ru":
        return (
            info.get("rus")
            or info.get("ru")
            or info.get("eng")
            or info.get("en")
            or info.get("name")
            or "?"
        )
    # fa و en → انگلیسی API (گریزلی فارسی ندارد)
    return (
        info.get("eng")
        or info.get("en")
        or info.get("name")
        or info.get("rus")
        or "?"
    )


async def get_countries_map(lang: str = "fa") -> dict:
    """
    از Grizzly: { "0": {"name": "...", "flag": "🇷🇺"}, ... }
    """
    data = await _get({"action": "getCountries"})
    result = {}

    def add(cid, info):
        cid = str(cid)
        if isinstance(info, dict):
            name = _pick_name(info, lang)
        else:
            name = str(info)
        flag = FLAG_BY_ID.get(cid, "🏳️")
        result[cid] = {"name": name, "flag": flag}

    if isinstance(data, dict):
        if "countries" in data and isinstance(data["countries"], list):
            for item in data["countries"]:
                if isinstance(item, dict):
                    cid = item.get("id", item.get("country", item.get("code")))
                    if cid is not None:
                        add(cid, item)
        else:
            for cid, info in data.items():
                if str(cid).lower() in ("status", "error"):
                    continue
                add(cid, info)
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                cid = item.get("id", item.get("country", item.get("code")))
                if cid is not None:
                    add(cid, item)

    return result


async def get_services_list(lang: str = "fa") -> list:
    """
    لیست سرویس‌ها از Grizzly.
    خروجی: [ {"code": "tg", "name": "Telegram"}, ... ]
    """
    # روش ۱: getServices
    try:
        data = await _get({"action": "getServices"})
        services = []
        if isinstance(data, dict):
            # { "tg": "Telegram", ... } یا { "tg": {"name": "..."} }
            for code, info in data.items():
                if str(code).lower() in ("status", "error"):
                    continue
                if isinstance(info, dict):
                    name = (
                        info.get("name")
                        or info.get("eng")
                        or info.get("en")
                        or info.get("rus")
                        or str(code)
                    )
                else:
                    name = str(info)
                services.append({"code": str(code), "name": str(name)})
            if services:
                services.sort(key=lambda x: x["name"].lower())
                return services
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    code = item.get("code", item.get("id", item.get("service")))
                    name = item.get("name", item.get("eng", code))
                    if code:
                        services.append({"code": str(code), "name": str(name)})
            if services:
                services.sort(key=lambda x: x["name"].lower())
                return services
    except Exception as e:
        print(f"getServices error: {e}")

    # روش ۲: استخراج کد سرویس از getPrices (یک کشور پرتقاضا)
    try:
        prices = await _get({"action": "getPrices", "country": "0"})
        codes = set()
        if isinstance(prices, dict):
            for country_id, svcs in prices.items():
                if isinstance(svcs, dict):
                    for code in svcs.keys():
                        codes.add(str(code))
        services = [{"code": c, "name": c.upper()} for c in sorted(codes)]
        return services
    except Exception as e:
        print(f"getPrices fallback services error: {e}")
        return []

async def get_countries_for_service(service: str, lang: str = "fa") -> list:
    import asyncio
    service = (service or "tg").strip()

    names = {}
    try:
        names = await asyncio.wait_for(get_countries_map(lang), timeout=12)
    except Exception as e:
        print("getCountries skip:", e)

    try:
        prices = await asyncio.wait_for(
            _get({"action": "getPrices", "service": service}),
            timeout=18,
        )
    except asyncio.TimeoutError:
        return [{"error": "زمان پاسخ Grizzly تمام شد (getPrices)"}]
    except Exception as e:
        return [{"error": f"getPrices: {e}"}]

    if isinstance(prices, str):
        return [{"error": prices}]
    if not isinstance(prices, dict):
        return [{"error": "BAD_PRICES_FORMAT"}]

    rows = []
    for country_id, services in prices.items():
        if not isinstance(services, dict):
            continue
        info = services.get(service)
        if info is None:
            if "cost" in services or "count" in services:
                info = services
            else:
                continue

        cost, count = 0.0, 0
        if isinstance(info, dict):
            try:
                cost = float(info.get("cost") or 0)
            except (TypeError, ValueError):
                cost = 0.0
            try:
                count = int(float(info.get("count") or 0))
            except (TypeError, ValueError):
                count = 0
            if cost == 0 and count == 0:
                for k, v in info.items():
                    try:
                        cost = float(k)
                        count = int(float(v))
                        break
                    except (TypeError, ValueError):
                        continue
        else:
            try:
                cost = float(info)
            except (TypeError, ValueError):
                continue

        if count <= 0:
            continue

        try:
            price_toman = int(round(cost * float(PROFIT_MARGIN) * float(DOLLAR_TO_TOMAN)))
        except Exception:
            continue
        if price_toman <= 0:
            continue

        cid = str(country_id)
        meta = names.get(cid) or {}
        if isinstance(meta, dict):
            name = meta.get("name") or f"#{cid}"
            flag = meta.get("flag") or "🏳️"
        else:
            name, flag = f"#{cid}", "🏳️"

        rows.append({
            "country_id": cid,
            "name": name,
            "flag": flag,
            "cost_usd": cost,
            "count": count,
            "price_toman": price_toman,
        })

    rows.sort(key=lambda x: (x["price_toman"], -x["count"]))
    return rows


async def get_number(service: str, country_id: str) -> dict:
    service = (service or "tg").strip()
    country_id = str(country_id).strip()
    try:
        text = await _get({
            "action": "getNumber",
            "service": service,
            "country": country_id,
        })
    except Exception as e:
        return {"error": str(e)}

    if not isinstance(text, str):
        text = str(text)
    text = text.strip()

    if text.startswith("ACCESS_NUMBER"):
        parts = text.split(":")
        if len(parts) >= 3:
            return {
                "id": parts[1].strip(),
                "phone": parts[2].strip(),
                "source": "grizzly",
                "country_id": country_id,
                "service": service,
            }
        return {"error": f"BAD_RESPONSE:{text}"}
    return {"error": text or "NO_NUMBER"}