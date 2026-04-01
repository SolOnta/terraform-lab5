import json
import re
import boto3
from botocore.exceptions import ClientError

s3 = boto3.client("s3")
translate = boto3.client("translate", region_name="eu-central-1")

BUCKET = "fedoryshyn-mykola-20-digest"
DIGEST_KEY_RE = re.compile(r"^digest-.*\.json$")
CACHE_PREFIX = "cache/"


def make_response(status_code, payload):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json; charset=utf-8"
        },
        "body": json.dumps(payload, ensure_ascii=False)
    }


def translate_text_safe(text, lang):
    if not isinstance(text, str) or not text.strip():
        return text

    if lang == "en":
        return text

    try:
        result = translate.translate_text(
            Text=text,
            SourceLanguageCode="en",
            TargetLanguageCode=lang
        )
        print("TRANSLATED:", result["TranslatedText"])
        return result["TranslatedText"]

    except Exception as e:
        print("TRANSLATE ERROR:", str(e))
        return text


def translate_json_values(value, lang):
    print("TYPE:", type(value))

    if isinstance(value, dict):
        new_dict = {}
        for k, v in value.items():
            print("KEY:", k)
            new_dict[k] = translate_json_values(v, lang)
        return new_dict

    elif isinstance(value, list):
        return [translate_json_values(v, lang) for v in value]

    elif isinstance(value, str):
        print("TRANSLATING STRING:", value)
        return translate_text_safe(value, lang)

    else:
        print("SKIP:", value)
        return value


def get_latest_digest_key():
    paginator = s3.get_paginator("list_objects_v2")
    candidates = []

    for page in paginator.paginate(Bucket=BUCKET):
        for obj in page.get("Contents", []):
            if DIGEST_KEY_RE.fullmatch(obj["Key"]):
                candidates.append(obj)

    if not candidates:
        return None

    return max(candidates, key=lambda x: x["LastModified"])["Key"]


def read_json_from_s3(key):
    obj = s3.get_object(Bucket=BUCKET, Key=key)
    return json.loads(obj["Body"].read().decode("utf-8"))


def write_json_to_s3(key, data):
    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=json.dumps(data, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json; charset=utf-8"
    )


def lambda_handler(event, context):
    params = event.get("queryStringParameters") or {}
    lang = (params.get("lang") or "en").lower()

    latest_key = get_latest_digest_key()
    if not latest_key:
        return make_response(404, {"error": "No digest files found"})

    try:
        original_data = read_json_from_s3(latest_key)
    except ClientError as e:
        return make_response(500, {
            "error": "Failed to read digest from S3",
            "details": str(e)
        })

    digest_name = latest_key.rsplit(".", 1)[0]
    cache_key = f"{CACHE_PREFIX}{digest_name}-{lang}.json"

    try:
        cached_data = read_json_from_s3(cache_key)
        return make_response(200, {
            "s3_key": latest_key,
            "cached": True,
            "lang": lang,
            "original": original_data,
            "translated": cached_data.get("translated")
        })
    except ClientError as e:
        code = e.response.get("Error", {}).get("Code", "")
        if code not in ("NoSuchKey", "404", "NotFound"):
            return make_response(500, {
                "error": "Failed to read cache from S3",
                "details": str(e)
            })

    translated_data = translate_json_values(original_data, lang)

    result_to_cache = {
        "lang": lang,
        "translated": translated_data
    }

    try:
        write_json_to_s3(cache_key, result_to_cache)
    except ClientError as e:
        return make_response(500, {
            "error": "Failed to write cache to S3",
            "details": str(e)
        })

    return make_response(200, {
        "s3_key": latest_key,
        "cached": False,
        "lang": lang,
        "original": original_data,
        "translated": translated_data
    })