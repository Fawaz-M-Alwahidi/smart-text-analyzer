import unittest
from SmartTextAnalyzer import (
    AnalyzerSession, Trie, autocomplete, build_models, next_word_prediction,
    preprocess_text, search_occurrences, sentiment_analysis,
    sentiment_summary_all_sentences_queue, spell_suggestions, word_stats,
    wordcloud_data,
)


class AnalyzerTests(unittest.TestCase):
    def test_empty_text(self):
        session = AnalyzerSession('')
        self.assertEqual(word_stats(session.store)[:2], (0, 0))
        self.assertEqual(wordcloud_data(session.models), [])
        self.assertFalse(session.undo())
        self.assertEqual(session.replace('a', 'b'), 0)

    def test_search_positions_and_overlaps(self):
        store = preprocess_text('Go go go. GO home!')
        self.assertEqual(search_occurrences(store, 'go go'), [(1, 1), (1, 2)])
        self.assertEqual(search_occurrences(store, 'go home'), [(2, 1)])
        self.assertEqual(search_occurrences(store, 'go go home'), [])

    def test_trie_terminal_and_limit(self):
        trie = Trie()
        for word in ['car', 'cart', 'cat', 'car']:
            trie.insert(word)
        self.assertEqual(trie.starts_with('car'), ['car', 'cart'])
        self.assertEqual(trie.starts_with('ca', 1), ['car'])
        self.assertEqual(trie.starts_with('z'), [])

    def test_autocomplete_frequency_and_ties(self):
        models = build_models(preprocess_text('cat car cart cat'))
        self.assertEqual(autocomplete(models, 'CA'), ['cat', 'car', 'cart'])

    def test_sentence_boundaries_do_not_train_ngrams(self):
        models = build_models(preprocess_text('a b. c d.'))
        self.assertEqual(next_word_prediction(models, 'b'), [])
        self.assertNotIn(('a', 'b'), models['trigrams'])
        self.assertEqual(next_word_prediction(models, 'c'), [('d', 1)])

    def test_trigram_preference_and_bigram_fallback(self):
        models = build_models(preprocess_text('we like tea. they like coffee. they like coffee.'))
        self.assertEqual(next_word_prediction(models, 'we like'), [('tea', 1)])
        self.assertEqual(next_word_prediction(models, 'unknown like'), [('coffee', 2), ('tea', 1)])

    def test_multilevel_undo_restores_sentences_and_indexes(self):
        raw = 'Data is good! Data matters.'
        session = AnalyzerSession(raw)
        self.assertEqual(session.replace('data', 'code'), 2)
        self.assertEqual(len(session.store.sentences), 2)
        self.assertEqual(search_occurrences(session.store, 'code'), [(1, 1), (2, 1)])
        self.assertEqual(autocomplete(session.models, 'da'), [])
        self.assertEqual(session.replace('code', 'logic'), 2)
        self.assertTrue(session.undo())
        self.assertEqual(autocomplete(session.models, 'co'), ['code'])
        self.assertTrue(session.undo())
        self.assertEqual(session.store.raw_text, raw)
        self.assertEqual(autocomplete(session.models, 'da'), ['data'])
        self.assertFalse(session.undo())

    def test_noop_does_not_push_history(self):
        session = AnalyzerSession('cat scatter. Cat!')
        self.assertEqual(session.replace('cat', 'cat'), 0)
        self.assertEqual(session.replace('absent', 'dog'), 0)
        self.assertEqual(session.undo_stack, [])
        self.assertEqual(session.replace('cat', 'dog'), 2)
        self.assertIn('scatter', session.store.words)

    def test_spell_suggestion_from_document_vocabulary(self):
        models = build_models(preprocess_text('data data date'))
        self.assertEqual(spell_suggestions(models, 'dat'), [('data', 2), ('date', 1)])

    def test_negation_and_queue(self):
        session = AnalyzerSession('Good. Not good. Plain text.')
        self.assertEqual(sentiment_analysis(session.models, 'not bad'), ('positive', 1, 0))
        self.assertEqual(sentiment_summary_all_sentences_queue(session.models, session.store), (1, 1, 1))

    def test_wordcloud_normalization(self):
        models = build_models(preprocess_text('cat cat dog'))
        self.assertEqual(wordcloud_data(models), [('cat', 1.0), ('dog', 0.5)])


if __name__ == '__main__':
    unittest.main()
