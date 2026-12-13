# Smart Text Analyzer

**Learn data structures through a working Python text-analysis CLI.**

Count and search words, edit text with undo, complete prefixes with a custom Trie,
and predict the next word using bigram/trigram frequency maps. Each feature connects
an inspectable algorithm to a practical text-processing task.

Standard library only · Interactive CLI · Reproducible demo · Unit tests

[Arabic study guide](docs/DATA_STRUCTURES_AR.md) · [Visual walkthrough](docs/DEMO.md) · [Portfolio copy](docs/PORTFOLIO.md)

## Quick start

Use Python 3.10 or newer. No external packages or API keys are required.

```bash
git clone https://github.com/Fawaz-M-Alwahidi/smart-text-analyzer.git
cd smart-text-analyzer
python SmartTextAnalyzer.py
```

Choose `f` and enter `examples/sample.txt`, or choose `d`, paste text, then type
`$$END_TEXT$$` on a separate line. Options `1`–`12` access features; `0` exits.
On Windows, `py` can replace `python`.

```bash
python demo.py
python -m unittest discover -s tests -v
```

## See it work

Input: `I love data structures. I love data science. Data structures are great. Bad bugs are annoying.`

Selected actual output from `python demo.py`:

```text
Counter | words=16, unique=10, top=[('data', 3), ('i', 2), ('love', 2)]
Search | love data: [(1, 2), (2, 2)]
Trie | prefix da: ['data']
Bigram | data: [('structures', 2), ('science', 1)]
Trigram | i love: [('data', 2)]
Fallback | unseen data: [('structures', 2), ('science', 1)]
Queue | positive, negative, neutral: (3, 1, 0)
Stack | replace data -> algorithms: 3
Sentence count after edit: 4
Stack | undo: True
Original text restored: True
Indexes restored: ['data']
```

Search coordinates are **1-based (sentence, word position)** in normalized sentences.
Prediction values are observed counts, not confidence scores.

For example, searching `go go` in `Go go go. GO home!` returns `(1, 1)` and
`(1, 2)`: overlapping matches are included, and matching is case-insensitive.
Searching `go go home` returns no matches because phrases cannot cross sentence
boundaries. This behavior is covered by `test_search_positions_and_overlaps`.

## Features and data structures

| Feature | Implementation | Concept |
| --- | --- | --- |
| Word/character statistics | `Counter` | Hash-based frequency aggregation |
| Word/phrase search | Lists and sliding slices | Sequential search and overlapping matches |
| Replacement and undo | `AnalyzerSession`, list stack | LIFO snapshots, consistent derived indexes |
| Autocomplete | Custom `Trie` and `TrieNode` | Prefix sharing, terminal markers, DFS |
| Next-word prediction | `defaultdict(Counter)` | String/tuple keys and context counts |
| Spelling suggestions | Set and one-edit candidates | Membership testing and deduplication |
| Sentence sentiment summary | `deque` | FIFO traversal using `popleft()` |
| Word-cloud data | Normalized, sorted counts | Frequency scaling |

The Trie is hand-built; stack, queue, maps, and sets use Python's built-in or
standard-library implementations.

## Architecture

```mermaid
flowchart TD
    A[Typed text or UTF-8 file] --> B[preprocess_text]
    B --> C[TextStore: raw text, words, sentences]
    C --> D[Counter and vocabulary set]
    C --> E[Trie]
    C --> F[Bigram and trigram maps]
    C --> G[Sentence queue]
    C --> H[Search and statistics]
    I[Confirmed replacement] --> J[Push previous TextStore]
    J --> K[Build edited store and indexes]
    L[Undo] --> M[Pop previous TextStore and rebuild indexes]
```

`AnalyzerSession` owns the text, models, and undo history. Edits keep sentence
boundaries as newlines in normalized text. Undo restores the complete previous
store, including original input when returning to the starting state. N-grams are
trained within each sentence; missing trigram contexts fall back to bigrams.

## Complexity

Let N = token count, C = text characters, V = unique words, L = word length,
P = prefix length, Q = query tokens, and S = sentence count. Hash-table costs are
expected costs; string hashing/comparison adds length-dependent work.

| Operation | Time | Space / trade-off |
| --- | --- | --- |
| Word counts | O(N) expected | O(V) |
| Phrase search | O(NQ) token comparisons | O(Q + matches) |
| Trie insertion | O(L) expected | Up to O(L) new nodes |
| Prefix traversal | O(P) expected | Collection/ranking adds work |
| N-gram construction | O(N) expected | O(N) observed transitions worst case |
| Stack push/pop | O(1) amortized / O(1) | Retains previous stores |
| Full undo | O(C) expected rebuild | Not just a stack pop |
| Queue drain | O(S) queue operations | O(S) references; sentiment adds O(N) scan |
| Word-cloud data | O(V log V) | O(V) output |

Autocomplete additionally traverses a subtree, sorts child keys, constructs strings,
and ranks up to 2,000 candidates. It is not O(P) end-to-end. See the study guide for
more detailed assumptions and exercises.

## Repository map

```text
SmartTextAnalyzer.py        Algorithms, session state, interactive menu
demo.py                     Reproducible tour of the real implementation
examples/sample.txt         Shared demo input
tests/test_analyzer.py       Regression and behavior tests
docs/DATA_STRUCTURES_AR.md   Arabic learning path and exercises
docs/DEMO.md                 Walkthrough and diagrams
docs/PORTFOLIO.md            CV, LinkedIn, interview notes
.github/workflows/tests.yml  Python 3.10–3.12 CI configuration
```

## Validation

Tests cover empty text, overlapping search, Trie terminals and ranking, sentence-local
n-grams, fallback, multilevel undo, restored indexes, no-op edits, spelling, negation,
queue summaries, and word-cloud normalization. The included GitHub Actions workflow
runs tests and the demo after push; configuration alone does not mean remote CI passed.

## Limitations

- This is an educational project, not a trained language model.
- Preprocessing lowercases text and replaces ASCII punctuation with spaces. Sentence
  splitting uses `.`, `!`, `?`, and newlines; abbreviations and Arabic punctuation
  require more sophisticated handling.
- Sentiment uses small English lexicons and immediate `not` negation. It cannot
  reliably interpret sarcasm, complex negation, or other languages.
- Spelling considers one edit and words already in the document; insertion and
  substitution use the English alphabet.
- Autocomplete ranks the first 2,000 lexicographic matches; larger matching
  vocabularies can hide frequent words. Recursive DFS also has a recursion limit.
- Edits use normalized text, so edited text loses original case and punctuation.
  Undo restores the previous store. In-memory history is unbounded.
- Word-cloud output is data, not an image. There is no persistence/export UI.
- File loading ignores invalid UTF-8 bytes; use valid UTF-8 files.

## Learning roadmap

Future exercises: redo with a second stack, iterative Trie DFS, KMP search, and
bounded-heap ranking. These are exercises, not implemented features.

## Author

[Fawaz Mohammed Alwahidi](https://github.com/Fawaz-M-Alwahidi)
