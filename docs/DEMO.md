# Demo and visual walkthrough

Run `python demo.py`. It reads `examples/sample.txt` and calls the real application
functions, including replacement and undo. [Full captured output](demo-output.txt).

## 90-second presentation

| Time | Show | Explain |
| --- | --- | --- |
| 0–15s | Sample: 16 words, 10 unique | Counter aggregates token frequencies |
| 15–30s | `da`, `data`, `i love` | Trie prefixes versus contextual prediction |
| 30–45s | `unseen data` | Missing trigram falls back to bigram |
| 45–65s | Replace data with algorithms, undo | LIFO state and rebuilt indexes |
| 65–80s | Four sentences remain | Boundaries are part of application state |
| 80–90s | Passing tests | Correctness evidence and one known limitation |

## Interactive reproduction

1. Run `python SmartTextAnalyzer.py`, choose `f`, enter `examples/sample.txt`.
2. Option `1`, display mode `2`, top `3`: view frequencies.
3. Option `6`, prefix `da`, default suggestion count.
4. Option `7`, context `i love`, default prediction count.
5. Option `4`, old `data`, new `algorithms`, confirm `y`.
6. Option `11`: four sentences, three positive and one negative.
7. Option `12`: undo; option `6` with `da` returns `data` again.
8. Option `0`: exit. Press Enter at each return-to-menu prompt.

## State illustration

```mermaid
stateDiagram-v2
    [*] --> Original
    Original --> Edited: replace / push original
    Edited --> Original: undo / pop and rebuild
    Original: 4 sentences, Trie contains data
    Edited: 4 sentences, Trie contains algorithms
```

## Prediction illustration

```mermaid
flowchart LR
    A[bigram key: data] --> B[structures: 2]
    A --> C[science: 1]
    D[trigram key: i, love] --> E[data: 2]
```

## Screenshot / recording plan

Capture real terminal output in three views: demo statistics and predictions;
replacement/undo with sentence count; passing tests. Use readable text and crop
private paths. The diagrams above are ready-to-render illustrations, not screenshots
of a graphical application. An optional 30–45 second terminal recording can follow
the same sequence.

Captions: “Counter, Trie, and n-gram maps on one input”; “Undo restores text and
derived indexes”; “Regression tests cover boundaries and state consistency”.
