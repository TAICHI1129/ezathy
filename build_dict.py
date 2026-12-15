import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SOURCE = ROOT / "dict.txt"
OUTPUT = ROOT / "dict.html"

PARTS_OF_SPEECH = {
    "a": "Content word",
    "i": "Function word",
    "u": "Numeral",
    "e": "Name",
    "o": "Emotive word",
    "y": "Structural word",
}

# Ezaþy alphabetical order
ALPHABET = "abcdefghijklmnopqrstuvwxyzṣṭẓþð"
SORT_ORDER = {
    char: index
    for index, char in enumerate(ALPHABET)
}


def sort_key(word):
    word = unicodedata.normalize("NFC", word).casefold()

    return tuple(
        SORT_ORDER.get(char, len(ALPHABET) + ord(char))
        for char in word
    )


def load_dictionary():
    entries = []

    for line_number, raw_line in enumerate(
        SOURCE.read_text(encoding="utf-8").splitlines(), 1
    ):
        line = raw_line.strip()

        if not line:
            continue

        parts = line.split(maxsplit=1)

        if len(parts) != 2:
            raise ValueError(
                f"Invalid dictionary entry at line {line_number}: {raw_line}"
            )

        word, translation = parts

        initial_vowel = word[0].lower()

        if initial_vowel not in PARTS_OF_SPEECH:
            raise ValueError(
                f"Invalid initial vowel at line {line_number}: {word}"
            )

        entries.append({
            "word": word,
            "translation": translation,
            "partOfSpeech": PARTS_OF_SPEECH[initial_vowel],
        })

    # Sort entries alphabetically
    entries.sort(
        key=lambda entry: sort_key(entry["word"])
    )

    # Rewrite dict.txt in alphabetical order
    SOURCE.write_text(
        "\n".join(
            f'{entry["word"]} {entry["translation"]}'
            for entry in entries
        ) + ("\n" if entries else ""),
        encoding="utf-8"
    )

    return entries


def generate_html(entries):
    dictionary_json = json.dumps(
        entries,
        ensure_ascii=False,
        separators=(",", ":")
    )

    # Prevent embedded data from terminating the JSON script element.
    dictionary_json = (
        dictionary_json
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )

    template = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f5f7fa">
<title>Ezaþy Dictionary</title>

<style>
:root {
    --primary: #243b53;
    --accent: #527da8;
    --background: #f5f7fa;
    --surface: #ffffff;
    --text: #263238;
    --muted: #667788;
    --border: #dce3ea;
}

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    background: var(--background);
    color: var(--text);
    font-family: Arial, sans-serif;
    line-height: 1.6;
}

header {
    background: var(--primary);
    color: white;
    padding: 45px 20px;
    text-align: center;
}

header h1 {
    font-family: Georgia, serif;
    font-size: 2.5rem;
    letter-spacing: 0.04em;
}

header p {
    color: #d6e1eb;
    margin-top: 5px;
}

main {
    max-width: 850px;
    margin: 35px auto;
    padding: 0 18px;
}

.search-area {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 20px;
    margin-bottom: 20px;
}

input, select {
    width: 100%;
    padding: 12px 14px;
    border: 1px solid var(--border);
    border-radius: 6px;
    font-size: 1rem;
    background: white;
    color: var(--text);
}

input:focus, select:focus {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
}

.filters {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-top: 12px;
}

#count {
    color: var(--muted);
    font-size: 0.9rem;
    margin: 18px 0 10px;
}

.entry {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px 20px;
    margin-bottom: 10px;
}

.entry-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
}

.word {
    color: var(--primary);
    font-family: Georgia, serif;
    font-size: 1.35rem;
    font-weight: bold;
    overflow-wrap: anywhere;
}

.translation {
    margin-top: 5px;
}

.pos {
    background: #edf2f7;
    color: #425466;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 0.75rem;
    white-space: nowrap;
}

#empty {
    display: none;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    color: var(--muted);
    padding: 30px;
    text-align: center;
}

footer {
    color: var(--muted);
    font-size: 0.85rem;
    padding: 30px 20px;
    text-align: center;
}

@media (max-width: 500px) {
    .filters {
        grid-template-columns: 1fr;
    }

    .entry-top {
        align-items: flex-start;
    }
}
</style>
</head>

<body>

<header>
    <h1>Ezaþy Dictionary</h1>
    <p>English Dictionary</p>
</header>

<main>
    <div class="search-area">
        <input
            type="search"
            id="search"
            placeholder="Search words or translations..."
            autocomplete="off"
        >

        <div class="filters">
            <select id="category">
                <option value="">All parts of speech</option>
                <option value="Content word">Content words</option>
                <option value="Function word">Function words</option>
                <option value="Numeral">Numerals</option>
                <option value="Name">Names</option>
                <option value="Emotive word">Emotive words</option>
                <option value="Structural word">Structural words</option>
            </select>
        </div>
    </div>

    <p id="count"></p>

    <div id="results"></div>

    <div id="empty">
        No matching entries found.
    </div>
</main>

<footer>
    <p>Ezaþy Dictionary</p>
</footer>

<script id="dictionary-data" type="application/json">
__DICTIONARY_JSON__
</script>

<script>
"use strict";

const dictionary = JSON.parse(
    document.getElementById("dictionary-data").textContent
);

const searchInput = document.getElementById("search");
const categorySelect = document.getElementById("category");
const results = document.getElementById("results");
const count = document.getElementById("count");
const empty = document.getElementById("empty");

function createEntry(entry) {
    const article = document.createElement("article");
    article.className = "entry";

    const top = document.createElement("div");
    top.className = "entry-top";

    const word = document.createElement("div");
    word.className = "word";
    word.textContent = entry.word;

    const pos = document.createElement("span");
    pos.className = "pos";
    pos.textContent = entry.partOfSpeech;

    const translation = document.createElement("div");
    translation.className = "translation";
    translation.textContent = entry.translation;

    top.append(word, pos);
    article.append(top, translation);

    return article;
}

function render() {
    const query = searchInput.value.trim().toLowerCase();
    const category = categorySelect.value;

    const filtered = dictionary.filter(entry => {
        const matchesSearch =
            entry.word.toLowerCase().includes(query) ||
            entry.translation.toLowerCase().includes(query);

        const matchesCategory =
            !category || entry.partOfSpeech === category;

        return matchesSearch && matchesCategory;
    });

    results.replaceChildren();

    for (const entry of filtered) {
        results.appendChild(createEntry(entry));
    }

    count.textContent =
        `${filtered.length} / ${dictionary.length} entries`;

    empty.style.display = filtered.length === 0
        ? "block"
        : "none";
}

searchInput.addEventListener("input", render);
categorySelect.addEventListener("change", render);

render();
</script>

</body>
</html>'''

    OUTPUT.write_text(
        template.replace("__DICTIONARY_JSON__", dictionary_json),
        encoding="utf-8"
    )


if __name__ == "__main__":
    entries = load_dictionary()
    generate_html(entries)
    print(f"Generated {OUTPUT.name}: {len(entries)} entries")
