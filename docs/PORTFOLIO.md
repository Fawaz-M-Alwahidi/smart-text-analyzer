# Portfolio descriptions

## CV — English

**Smart Text Analyzer | Python, Data Structures**  
Built a standard-library Python CLI using a custom Trie, stack-based undo, deque
sentence processing, and bigram/trigram frequency maps; added a reproducible demo,
11 unit tests, and an Arabic data-structures study guide.

## السيرة الذاتية — العربية

طوّرت تطبيق Python طرفيًا لتحليل النصوص باستخدام Trie للاقتراح التلقائي، وStack
للتراجع، وQueue لمعالجة الجمل، وخرائط bigram/trigram للتنبؤ بالكلمة التالية؛ وأضفت
عرضًا قابلًا لإعادة التشغيل و11 اختبارًا ودليلًا عربيًا لدراسة هياكل البيانات.

## LinkedIn project description

Smart Text Analyzer connects data-structures theory to a working Python text-analysis
CLI. It combines a hand-built Trie, Counter-based statistics, sentence-aware
bigram/trigram prediction, and stack-based undo that restores text and rebuilds indexes.

I added a reproducible walkthrough, 11 unit tests, and an Arabic study guide covering
complexity, trade-offs, and exercises. The project uses only Python's standard
library; spelling and sentiment use simple, inspectable heuristics.

Repository: https://github.com/Fawaz-M-Alwahidi/smart-text-analyzer

## GitHub About suggestion

Python text-analysis CLI and data-structures study project: Trie autocomplete,
stack-based undo, sentence-aware n-grams, tests, and an Arabic learning guide.

Topics: `python`, `data-structures`, `trie`, `algorithms`, `text-analysis`, `cli`.

## Interview talking points

- Why does Trie need terminal markers as well as children?
- Why is full undo more expensive than stack pop?
- Why is clean_text alone insufficient as a history snapshot?
- Why use tuple keys for trigram and fallback for unseen contexts?
- Discuss snapshot memory, the 2,000-candidate limit, and naive search.
- Explain why lexicon sentiment is not a trained ML model.

## README structure used

Value proposition → quick start → actual demo → feature/structure mapping →
architecture → complexity → file map → validation → limitations → roadmap → author.

Use these descriptions alongside the updated code. Local tests passed; the included
GitHub Actions configuration needs a remote run before claiming CI passed.
