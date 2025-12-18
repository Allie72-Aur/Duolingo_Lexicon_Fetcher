import re
import os
import json
import csv

# -----Configuration---------------------
CURL_FILE = "curl.sh"
RESULTS_DIR = "duolingo_vocabulary_items"
PAGE_SIZE = 1000
CSV_FILE = "duolingo_vocabulary.csv"
# ---------------------------------------

# I first need to read the curl.sh file, parse the curl command and create a template
# of the correct form of the api request
with open(CURL_FILE) as f:
    curl_cmd = f.read()

# Parse the curl command and create a template of the correct form of the api request
# I will extract the URL from the first line of the curl command

# Extracting the full URL (first quoted string)
url_match = re.search(r"curl\s+'(.*?)'", curl_cmd, re.DOTALL)
if not url_match:
    raise ValueError("Could not find the main API URL.")

full_url = url_match.group(1).replace("\\\n", "").strip()

# Replace the limit and startIndex parameters with placeholders
template_url = re.sub(r"limit=\d+", "limit={{LIMIT}}", full_url)
template_url = re.sub(r"startIndex=\d+", "startIndex={{START_INDEX}}", template_url)
print("Template URL:", template_url)

# Create a new curl command template script file, with the url replaced
with open("api_request.sh", "w") as f:
    new_curl_cmd = re.sub(
        r"curl\s+'.*?'", f"curl '{template_url}'", curl_cmd, flags=re.DOTALL
    )
    f.write(new_curl_cmd)

# Make the api requests and save the results to files in the 'vocab_items' folder
os.makedirs(RESULTS_DIR, exist_ok=True)

start_index = 0
while True:
    # Create the actual URL for this request
    request_url = template_url.replace("{{LIMIT}}", str(PAGE_SIZE)).replace(
        "{{START_INDEX}}", str(start_index)
    )

    # Create the curl command for this request
    request_curl_cmd = re.sub(
        r"curl\s+'.*?'", f"curl '{request_url}'", curl_cmd, flags=re.DOTALL
    )

    # Save the curl command to a temporary file
    temp_curl_file = "temp_request.sh"
    with open(temp_curl_file, "w") as f:
        f.write(request_curl_cmd)

    # Execute the curl command and capture the output
    output_file_name = (
        f"vocabulary_items_{start_index:04d}-{start_index + PAGE_SIZE - 1:04d}.temp.json"
    )
    output_file = os.path.join(RESULTS_DIR, output_file_name)
    os.system(f"bash {temp_curl_file} > {output_file}")

    print(f"Saved results to {output_file}")

    # Check if we received less than PAGE_SIZE items, indicating we are done
    with open(output_file) as f:
        data = json.load(f)
        pagination_data = data.get("pagination", {})
        page_size = pagination_data.get("pageSize", 0)
        requested_size = pagination_data.get("requestedPageSize", PAGE_SIZE)

        if page_size < requested_size:
            total_lexemes = data.get("totalLexemes", 0)
            print("Finished fetching vocabulary items.")
            break

    start_index += PAGE_SIZE

# Process all the saved files to extract vocabulary items and save them into a single JSON file
all_vocab_items = []
for file_name in os.listdir(RESULTS_DIR):
    if file_name.endswith(".json"):
        with open(os.path.join(RESULTS_DIR, file_name)) as f:
            data = json.load(f)
            items = data.get("learnedLexemes", [])
            all_vocab_items.extend(items)

# Create a dict to hold all vocabulary items, plus metadata
lexicon = {
    "metadata": {
        "source": "Duolingo Learned-Lexemes API",
        "total_lexemes": total_lexemes,
    },
    "learned_lexemes": all_vocab_items,
}

# Save the aggregated vocabulary items to a single JSON file
aggregated_file = os.path.join(RESULTS_DIR, "duolingo_vocabulary_items.json")
with open(aggregated_file, "w") as f:
    json.dump(lexicon, f, indent=2, ensure_ascii=False)
print(f"The full list of vocabulary items saved to {aggregated_file}")

# Ensure the word counts match, just as a sanity check
assert len(lexicon["learned_lexemes"]) == len(all_vocab_items), (
    "Mismatch in total lexemes count!"
)

# Write all word, translation pairs to a csv file in the same directory
# as this script
with open(CSV_FILE, "w", newline="", encoding="utf-8") as csvfile:
    csv_writer = csv.writer(csvfile)
    csv_writer.writerow(["word", "translation"])  # Write header
    for item in lexicon["learned_lexemes"]:
        word = item.get("text", "")
        translations = item.get("translations", "")
        csv_writer.writerow([word, ','.join(translations)])
print(f"The vocabulary items have been written to {CSV_FILE}")
