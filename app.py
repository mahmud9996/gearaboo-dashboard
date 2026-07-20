from flask import Flask, jsonify, render_template
import json, datetime, os
from apscheduler.schedulers.background import BackgroundScheduler

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'products.json')
BIN_FILE = os.path.join(os.path.dirname(__file__), 'data', 'bin.json')

# Ensure data directory exists
os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

# Dummy product fetch - replace with real API calls
def fetch_new_products():
    # Create 5 dummy products with all required fields
    now = datetime.datetime.utcnow().isoformat() + 'Z'
    products = []
    for i in range(1,6):
        prod = {
            "product_id": f"{now.replace('-', '').replace(':','')}_p{i}",
            "name": f"Sample Product {i}",
            "category": "Category " + str(i),
            "image_url": "https://picsum.photos/200/200?random="+str(i),
            "star_rating": round(4.7 - i*0.1, 1),
            "total_reviews": 100 + i*10,
            "market_price": round(150 + i*3.5, 2),
            "wholesale_cost": round(120 + i*3, 2),
            "profit_margin": round(((150 + i*3.5)-(120 + i*3))/((150 + i*3.5))*100, 1),
            "daily_sales": 20 + i*5,
            "monthly_sales": 600 + i*50,
            "inventory_level": 200 - i*10,
            "reorder_point": 50 + i*5,
            "primary_traffic_source": "Google Search",
            "secondary_traffic_source": "Social Media",
            "conversion_rate": round(2.5 + i*0.2, 2),
            "click_through_rate": round(5.0 + i*0.5, 2),
            "customer_acquisition_cost": round(10 + i*0.5, 2),
            "customer_lifetime_value": round(200 + i*15, 2),
            "competition_price_comparison": round(155 + i*3, 2),
            "trend_relevance_score": round(70 + i*2, 1),
            "strengths": "High quality, low price",  
            "weaknesses": "Limited color options",
            "sentiment_analysis": "Positive",
            "return_rate": round(0.01 + i*0.001,4),
            "created_at": now
        }
        products.append(prod)
    return products

# Scheduler job
def scheduled_job():
    new_prods = fetch_new_products()
    # Load existing data
    data = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    # Append
    data.extend(new_prods)
    # Remove items older than 7 days
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=7)
    remaining = []
    moved_bin = []
    for p in data:
        created = datetime.datetime.fromisoformat(p['created_at'].rstrip('Z'))
        if created < cutoff:
            moved_bin.append(p)
        else:
            remaining.append(p)
    # Update data and bin
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(remaining, f, indent=2)
    if os.path.exists(BIN_FILE):
        with open(BIN_FILE, 'r', encoding='utf-8') as f:
            bin_data = json.load(f)
    else:
        bin_data = []
    bin_data.extend(moved_bin)
    with open(BIN_FILE, 'w', encoding='utf-8') as f:
        json.dump(bin_data, f, indent=2)
    print(f"Scheduled job completed. Added {len(new_prods)} products.")

# Schedule at 07:00 and 08:00 UTC daily
scheduler = BackgroundScheduler()
scheduler.add_job(scheduled_job, trigger='cron', hour='7,8')
scheduler.start()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def api_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = []
    return jsonify(data)

@app.route('/api/bin')
def api_bin():
    if os.path.exists(BIN_FILE):
        with open(BIN_FILE, 'r', encoding='utf-8') as f:
            bin_data = json.load(f)
    else:
        bin_data = []
    return jsonify(bin_data)

@app.route('/api/bin/delete/<product_id>')
def delete_from_bin(product_id):
    if not os.path.exists(BIN_FILE):
        return jsonify({"error": "Bin empty"}), 404
    with open(BIN_FILE, 'r', encoding='utf-8') as f:
        bin_data = json.load(f)
    new_bin = [p for p in bin_data if p['id'] != product_id]
    with open(BIN_FILE, 'w', encoding='utf-8') as f:
        json.dump(new_bin, f, indent=2)
    return jsonify({"deleted": product_id})

if __name__ == '__main__':
    app.run(debug=True)
