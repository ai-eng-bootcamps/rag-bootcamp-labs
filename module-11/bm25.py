# bm25.py - BM25 keyword scoring, from scratch. This is (a compact version of)
# the ranking algorithm inside Lucene, Elasticsearch, and OpenSearch.
import math
import re


def tokenize(text):
    """Lowercase and split into alphanumeric word tokens (no stemming)."""
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25:
    """Score documents against a query by weighted keyword overlap."""

    def __init__(self, texts, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        docs = [tokenize(t) for t in texts]
        self.doc_len = [len(d) for d in docs]
        self.avg_len = sum(self.doc_len) / len(docs)
        self.tf = []                    # per document: term -> occurrence count
        df = {}                         # term -> how many documents contain it
        for doc in docs:
            counts = {}
            for term in doc:
                counts[term] = counts.get(term, 0) + 1
            self.tf.append(counts)
            for term in counts:
                df[term] = df.get(term, 0) + 1
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query):
        """BM25 score of the query against every document (higher = better)."""
        out = []
        for counts, dl in zip(self.tf, self.doc_len):
            score = 0.0
            for term in tokenize(query):
                if term not in counts:
                    continue            # a missing term contributes exactly 0
                f = counts[term]
                sat = f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avg_len))
                score += self.idf[term] * sat
            out.append(score)
        return out
