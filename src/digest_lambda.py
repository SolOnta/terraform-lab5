import json
import boto3
import urllib.request
from datetime import datetime, timezone

s3 = boto3.client("s3")

BUCKET = "fedoryshyn-mykola-20-digest"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast?latitude=49.84&longitude=24.03&current_weather=true"


def lambda_handler(event, context):
    try:
        response = urllib.request.urlopen(WEATHER_URL, timeout=10)
        data = json.loads(response.read().decode("utf-8"))
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Failed to fetch weather", "details": str(e)}, ensure_ascii=False)
        }

    weather = data.get("current_weather", {})
    temp = weather.get("temperature")
    wind = weather.get("windspeed")
    time = weather.get("time")

    digest = {
        "time": datetime.now(timezone.utc).isoformat(),
        "summary": f"The weather is {temp} degrees Celsius with wind speed {wind} meters per second",
        "weather": {
            "time": time,
            "interval": weather.get("interval"),
            "temperature": temp,
            "windspeed": wind,
            "winddirection": weather.get("winddirection"),
            "is_day": weather.get("is_day"),
            "weathercode": weather.get("weathercode")
        }
    }

    key = f"digest-{datetime.now(timezone.utc).strftime('%Y-%m-%d-%H-%M-%S')}.json"

    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=json.dumps(digest, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json; charset=utf-8"
    )

    return {
        "statusCode": 200,
        "body": json.dumps({"message": "digest saved", "key": key}, ensure_ascii=False)
    }