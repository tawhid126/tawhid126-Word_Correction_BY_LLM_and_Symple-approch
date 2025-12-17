from typing import Dict, List
import difflib

# exmple_map

CORRUPTION_MAP: Dict[str, str] = {
    "্যাসীয়": "গ্যাসীয়",
    "্যাসিয়": "গ্যাসীয়",
    "ুব": "খুব",
    "োনো": "কোনো",
    "িদ্যুৎ": "বিদ্যুৎ",
    "াবিক্রিয়া": "প্রতিক্রিয়া",
    "পদাথ": "পদার্থ",
    "উত্তপ": "উত্তাপ",
}

def read_word_context_pairs(file_path: str) -> List[tuple[str, str]]:
    pairs = []
    with open(file_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or '->' not in line:
                continue
            word, context = [x.strip() for x in line.split('->', 1)]
            pairs.append((word, context))
    return pairs


def write_word_context_pairs(file_path: str, pairs: List[tuple[str, str]]):
    with open(file_path, "w", encoding="utf-8") as f:
        for word, context in pairs:
            f.write(f"{word} -> {context}\n")


def correct_word(word: str) -> str:
    if word in CORRUPTION_MAP:
        return CORRUPTION_MAP[word]
    matches = difflib.get_close_matches(word, CORRUPTION_MAP.keys(), n=1, cutoff=0.7)
    if matches:
        return CORRUPTION_MAP[matches[0]]
    return word

def main():
    input_file = "corrupted_words.txt"
    output_file = "corrected_words.txt"

    pairs = read_word_context_pairs(input_file)
    corrected_pairs = [(correct_word(word), context) for word, context in pairs]
    write_word_context_pairs(output_file, corrected_pairs)
    print(f"Correction completed. {len(pairs)} words processed. Output saved to {output_file}")

if __name__ == "__main__":
    main()

