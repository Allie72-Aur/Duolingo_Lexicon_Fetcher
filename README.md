# Duolingo Lexicon Fetcher

## Description

You mastered that French verb past tense conjugation at 2 AM and immediately forgot it? We got you. This script reaches deep into Duolingo's private API endpoints, grabs every single lexeme (fancy word for "word" or "phrase") you've ever learned, and dumps it into a clean, portable, single json file.

Essentially, we turn Duolingo's secret data treasure trove into your personal, perfectly organized flashcard deck.

## How to Use this Tool

Using this script is a simple three-step process...

### Step 1: Get the `curl` Command from Your Browser

This is the only tricky part, and it gives us the secret keys (Authorization Token) needed to access your private word list.

1. Log into **Duolingo** in your web browser.
2. Navigate to the **Practice Hub** and click on **Words**.
3. Open your browser's **Developer Tools** (usually by pressing <kbd>F12</kbd> or <kbd>Ctrl+Shift+I</kbd> / <kbd>Cmd+Option+I</kbd>).
4. Go to the **Network** tab within the Developer Tools.
5. Click the "Show More Words" button on the Duolingo page. This triggers an API call.
6. Look for an entry in the Network tab named something similar to:
   * `learned-lexemes?limit=...`
   * **Right-click** on that request.
   * Select **Copy** > **Copy as curl (bash)**.

### Step 2: Set Up the Files

1. **Save the Script:** Save the main Python code as `duolexer.py`.
2. **Create `curl.sh`:** Create a new file named `curl.sh` in the *exact same directory*.
3. **Paste the Command:** Paste the entire `curl` command you copied in Step 1 into the `curl.sh` file.

### Step 3: Run the Script

1. Open your terminal or command prompt and navigate to the directory where you saved the files.
2. Run the script:

```bash
python duolexer.py
```

<!-- 3. The script will prompt you for two things:
   * **Output Format:** Enter `csv`, `json`, or `yaml`.
   * **Pagination Size:** Enter the number of words to fetch per request (default is `1000`). -->

The script will now fetch all your words page by page and save them to a file like `duolingo_vocabulary.csv` in the same directory.

## How It Works

The core challenge is that Duolingo limits the number of words you can fetch in a single API call. We overcome this by doing the following:

### 1. The `curl.sh` Parser

When you paste the `curl` command, the script uses regular expressions (`re` module) to extract the Full URL used in the api call, we then edit the parameters to load the words list a page at a time.

### 2. Paginating the Data

Once the base URL and authorization are secure, the script enters a loop:

* **First Request:** It constructs the first URL: `...learned-lexemes?limit=1000&startIndex=0`. This fetches the first 1000 words. The response also reveals the `totalLexemeCount` (e.g., 5220).
* **Looping:** The script then automatically calculates the next starting point (`startIndex`).
* Next URL: `...learned-lexemes?limit=1000&startIndex=1000`
* ...and so on, until it has fetched enough words to match the `totalLexemeCount`, ensuring *no word is left behind*.

* **Saving:** Finally, the collected list of word objects is converted and saved to multiple formats (CSV, and JSON).
