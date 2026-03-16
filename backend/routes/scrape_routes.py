from flask import Blueprint, request, jsonify
from scraping.amazon_scraper import scrape_amazon_reviews
from sentiment.analyzer import analyze_sentiment
from models.db import reviews

scrape_bp = Blueprint("scrape", __name__)

@scrape_bp.route("/scrape", methods=["POST"])
def scrape_reviews():
    data = request.json
    url = data.get("url")
    platform = data.get("platform")

    if platform == "amazon":
        raw_reviews = scrape_amazon_reviews(url)
    else:
        return jsonify({"error": "Unsupported platform"}), 400

    analyzed = []
    for r in raw_reviews:
        sentiment = analyze_sentiment(r)
        review_doc = {
            "review": r,
            "sentiment": sentiment
        }
        reviews.insert_one(review_doc)
        analyzed.append(review_doc)

    return jsonify({
        "total_reviews": len(analyzed),
        "reviews": analyzed
    })
