"""Reproducible tour: run `python demo.py` from the repository root."""
from pathlib import Path
from SmartTextAnalyzer import (
    AnalyzerSession, autocomplete, next_word_prediction, search_occurrences,
    sentiment_summary_all_sentences_queue, spell_suggestions, word_stats,
    wordcloud_data,
)


def main():
    text = (Path(__file__).parent / 'examples/sample.txt').read_text(encoding='utf-8')
    session = AnalyzerSession(text)
    print('SMART TEXT ANALYZER | Data Structures Tour')
    print('Input:', text.strip())
    total, unique, counts = word_stats(session.store)
    print(f'Counter | words={total}, unique={unique}, top={counts.most_common(3)}')
    print('Search | love data:', search_occurrences(session.store, 'love data'))
    print('Trie | prefix da:', autocomplete(session.models, 'da'))
    print('Bigram | data:', next_word_prediction(session.models, 'data'))
    print('Trigram | i love:', next_word_prediction(session.models, 'i love'))
    print('Fallback | unseen data:', next_word_prediction(session.models, 'unseen data'))
    print('Set | correction for dat:', spell_suggestions(session.models, 'dat'))
    print('Queue | positive, negative, neutral:',
          sentiment_summary_all_sentences_queue(session.models, session.store))
    print('Word cloud | top 3:', wordcloud_data(session.models)[:3])
    print('Stack | replace data -> algorithms:', session.replace('data', 'algorithms'))
    print('After edit:', session.store.clean_text)
    print('Sentence count after edit:', len(session.store.sentences))
    print('Stack | undo:', session.undo())
    print('Original text restored:', session.store.raw_text == text)
    print('Indexes restored:', autocomplete(session.models, 'da'))


if __name__ == '__main__':
    main()
