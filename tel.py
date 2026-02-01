import time
import json
import requests
import os
from datetime import datetime

# ================== 설정 ==================
BOT_TOKEN = os.getenv("7977092185:AAEMdeT2sPzOakgnlZxTsEMCVYs-AXVQQV8")        # Render 환경변수
CHAT_ID = os.getenv("6948851966")            # Render 환경변수
CHECK_INTERVAL = 60                       # 초
# =========================================


def send_telegram(msg: str):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": CHAT_ID,
        "text": msg
    }
    requests.post(url, data=data, timeout=10)


def get_price(code: str) -> int:
    """
    예시: 네이버 금융
    """
    url = f"https://polling.finance.naver.com/api/realtime/domestic/stock/{code}"
    r = requests.get(url, timeout=10).json()

    # 🔥 콤마 제거 (네가 겪은 에러 해결)
    price = r["datas"][0]["closePrice"].replace(",", "")
    return int(price)


def load_stocks():
    with open("stocks.json", "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    send_telegram("📡 주식 감시 봇 시작됨")
    print("봇 시작됨")

    last_prices = {}

    while True:
        try:
            stocks = load_stocks()

            for s in stocks:
                code = s["code"]
                name = s["name"]

                price = get_price(code)

                if code not in last_prices:
                    last_prices[code] = price
                    continue

                diff = price - last_prices[code]

                if diff != 0:
                    sign = "🔺" if diff > 0 else "🔻"
                    msg = (
                        f"{sign} {name}\n"
                        f"현재가: {price:,}\n"
                        f"변동: {diff:+,}\n"
                        f"{datetime.now().strftime('%H:%M:%S')}"
                    )
                    send_telegram(msg)
                    last_prices[code] = price

                time.sleep(1)

        except Exception as e:
            err = f"⚠️ 에러 발생\n{e}"
            print(err)
            send_telegram(err)

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
