

# السلام عليكم في هذا المشروع سترى 
import os
import re
import string
from dataclasses import dataclass
from collections import Counter, defaultdict, deque
from typing import List, Tuple, Dict, Optional, Set


SENTINEL = "$$END_TEXT$$"


# -----------------------------
# Data Storage
# -----------------------------

@dataclass
class TextStore:
    """Central storage for preprocessed text (accessible to all operations)."""
    raw_text: str
    clean_text: str
    sentences: List[str]
    words: List[str]
    sentence_words: List[List[str]]


# -----------------------------
# Utility: Preprocessing
# -----------------------------

def _punct_to_space_table() -> Dict[int, str]:
    return str.maketrans({ch: " " for ch in string.punctuation})


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def preprocess_text(raw_text: str) -> TextStore:
    if raw_text is None:
        raw_text = ""

    lowered = raw_text.lower()

    # sentence split (simple, practical)
    rough_sentences = re.split(r"[.!?]+\s*|\n+", lowered)
    rough_sentences = [s.strip() for s in rough_sentences if s.strip()]

    table = _punct_to_space_table()

    # remove punctuation + normalize whitespace
    no_punct = lowered.translate(table)
    clean_text = _normalize_whitespace(no_punct)

    words = clean_text.split() if clean_text else []

    sentences: List[str] = []
    sentence_words: List[List[str]] = []
    for s in rough_sentences:
        s_clean = _normalize_whitespace(s.translate(table))
        if s_clean:
            sentences.append(s_clean)
            sentence_words.append(s_clean.split())

    return TextStore(
        raw_text=raw_text,
        clean_text=clean_text,
        sentences=sentences,
        words=words,
        sentence_words=sentence_words
    )


def preprocess_query_to_tokens(query: str) -> List[str]:
    query = (query or "").strip().lower()
    if not query:
        return []
    table = _punct_to_space_table()
    q_clean = _normalize_whitespace(query.translate(table))
    return q_clean.split()


# -----------------------------
# Input Loading
# -----------------------------

def load_text_direct() -> str:
    print("\nWelcome to The Intelligent Text Processor!")
    print(f"Please enter your text. Type '{SENTINEL}' on a new line when you are finished:\n")

    lines: List[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == SENTINEL:
            break
        lines.append(line)
    return "\n".join(lines)


def load_text_from_file() -> str:
    print("\nWelcome to The Intelligent Text Processor!")
    path = input("Please enter the full path to your text file:\n> ").strip().strip('"').strip("'")

    if not path:
        raise ValueError("Empty file path.")
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def choose_input_method() -> str:
    while True:
        choice = input("\nDo you want to load text from a file (f) or enter it directly (d)? [f/d]: ").strip().lower()
        if choice == "d":
            return load_text_direct()
        if choice == "f":
            return load_text_from_file()
        print("Invalid choice. Please type 'f' or 'd'.")


# -----------------------------
# CORE: Analytics
# -----------------------------

def word_stats(store: TextStore) -> Tuple[int, int, Counter]:
    counts = Counter(store.words)
    return len(store.words), len(counts), counts


def char_stats(store: TextStore) -> Tuple[int, Counter]:
    text_no_spaces = store.clean_text.replace(" ", "")
    counts = Counter(text_no_spaces)
    return len(text_no_spaces), counts


def print_word_frequencies(counts: Counter, limit: Optional[int] = None) -> None:
    if not counts:
        print("No words to display.")
        return

    if limit is None:
        print("\nFrequency of EACH unique word (alphabetical):")
        for w in sorted(counts.keys()):
            print(f"  {w:<20} -> {counts[w]}")
    else:
        if limit <= 0:
            print("Limit must be positive.")
            return
        print(f"\nTop {limit} most frequent words:")
        for w, c in counts.most_common(limit):
            print(f"  {w:<20} -> {c}")


def print_character_frequencies(counts: Counter, limit: Optional[int] = 120) -> None:
    if not counts:
        print("No characters to display.")
        return

    items = counts.most_common(limit) if limit is not None else counts.most_common()
    print("\nCharacter frequencies:")
    for ch, freq in items:
        print(f"  '{ch}' -> {freq}")

    if limit is not None and len(counts) > limit:
        print(f"...and {len(counts) - limit} more characters.")


# -----------------------------
# CORE: Search
# -----------------------------

def search_occurrences(store: TextStore, query: str) -> List[Tuple[int, int]]:
    q_tokens = preprocess_query_to_tokens(query)
    if not q_tokens:
        return []

    results: List[Tuple[int, int]] = []
    qlen = len(q_tokens)

    for s_idx, words in enumerate(store.sentence_words):
        if len(words) < qlen:
            continue
        for i in range(0, len(words) - qlen + 1):
            if words[i:i + qlen] == q_tokens:
                results.append((s_idx + 1, i + 1))

    return results


# -----------------------------
# CORE: Replacement
# -----------------------------

def replace_all_clean_text(clean_text: str, old: str, new: str) -> Tuple[str, int]:
    old = (old or "").strip().lower()
    new = (new or "").strip().lower()
    if not old or not new:
        return clean_text, 0

    # Whole-word replacement on cleaned text
    pattern = r"\b" + re.escape(old) + r"\b"
    updated, n = re.subn(pattern, new, clean_text)
    return updated, n


# -----------------------------
# OPTIONAL: Trie for Autocomplete (Prefix Tree)
# -----------------------------

class TrieNode:
    __slots__ = ("children", "is_end")

    def __init__(self) -> None:
        self.children: Dict[str, "TrieNode"] = {}
        self.is_end: bool = False


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_end = True

    def _collect(self, node: TrieNode, prefix: str, out: List[str], limit: int) -> None:
        # DFS collect (bounded)
        if len(out) >= limit:
            return
        if node.is_end:
            out.append(prefix)
            if len(out) >= limit:
                return
        for ch in sorted(node.children.keys()):
            self._collect(node.children[ch], prefix + ch, out, limit)
            if len(out) >= limit:
                return

    def starts_with(self, prefix: str, limit: int = 2000) -> List[str]:
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]
        out: List[str] = []
        self._collect(node, prefix, out, limit)
        return out


# -----------------------------
# Optional Models (build/rebuild)
# -----------------------------

def build_models(store: TextStore) -> Dict[str, object]:
    word_counts = Counter(store.words)
    vocab: Set[str] = set(word_counts.keys())

    # Trie for autocomplete
    trie = Trie()
    for w in vocab:
        trie.insert(w)

    # bigram/trigram maps for prediction
    bigrams: Dict[str, Counter] = defaultdict(Counter)
    trigrams: Dict[Tuple[str, str], Counter] = defaultdict(Counter)

    # Sentence boundaries must not create artificial transitions.
    for words in store.sentence_words:
        for i in range(len(words) - 1):
            bigrams[words[i]][words[i + 1]] += 1
        for i in range(len(words) - 2):
            trigrams[(words[i], words[i + 1])][words[i + 2]] += 1

    # sentiment lexicons (simple)
    positive_words = {
        "good", "great", "excellent", "amazing", "love", "like", "happy", "awesome", "nice", "wonderful",
        "fantastic", "positive", "success", "win", "best", "enjoy", "brilliant", "perfect"
    }
    negative_words = {
        "bad", "terrible", "awful", "hate", "dislike", "sad", "angry", "worst", "horrible", "negative",
        "fail", "loss", "problem", "poor", "annoying", "broken"
    }

    return {
        "word_counts": word_counts,
        "vocab": vocab,
        "trie": trie,
        "bigrams": bigrams,
        "trigrams": trigrams,
        "positive_words": positive_words,
        "negative_words": negative_words,
    }


# -----------------------------
# OPTIONAL 1: Autocomplete (Trie)
# -----------------------------

def autocomplete(models: Dict[str, object], prefix: str, top_k: int = 10) -> List[str]:
    prefix = (prefix or "").strip().lower()
    if not prefix:
        return []

    trie: Trie = models["trie"]
    word_counts: Counter = models["word_counts"]

    # collect a reasonably large candidate pool from trie, then rank by frequency
    candidates = trie.starts_with(prefix, limit=2000)
    candidates.sort(key=lambda w: (-word_counts[w], w))
    return candidates[:top_k]


# -----------------------------
# OPTIONAL 2: Next Word Prediction
# -----------------------------

def next_word_prediction(models: Dict[str, object], context: str, top_k: int = 5) -> List[Tuple[str, int]]:
    tokens = preprocess_query_to_tokens(context)
    if not tokens:
        return []

    bigrams: Dict[str, Counter] = models["bigrams"]
    trigrams: Dict[Tuple[str, str], Counter] = models["trigrams"]

    if len(tokens) >= 2:
        key = (tokens[-2], tokens[-1])
        counter = trigrams.get(key, Counter())
        if counter:
            return counter.most_common(top_k)

    counter = bigrams.get(tokens[-1], Counter())
    return counter.most_common(top_k)


# -----------------------------
# OPTIONAL 3: Spell Suggestion
# -----------------------------

def edits1(word: str) -> Set[str]:
    letters = "abcdefghijklmnopqrstuvwxyz"
    splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    deletes = {L + R[1:] for (L, R) in splits if R}
    transposes = {L + R[1] + R[0] + R[2:] for (L, R) in splits if len(R) > 1}
    replaces = {L + c + R[1:] for (L, R) in splits if R for c in letters}
    inserts = {L + c + R for (L, R) in splits for c in letters}
    return set.union(deletes, transposes, replaces, inserts)


def spell_suggestions(models: Dict[str, object], word: str, top_k: int = 8, prev_word: Optional[str] = None) -> List[Tuple[str, int]]:
    word = (word or "").strip().lower()
    if not word:
        return []

    vocab: Set[str] = models["vocab"]
    word_counts: Counter = models["word_counts"]
    bigrams: Dict[str, Counter] = models["bigrams"]

    if word in vocab:
        return [(word, word_counts[word])]

    candidates = [w for w in edits1(word) if w in vocab]
    if not candidates:
        return []

    prev_word = (prev_word or "").strip().lower()
    if prev_word and prev_word in bigrams:
        candidates.sort(key=lambda w: (-(bigrams[prev_word][w]), -word_counts[w], w))
    else:
        candidates.sort(key=lambda w: (-word_counts[w], w))

    return [(w, word_counts[w]) for w in candidates[:top_k]]


# -----------------------------
# OPTIONAL 4: Sentiment Analysis
# -----------------------------

def sentiment_analysis(models: Dict[str, object], sentence: str) -> Tuple[str, int, int]:
    tokens = preprocess_query_to_tokens(sentence)
    if not tokens:
        return ("neutral", 0, 0)

    pos_set: Set[str] = models["positive_words"]
    neg_set: Set[str] = models["negative_words"]

    pos = 0
    neg = 0
    i = 0
    while i < len(tokens):
        w = tokens[i]
        if w == "not" and i + 1 < len(tokens):
            nxt = tokens[i + 1]
            if nxt in pos_set:
                neg += 1
                i += 2
                continue
            if nxt in neg_set:
                pos += 1
                i += 2
                continue

        if w in pos_set:
            pos += 1
        elif w in neg_set:
            neg += 1
        i += 1

    if pos > neg:
        return ("positive", pos, neg)
    if neg > pos:
        return ("negative", pos, neg)
    return ("neutral", pos, neg)


# -----------------------------
# BONUS: Word Cloud Data Generation
# -----------------------------

def wordcloud_data(models: Dict[str, object]) -> List[Tuple[str, float]]:
    counts: Counter = models["word_counts"]
    if not counts:
        return []

    max_freq = max(counts.values())
    data = [(w, round(c / max_freq, 4)) for w, c in counts.items()]
    data.sort(key=lambda x: (-x[1], x[0]))
    return data


# -----------------------------
# DS Creativity: Queue + Stack
# -----------------------------

def sentiment_summary_all_sentences_queue(models: Dict[str, object], store: TextStore) -> Tuple[int, int, int]:
    """
    Use a QUEUE (deque) to process sentences sequentially.
    Returns counts of (positive_sentences, negative_sentences, neutral_sentences).
    """
    q = deque(store.sentences)  # QUEUE
    pos_s = neg_s = neu_s = 0

    while q:
        s = q.popleft()
        label, _, _ = sentiment_analysis(models, s)
        if label == "positive":
            pos_s += 1
        elif label == "negative":
            neg_s += 1
        else:
            neu_s += 1

    return pos_s, neg_s, neu_s


class AnalyzerSession:
    """Own text, derived indexes, and LIFO snapshots as one consistent state.

    Replacement uses the existing normalized-text semantics, retaining sentence
    boundaries as newlines. Undo restores the complete pre-edit TextStore.
    """

    def __init__(self, text: str) -> None:
        self.store = preprocess_text(text)
        self.models = build_models(self.store)
        self.undo_stack: List[TextStore] = []

    def replace(self, old: str, new: str) -> int:
        parts = [replace_all_clean_text(sentence, old, new)
                 for sentence in self.store.sentences]
        count = sum(n for _, n in parts)
        updated = "\n".join(text for text, _ in parts)
        if not count or updated == "\n".join(self.store.sentences):
            return 0
        next_store = preprocess_text(updated)
        next_models = build_models(next_store)
        self.undo_stack.append(self.store)
        self.store, self.models = next_store, next_models
        return count

    def undo(self) -> bool:
        if not self.undo_stack:
            return False
        previous = self.undo_stack[-1]
        models = build_models(previous)
        self.undo_stack.pop()
        self.store, self.models = previous, models
        return True


# -----------------------------
# UI Helpers
# -----------------------------

def pause_to_menu() -> None:
    input("\nPress Enter to return to the Main Menu...")


def ask_int(prompt: str, allow_empty: bool = True) -> Optional[int]:
    s = input(prompt).strip()
    if allow_empty and s == "":
        return None
    if not re.fullmatch(r"\d+", s):
        return None
    return int(s)


def show_clean_preview(store: TextStore, max_chars: int = 800) -> None:
    print("\n--- Cleaned Text Preview ---")
    if not store.clean_text:
        print("[Empty text]")
    elif len(store.clean_text) <= max_chars:
        print(store.clean_text)
    else:
        print(store.clean_text[:max_chars] + " ...")
        print(f"(Preview truncated. Total length: {len(store.clean_text)} chars)")
    print("----------------------------")


def print_menu() -> None:
    print("\n" + "=" * 70)
    print("Smart Text Analyzer - Main Menu (CORE + Optional + DS Bonus)")
    print("=" * 70)
    print("1) Word Statistics")
    print("2) Character Statistics")
    print("3) Search for a word/phrase")
    print("4) Replace a word (whole-word)")
    print("5) Show cleaned text preview")
    print("6) Autocomplete (Trie prefix suggestions)")
    print("7) Next Word Prediction (bigram/trigram)")
    print("8) Spell Suggestion (auto-correction)")
    print("9) Sentiment Analysis (single sentence)")
    print("10) Word Cloud Data Generation (bonus)")
    print("11) Sentiment Summary for ALL sentences (Queue)")
    print("12) Undo last modification (Stack)")
    print("0) Exit")
    print("=" * 70)


# -----------------------------
# Main Program
# -----------------------------

def main() -> None:
    # Load input
    try:
        raw_text = choose_input_method()
    except Exception as e:
        print(f"\nError while loading text: {e}")
        return

    # Preprocess + build models
    session = AnalyzerSession(raw_text)
    store, models = session.store, session.models

    print("\nText loaded and pre-processed successfully!")

    while True:
        print_menu()
        choice = input("Select an option by number: ").strip()

        if choice == "0":
            print("\nGoodbye!")
            break

        # ---------------- CORE ----------------
        elif choice == "1":
            print("\n[Word Statistics]")
            total, unique, counts = word_stats(store)
            print(f"- Total number of words: {total}")
            print(f"- Number of unique words (case-insensitive): {unique}")

            print("\nChoose display mode:")
            print("  1) Display frequency of EACH unique word")
            print("  2) Display Top N most frequent words")
            mode = input("Enter 1 or 2: ").strip()

            if mode == "1":
                print_word_frequencies(counts, limit=None)
            elif mode == "2":
                n = ask_int("Enter N (e.g., 10): ", allow_empty=False)
                if n is None or n <= 0:
                    print("Invalid N.")
                else:
                    print_word_frequencies(counts, limit=n)
            else:
                print("Invalid mode selection.")

            pause_to_menu()

        elif choice == "2":
            print("\n[Character Statistics]")
            total_chars, counts = char_stats(store)
            print(f"- Total characters (excluding spaces): {total_chars}")
            print_character_frequencies(counts, limit=120)
            pause_to_menu()

        elif choice == "3":
            print("\n[Search]")
            q = input("Enter a word or phrase to search: ").strip()
            results = search_occurrences(store, q)

            if not results:
                print("No occurrences found.")
            else:
                print(f"Found {len(results)} occurrence(s). Positions:")
                for sent_no, word_idx in results:
                    print(f"  Sentence #{sent_no}, word index #{word_idx}")

            pause_to_menu()

        elif choice == "4":
            print("\n[Word Replacement]")
            old = input("Replace which word? ").strip()
            new = input("Replace with what word? ").strip()

            replacements = [replace_all_clean_text(s, old, new) for s in store.sentences]
            num = sum(count for _, count in replacements)
            if all(updated == original for (updated, _), original
                   in zip(replacements, store.sentences)):
                num = 0

            if num == 0:
                print("No matching change to apply. No changes made.")
                pause_to_menu()
                continue

            print(f"\nThis will replace '{old}' with '{new}' in {num} place(s).")
            confirm = input("Confirm change? [y/n]: ").strip().lower()

            if confirm == "y":
                session.replace(old, new)
                store, models = session.store, session.models

                print("Change confirmed and applied.")
            else:
                print("Change canceled (no modifications applied).")

            pause_to_menu()

        elif choice == "5":
            show_clean_preview(store)
            pause_to_menu()

        # ---------------- OPTIONAL FEATURES ----------------
        elif choice == "6":
            print("\n[Autocomplete - Trie]")
            prefix = input("Enter a prefix (e.g., appl): ").strip()
            k = ask_int("How many suggestions? (default 10, press Enter): ", allow_empty=True)
            top_k = 10 if (k is None or k <= 0) else k

            suggestions = autocomplete(models, prefix, top_k=top_k)
            if not suggestions:
                print("No suggestions found.")
            else:
                print("Suggestions:")
                for s in suggestions:
                    print(f"  - {s}")
            pause_to_menu()

        elif choice == "7":
            print("\n[Next Word Prediction]")
            context = input("Enter previous word (or two words) as context: ").strip()
            k = ask_int("How many predictions? (default 5, press Enter): ", allow_empty=True)
            top_k = 5 if (k is None or k <= 0) else k

            preds = next_word_prediction(models, context, top_k=top_k)
            if not preds:
                print("No prediction available for this context.")
            else:
                print("Predicted next words (word -> count):")
                for w, c in preds:
                    print(f"  {w:<20} -> {c}")
            pause_to_menu()

        elif choice == "8":
            print("\n[Spell Suggestion]")
            word = input("Enter a potentially misspelled word: ").strip()
            prev = input("Optional: enter previous word for context (press Enter to skip): ").strip()

            k = ask_int("How many suggestions? (default 8, press Enter): ", allow_empty=True)
            top_k = 8 if (k is None or k <= 0) else k

            suggestions = spell_suggestions(models, word, top_k=top_k, prev_word=prev if prev else None)
            if not suggestions:
                print("No suggestions found.")
            else:
                print("Suggestions (word -> frequency):")
                for w, f in suggestions:
                    print(f"  {w:<20} -> {f}")
            pause_to_menu()

        elif choice == "9":
            print("\n[Sentiment Analysis - Single Sentence]")
            sentence = input("Enter a sentence to analyze sentiment: ").strip()
            label, pos, neg = sentiment_analysis(models, sentence)
            print(f"Result: {label}")
            print(f"Positive words count: {pos}")
            print(f"Negative words count: {neg}")
            pause_to_menu()

        elif choice == "10":
            print("\n[Word Cloud Data Generation - Bonus]")
            data = wordcloud_data(models)
            if not data:
                print("No words available.")
            else:
                n = ask_int("Show top N entries? (default 50, press Enter): ", allow_empty=True)
                top_n = 50 if (n is None or n <= 0) else n
                print("Word Cloud Data (word, normalized_frequency):")
                for w, nf in data[:top_n]:
                    print(f"  ({w}, {nf})")
            pause_to_menu()

        # ---------------- DS Creativity ----------------
        elif choice == "11":
            print("\n[Sentiment Summary for ALL Sentences - Queue]")
            if not store.sentences:
                print("No sentences found in the current text.")
            else:
                pos_s, neg_s, neu_s = sentiment_summary_all_sentences_queue(models, store)
                total_s = pos_s + neg_s + neu_s
                print(f"Total sentences: {total_s}")
                print(f"Positive sentences: {pos_s}")
                print(f"Negative sentences: {neg_s}")
                print(f"Neutral sentences:  {neu_s}")
            pause_to_menu()

        elif choice == "12":
            print("\n[Undo Last Modification - Stack]")
            if not session.undo():
                print("Nothing to undo.")
            else:
                store, models = session.store, session.models
                print("Undo applied successfully (restored previous text state).")
            pause_to_menu()

        else:
            print("Invalid choice. Please enter a valid menu number.")
            pause_to_menu()


if __name__ == "__main__":
    main()
