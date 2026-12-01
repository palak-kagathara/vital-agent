import os
import json
from typing import List, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class LocalGuidelineVectorStore:
    def __init__(self, guidelines_path: str = None):
        if not guidelines_path:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            guidelines_path = os.path.join(base_dir, "guidelines.json")
            
        self.guidelines_path = guidelines_path
        self.documents: List[Dict[str, Any]] = []
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.doc_vectors = None
        self._load_and_index()
        
    def _load_and_index(self):
        if not os.path.exists(self.guidelines_path):
            return
            
        with open(self.guidelines_path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)
            
        corpus = [
            f"{doc['title']} {doc['category']} {' '.join(doc.get('keywords', []))} {doc['content']}"
            for doc in self.documents
        ]
        
        if corpus:
            self.doc_vectors = self.vectorizer.fit_transform(corpus)
            
    def search(self, query: str, top_k: int = 2) -> List[Dict[str, Any]]:
        """
        Retrieves the top_k most relevant evidence-based guidelines for a user query or topic.
        100% Free, runs on local CPU in <2ms.
        """
        if not self.documents or self.doc_vectors is None:
            return []
            
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.doc_vectors)[0]
        
        ranked_indices = similarities.argsort()[::-1][:top_k]
        results = []
        for idx in ranked_indices:
            score = float(similarities[idx])
            if score > 0.05:  # Relevance threshold
                doc = self.documents[idx].copy()
                doc["similarity_score"] = round(score, 3)
                results.append(doc)
                
        return results

# Singleton vector store instance
guideline_store = LocalGuidelineVectorStore()
