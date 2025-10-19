from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from serpapi import Client as SerpClient

# 🔑 Replace with your actual SerpAPI key if using general search
SERPAPI_KEY = "b228595336ddfd7c8c33c02c85d900901042183b7ae81e9a70f40ca6bf5cf615"

# Product keywords to detect product-related queries
PRODUCT_KEYWORDS = [
    "laptop", "mobile", "smartphone", "headphone", "camera",
    "tv", "watch", "shoes", "tablet", "keyboard", "monitor",
    "speaker", "printer", "router", "console", "fridge",
    "washing machine", "ac", "refrigerator", "microwave", "oven"
]

def is_product_query(query):
    query_lower = query.lower()
    return any(word in query_lower for word in PRODUCT_KEYWORDS)

def perform_search(action):
    website = action['website'].lower()
    query = action['query']
    limit = action.get('limit', 5)

    if 'amazon' in website:
        return scrape_amazon(query, limit)
    elif 'meesho' in website:
        return scrape_meesho(query, limit)
    elif website == 'general':
        # ✅ Call SerpAPI function
        results = search_general(query, limit=1)  # get only top answer
        if results:
            # Pick only the snippet or title of the top result
            answer_text = results[0].get("snippet") or results[0].get("title")
            results = [{"title": "Answer", "snippet": answer_text}]
        else:
            results = [{"title": "Answer", "snippet": "No exact answer found."}]
        return results  # ✅ Important: return results here
    else:
        print("❌ Unsupported website.")
        return []



# ------------------------- AMAZON SCRAPER -------------------------
def scrape_amazon(query, limit=5):
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        url = f"https://www.amazon.in/s?k={query.replace(' ', '+')}"
        print(f"🌐 Opening: {url}")
        page.goto(url)
        page.wait_for_timeout(3000)

        try:
            page.wait_for_selector("div.s-main-slot div[data-component-type='s-search-result']", timeout=20000)
        except PlaywrightTimeoutError:
            print("❌ Amazon results not found.")
            browser.close()
            return []

        products = page.query_selector_all("div.s-main-slot div[data-component-type='s-search-result']")[:limit]

        for i, product in enumerate(products, start=1):
            title_el = product.query_selector("h2 a span") or product.query_selector("h2 span")
            price_whole = product.query_selector("span.a-price-whole")
            price_frac = product.query_selector("span.a-price-fraction")
            rating_el = product.query_selector("span.a-icon-alt")
            img_el = product.query_selector("img.s-image")

            # ✅ Try multiple ways to get the link
            link_el = product.query_selector("h2 a")
            raw_href = None
            if link_el:
                raw_href = link_el.get_attribute("href")

            # ✅ Fallback: use ASIN if href is missing
            if not raw_href or raw_href == "#":
                asin = product.get_attribute("data-asin")
                if asin:
                    raw_href = f"/dp/{asin}"

            print(f"[{i}] RAW HREF: {raw_href}")

            link = "N/A"
            if raw_href:
                if raw_href.startswith("/"):
                    link = "https://www.amazon.in" + raw_href
                elif raw_href.startswith("http"):
                    link = raw_href

            results.append({
                "title": title_el.inner_text().strip() if title_el else "N/A",
                "price": (price_whole.inner_text().strip() if price_whole else "N/A") +
                         (price_frac.inner_text().strip() if price_frac else ""),
                "rating": rating_el.inner_text().strip() if rating_el else "N/A",
                "link": link,
                "image": img_el.get_attribute("src") if img_el else ""
            })

        browser.close()
        return results

# ------------------------- SERP API SEARCH (GENERAL) -------------------------
def search_general(query, limit=5):
    results = []
    params = {
        "engine": "google",
        "q": query,
        "api_key": SERPAPI_KEY,
        "num": limit,
        "hl": "en"
    }

    # Use the SerpApi Client API. Client.search returns a parsed dict.
    client = SerpClient(api_key=SERPAPI_KEY)
    data = client.search(params)
    print("Raw SerpAPI response:", data)

    # 1️⃣ First Priority: Organic Results (most common)
    if "organic_results" in data and data["organic_results"]:
        for item in data["organic_results"][:limit]:
            results.append({
                "title": item.get("title", "N/A"),
                "link": item.get("link", "N/A"),
                "snippet": item.get("snippet", item.get("description", "N/A")),
                "image": item.get("thumbnail", "")
            })

    # 2️⃣ Knowledge Graph (for queries like "Elon Musk", "Python language")
    if len(results) < limit and "knowledge_graph" in data:
        kg = data["knowledge_graph"]
        results.append({
            "title": kg.get("title", "N/A"),
            "link": kg.get("source", {}).get("link", "N/A"),
            "snippet": kg.get("description", "N/A"),
            "image": kg.get("header_images", [{}])[0].get("image", "")
        })

    # 3️⃣ Answer Box (for definitions, calculations, conversions, etc.)
    if len(results) < limit and "answer_box" in data:
        ab = data["answer_box"]
        results.append({
            "title": ab.get("title", query),
            "link": ab.get("link", "N/A"),
            "snippet": ab.get("answer", ab.get("snippet", "N/A")),
            "image": ab.get("thumbnail", "")
        })

    # 4️⃣ Related Questions (People Also Ask)
    if len(results) < limit and "related_questions" in data:
        for q in data["related_questions"][:limit - len(results)]:
            results.append({
                "title": q.get("question", "N/A"),
                "link": q.get("link", "N/A"),
                "snippet": q.get("snippet", "N/A"),
                "image": ""
            })

    # 5️⃣ News Results (for trending/news queries)
    if len(results) < limit and "news_results" in data:
        for news in data["news_results"][:limit - len(results)]:
            results.append({
                "title": news.get("title", "N/A"),
                "link": news.get("link", "N/A"),
                "snippet": news.get("snippet", "N/A"),
                "image": news.get("thumbnail", "")
            })

    # ✅ Fallback message
    if not results:
        print("❌ No results found for this query.")
        results.append({
            "title": "No results found",
            "link": "N/A",
            "snippet": "Try rephrasing your query or check your API key.",
            "image": ""
        })

    return results



# ------------------------- TEST (CLI) -------------------------
if __name__ == "__main__":
    print("🔹 Web Navigator AI Agent")
    print("Type 'exit' to quit.\n")

    while True:
        cmd = input("Enter your command (or 'exit' to quit): ")
        if cmd.lower() == "exit":
            break
        action = {
            "action": "search",
            "website": "amazon.in" if "amazon" in cmd.lower() else "general",
            "query": cmd,
            "limit": 5
        }
        results = perform_search(action)
        for r in results:
            print(r)
        print("✅ Results exported.\n")
