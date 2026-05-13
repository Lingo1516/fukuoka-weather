#!/usr/bin/env python3
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import pytz
import os

WEATHER_API = "https://api.open-meteo.com/v1/forecast"
FUKUOKA_LAT = 33.5904
FUKUOKA_LON = 130.4017
EMAIL_RECIPIENT = "lingo1516@gmail.com"
GMAIL_USER = "lingo1516@gmail.com"
GMAIL_APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]

def get_weather(lat, lon, timezone):
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum,precipitation_probability_max",
        "timezone": timezone,
        "forecast_days": 2
    }
    import time
    for attempt in range(3):
        try:
            response = requests.get(WEATHER_API, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            if attempt < 2:
                print(f"⚠️ 第 {attempt+1} 次嘗試失敗: {e}，30 秒後重試...")
                time.sleep(30)
            else:
                raise

def weather_code_to_text(code):
    weather_map = {
        0: "晴天", 1: "大部分晴朗", 2: "部分多雲", 3: "陰天", 45: "霧", 48: "結冰霧",
        51: "小雨", 53: "中雨", 55: "大雨", 61: "小雨", 63: "中雨", 65: "大雨",
        71: "小雪", 73: "中雪", 75: "大雪", 80: "陣雨", 81: "陣雨", 82: "暴雨",
        85: "陣雪", 86: "陣雪", 95: "雷暴", 96: "雷暴冰雹", 99: "雷暴冰雹"
    }
    return weather_map.get(code, "未知")

def create_city_html(city_name, weather_data):
    current = weather_data["current"]
    daily = weather_data["daily"]

    today_date = datetime.now().strftime("%Y-%m-%d")
    tomorrow_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")

    html = f"""
    <div style="background: #f9f9f9; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #1e88e5;">
        <h2 style="color: #1e88e5; margin-top: 0;">{city_name}</h2>

        <h3 style="margin-top: 15px; color: #333;">今日 ({today_date})</h3>
        <div style="background: white; padding: 15px; border-radius: 5px; margin-bottom: 10px;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
                <div>
                    <div style="color: #666; font-size: 14px;">天氣狀況</div>
                    <div style="font-size: 18px; margin-top: 5px;">{weather_code_to_text(current["weather_code"])}</div>
                </div>
                <div>
                    <div style="color: #666; font-size: 14px;">當前溫度</div>
                    <div style="font-size: 24px; color: #d32f2f; margin-top: 5px;">{current["temperature_2m"]}°C</div>
                </div>
            </div>
            <div style="margin-top: 10px;">
                <div style="color: #666; font-size: 14px;">風速</div>
                <div style="font-size: 18px; margin-top: 5px;">{current["wind_speed_10m"]} km/h</div>
            </div>
        </div>

        <h3 style="margin-top: 15px; color: #333;">明日 ({tomorrow_date})</h3>
        <div style="background: white; padding: 15px; border-radius: 5px;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 10px;">
                <div>
                    <div style="color: #666; font-size: 14px;">天氣狀況</div>
                    <div style="font-size: 18px; margin-top: 5px;">{weather_code_to_text(daily["weather_code"][1])}</div>
                </div>
                <div>
                    <div style="color: #666; font-size: 14px;">溫度範圍</div>
                    <div style="font-size: 18px; margin-top: 5px;">{daily["temperature_2m_min"][1]}°C ~ {daily["temperature_2m_max"][1]}°C</div>
                </div>
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
                <div>
                    <div style="color: #666; font-size: 14px;">降雨機率</div>
                    <div style="font-size: 18px; margin-top: 5px;">{daily["precipitation_probability_max"][1]}%</div>
                </div>
                <div>
                    <div style="color: #666; font-size: 14px;">降雨量</div>
                    <div style="font-size: 18px; margin-top: 5px;">{daily["precipitation_sum"][1]:.1f} mm</div>
                </div>
            </div>
        </div>
    </div>
    """
    return html

def send_weather_email():
    print("📍 正在獲取福岡天氣...")
    fukuoka_weather = get_weather(FUKUOKA_LAT, FUKUOKA_LON, "Asia/Tokyo")

    today_date = datetime.now().strftime("%Y-%m-%d")
    subject = f"福岡天氣預報 - {today_date}"

    fukuoka_html = create_city_html("🗾 福岡", fukuoka_weather)

    jst = pytz.timezone('Asia/Tokyo')
    jst_time = datetime.now(jst).strftime('%Y-%m-%d %H:%M')

    html_content = f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; background: #f5f5f5; padding: 20px; }}
            .container {{ max-width: 700px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .header {{ background: linear-gradient(135deg, #1e88e5 0%, #1565c0 100%); color: white; padding: 25px; border-radius: 8px; margin-bottom: 25px; text-align: center; }}
            .header h1 {{ margin: 0; font-size: 28px; }}
            .header p {{ margin: 8px 0 0 0; opacity: 0.9; }}
            .footer {{ color: #999; font-size: 12px; margin-top: 25px; text-align: center; border-top: 1px solid #eee; padding-top: 15px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🌍 福岡天氣預報</h1>
                <p>更新時間：{jst_time} (JST)</p>
            </div>

            {fukuoka_html}

            <div class="footer">
                <p>此郵件由自動化天氣系統生成</p>
                <p>天氣數據來源：Open-Meteo</p>
            </div>
        </div>
    </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = GMAIL_USER
    msg["To"] = EMAIL_RECIPIENT
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    print("📧 正在發送郵件...")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.send_message(msg)

    print(f"✅ 天氣郵件已發送到 {EMAIL_RECIPIENT}")

if __name__ == "__main__":
    try:
        send_weather_email()
    except Exception as e:
        print(f"❌ 錯誤: {e}")
        raise
