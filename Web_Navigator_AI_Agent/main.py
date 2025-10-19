import json
import csv
from browser_automation import perform_search

# Keywords to detect product searches
PRODUCT_KEYWORDS = [
    "laptop", "mobile", "smartphone", "headphone", "camera",
    "tv", "watch", "shoes", "tablet", "keyboard", "monitor",
    "speaker", "printer", "router", "console", "fridge",
    "washing machine", "ac", "refrigerator", "microwave", "oven"
]

# Function to normalize website names
def normalize_website(text):
    text = text.lower()
    if 'amazon' in text:
        return 'amazon.in'
    elif 'meesho' in text:
        return 'meesho.com'
    else:
        return text

# Function to detect if query is product related
def is_product_query(query):
    query_lower = query.lower()
    return any(word in query_lower for word in PRODUCT_KEYWORDS)

# Function to parse action from user command
def parse_command(command):
    command = command.strip()
    action_dict = {"action": "search", "website": "", "query": "", "limit": 5}

    # Detect website in command
    words = command.split()
    website_word = None
    for w in words:
        if 'amazon' in w or 'meesho' in w:
            website_word = w
            break

    if website_word:
        action_dict['website'] = normalize_website(website_word)
        action_dict['query'] = command.replace(website_word, '').replace('on', '').replace('in', '').strip()
    else:
        # ✅ Product → Amazon, Non-product → General
        if is_product_query(command):
            action_dict['website'] = 'amazon.in'
        else:
            action_dict['website'] = 'general'
        action_dict['query'] = command

    # Limit general search to 1 result
    if action_dict['website'] == 'general':
        action_dict['limit'] = 1

    return action_dict



# Function to export results to CSV
def export_to_csv(results, filename="results.csv"):
    if not results:
        return
    keys = results[0].keys()
    with open(filename, "w", newline="", encoding="utf-8") as f:
        dict_writer = csv.DictWriter(f, keys)
        dict_writer.writeheader()
        dict_writer.writerows(results)
    print(f"✅ Results exported to {filename}")

# Main loop
def main():
    print("🔹 Web Navigator AI Agent")
    print("Type 'exit' to quit.\n")

    while True:
        command = input("Enter your command (or 'exit' to quit): ").strip()
        if command.lower() == 'exit':
            print("Goodbye!")
            break

        action = parse_command(command)
        print(f"Parsed Action: {action}")

        results = perform_search(action)

        if not results:
            print("❌ No results found.\n")
            continue

        # Display results
        for r in results:
            display = []
            if 'title' in r:
                display.append(f"Title: {r['title']}")
            if 'price' in r:
                display.append(f"Price: {r['price']}")
            if 'rating' in r:
                display.append(f"Rating: {r['rating']}")
            if 'snippet' in r:
                display.append(f"Snippet: {r['snippet']}")
            print("{ " + ", ".join(display) + " }")

        # Export to CSV
        export_to_csv(results)

if __name__ == "__main__":
    main()
