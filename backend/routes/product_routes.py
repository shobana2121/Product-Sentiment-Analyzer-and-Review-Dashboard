from flask import Blueprint, jsonify
from models.db import reviews

product_bp = Blueprint("products", __name__)

@product_bp.route("/sentiment-summary", methods=["GET"])
def sentiment_summary():
    pipeline = [
        {"$group": {"_id": "$sentiment", "count": {"$sum": 1}}}
    ]
    result = list(reviews.aggregate(pipeline))
    return jsonify(result)
