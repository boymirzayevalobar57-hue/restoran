"""AWS Lambda varianti: buyurtma holatini kuzatish funksiyasi (API Gateway proxy integratsiyasi).
Holatlar DynamoDB jadvalida saqlanadi (jadval nomi - ORDER_TABLE environment variable)."""
import json
import os
import time

import boto3

TRANSITIONS = {
    "yangi": ["tayyorlanmoqda", "bekor"],
    "tayyorlanmoqda": ["tayyor", "bekor"],
    "tayyor": ["yetkazildi"],
    "yetkazildi": [],
    "bekor": [],
}
table = boto3.resource("dynamodb").Table(os.environ.get("ORDER_TABLE", "order_status"))


def _resp(code, body):
    return {"statusCode": code, "headers": {"Content-Type": "application/json"}, "body": json.dumps(body)}


def lambda_handler(event, context):
    method = event.get("httpMethod")
    oid = (event.get("pathParameters") or {}).get("order_id")
    if oid is None or not str(oid).isdigit():
        return _resp(400, {"error": "order_id noto'g'ri"})
    oid = int(oid)
    item = table.get_item(Key={"order_id": oid}).get("Item")

    if method == "GET":
        return _resp(200, {"order_id": oid, "status": item["status"]}) if item else _resp(404, {"error": "Topilmadi"})

    body = json.loads(event.get("body") or "{}")
    if method == "POST":
        if item:
            return _resp(409, {"error": "Mavjud"})
        table.put_item(Item={"order_id": oid, "status": "yangi", "updated": int(time.time())})
        return _resp(201, {"order_id": oid, "status": "yangi"})
    if method == "PUT":
        new = body.get("status")
        if not item:
            return _resp(404, {"error": "Topilmadi"})
        if new not in TRANSITIONS[item["status"]]:
            return _resp(400, {"error": f"{item['status']} -> {new} mumkin emas"})
        table.update_item(Key={"order_id": oid}, UpdateExpression="SET #s=:s, updated=:u",
                          ExpressionAttributeNames={"#s": "status"},
                          ExpressionAttributeValues={":s": new, ":u": int(time.time())})
        return _resp(200, {"order_id": oid, "status": new})
    return _resp(405, {"error": "Metod qo'llab-quvvatlanmaydi"})
