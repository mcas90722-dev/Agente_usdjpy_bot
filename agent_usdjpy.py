import os
import yfinance as yf
from google import genai
import requests

# 1. Obtener datos de USD/JPY
ticker = "USDJPY=X"
data = yf.download(ticker, period="14d", interval="1d")

if hasattr(data.columns, "nlevels") and data.columns.nlevels > 1:
    data.columns = data.columns.get_level_values(0)

precio_actual = float(data["Close"].iloc[-1])
max_14d = float(data["High"].max())
min_14d = float(data["Low"].min())
max_5d = float(data["High"].tail(5).max())
min_5d = float(data["Low"].tail(5).min())

ultimas_velas = data[["High", "Low", "Close"]].tail(5).round(3).to_string()

# 2. Prompt con el reporte técnico y el veredicto operativo obligatorio
prompt = f"""
Analiza el cruce de divisas USD/JPY (Dólar Estadounidense / Yen Japonés).
Precio de referencia actual: {precio_actual:.3f}

Datos históricos recientes:
- Máximo últimos 14 días: {max_14d:.3f}
- Mínimo últimos 14 días: {min_14d:.3f}
- Máximo últimos 5 días: {max_5d:.3f}
- Mínimo últimos 5 días: {min_5d:.3f}

Últimas 5 velas diarias (High, Low, Close):
{ultimas_velas}

Proporciona un reporte técnico corto para trading que incluya:
- Tendencia actual en el par USD/JPY.
- Niveles clave de soporte y resistencia (indicando distancia aproximada en pips o % desde {precio_actual:.3f}).
- AL FINAL, añade obligatoriamente un apartado titulado "VEREDICTO OPERATIVO" donde indiques claramente si las condiciones sugieren: **COMPRAR**, **VENDER** o **ESPERAR**, junto con una breve explicación de entrada y dónde colocar Stop Loss.
"""

# 3. Consultar a Gemini usando la librería oficial google-genai
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents=prompt
)
analisis = response.text

# 4. Enviar a Telegram
token = os.environ.get("TELEGRAM_TOKEN")
chat_id = os.environ.get("CHAT_ID")
url = f"https://api.telegram.org/bot{token}/sendMessage"

payload = {
    "chat_id": chat_id,
    "text": f"💵💴 **Reporte USD/JPY**\n\n{analisis}",
    "parse_mode": "Markdown"
}
requests.post(url, json=payload)
