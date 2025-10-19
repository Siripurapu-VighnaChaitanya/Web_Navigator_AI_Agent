from flask import Flask, render_template, request, jsonify, send_file
from main import perform_search
import io
import csv

app = Flask(__name__)

# Server-side history storage
history = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    query = request.form.get('query', '')
    website = request.form.get('website', 'general')
    offset = int(request.form.get('offset', 0))
    limit = int(request.form.get('limit', 5))

    # Store query in history (server-side)
    history.append({
        "query": query,
        "website": website,
        "limit": limit
    })

    action = {
        "query": query,
        "website": website,
        "limit": 50
    }

    all_results = perform_search(action)

    results_to_send = all_results[offset:offset + limit]

    for item in results_to_send:
        item.setdefault("title", "N/A")
        item.setdefault("link", "#")
        item.setdefault("price", "")
        item.setdefault("rating", "")
        item.setdefault("image", "")
        item.setdefault("snippet", "")

    return jsonify(results_to_send)

@app.route('/download_csv')
def download_csv():
    if not history:
        return "No search history to download", 400

    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Query', 'Website', 'Limit'])  # Header
    for item in history:
        cw.writerow([item['query'], item['website'], item['limit']])

    output = io.BytesIO()
    output.write(si.getvalue().encode('utf-8'))
    output.seek(0)
    
    return send_file(
        output,
        mimetype='text/csv',
        download_name='search_history.csv',
        as_attachment=True
    )

if __name__ == "__main__":
    app.run(debug=True)
