from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
from config.logger import logger


class TfidfVectorizerWrapper:
    """TF-IDF vectorizer for text analysis and similarity."""

    def __init__(
        self,
        max_features: int = 1000,
        min_df: int = 1,
        max_df: float = 0.95,
        ngram_range: Tuple[int, int] = (1, 2)
    ):
        """
        Initialize TF-IDF vectorizer.

        Args:
            max_features: Maximum number of features
            min_df: Minimum document frequency
            max_df: Maximum document frequency
            ngram_range: N-gram range for features
        """
        self.max_features = max_features
        self.min_df = min_df
        self.max_df = max_df
        self.ngram_range = ngram_range

        self.vectorizer = None
        self.tfidf_matrix = None
        self.feature_names = None
        self.documents = []

    def fit_transform(self, documents: List[str]) -> np.ndarray:
        """
        Fit vectorizer and transform documents.

        Args:
            documents: List of text documents

        Returns:
            TF-IDF matrix
        """
        try:
            self.documents = documents

            self.vectorizer = TfidfVectorizer(
                max_features=self.max_features,
                min_df=self.min_df,
                max_df=self.max_df,
                ngram_range=self.ngram_range,
                stop_words='english',
                lowercase=True,
                strip_accents='unicode'
            )

            self.tfidf_matrix = self.vectorizer.fit_transform(documents)
            self.feature_names = self.vectorizer.get_feature_names_out()

            logger.info(f"TF-IDF vectorizer fitted on {len(documents)} documents with {len(self.feature_names)} features")
            return self.tfidf_matrix.toarray()

        except Exception as e:
            logger.error(f"Error in fit_transform: {str(e)}")
            raise

    def transform(self, documents: List[str]) -> np.ndarray:
        """
        Transform new documents using fitted vectorizer.

        Args:
            documents: List of text documents

        Returns:
            TF-IDF matrix
        """
        if self.vectorizer is None:
            raise ValueError("Vectorizer not fitted. Call fit_transform first.")

        try:
            return self.vectorizer.transform(documents).toarray()
        except Exception as e:
            logger.error(f"Error in transform: {str(e)}")
            raise

    def get_similar_documents(
        self,
        query_document: str,
        top_k: int = 5,
        threshold: float = 0.1
    ) -> List[Dict[str, Any]]:
        """
        Find documents similar to query document.

        Args:
            query_document: Query document text
            top_k: Number of top similar documents to return
            threshold: Minimum similarity threshold

        Returns:
            List of similar documents with scores
        """
        if self.vectorizer is None or self.tfidf_matrix is None:
            raise ValueError("Vectorizer not fitted. Call fit_transform first.")

        try:
            # Transform query document
            query_vector = self.vectorizer.transform([query_document])

            # Calculate similarities
            similarities = cosine_similarity(query_vector, self.tfidf_matrix)[0]

            # Create results
            results = []
            for idx, score in enumerate(similarities):
                if score >= threshold:
                    results.append({
                        'document_index': idx,
                        'document_text': self.documents[idx][:200] + '...' if len(self.documents[idx]) > 200 else self.documents[idx],
                        'similarity_score': float(score),
                        'similarity_percentage': float(score * 100)
                    })

            # Sort by similarity score
            results.sort(key=lambda x: x['similarity_score'], reverse=True)

            return results[:top_k]

        except Exception as e:
            logger.error(f"Error finding similar documents: {str(e)}")
            return []

    def get_top_features(self, document_index: int, top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Get top TF-IDF features for a document.

        Args:
            document_index: Index of document
            top_n: Number of top features to return

        Returns:
            List of top features with scores
        """
        if self.tfidf_matrix is None:
            raise ValueError("Vectorizer not fitted. Call fit_transform first.")

        try:
            # Get TF-IDF scores for document
            doc_vector = self.tfidf_matrix[document_index].toarray()[0]

            # Get top features
            top_indices = np.argsort(doc_vector)[-top_n:][::-1]

            features = []
            for idx in top_indices:
                if doc_vector[idx] > 0:
                    features.append({
                        'feature': self.feature_names[idx],
                        'tfidf_score': float(doc_vector[idx])
                    })

            return features

        except Exception as e:
            logger.error(f"Error getting top features: {str(e)}")
            return []

    def get_feature_importance(self, feature_name: str) -> Dict[str, Any]:
        """
        Get importance statistics for a specific feature.

        Args:
            feature_name: Name of the feature

        Returns:
            Feature importance statistics
        """
        if self.vectorizer is None or self.tfidf_matrix is None:
            raise ValueError("Vectorizer not fitted. Call fit_transform first.")

        try:
            if feature_name not in self.feature_names:
                return {'error': 'Feature not found'}

            feature_idx = np.where(self.feature_names == feature_name)[0][0]
            feature_scores = self.tfidf_matrix[:, feature_idx].toarray().flatten()

            return {
                'feature': feature_name,
                'document_frequency': int(np.count_nonzero(feature_scores)),
                'max_score': float(np.max(feature_scores)),
                'avg_score': float(np.mean(feature_scores)),
                'documents_with_feature': int(np.sum(feature_scores > 0))
            }

        except Exception as e:
            logger.error(f"Error getting feature importance: {str(e)}")
            return {'error': str(e)}

    def cluster_documents(self, n_clusters: int = 5) -> Dict[str, Any]:
        """
        Cluster documents using TF-IDF features.

        Args:
            n_clusters: Number of clusters

        Returns:
            Clustering results
        """
        if self.tfidf_matrix is None:
            raise ValueError("Vectorizer not fitted. Call fit_transform first.")

        try:
            from sklearn.cluster import KMeans

            # Perform clustering
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            clusters = kmeans.fit_predict(self.tfidf_matrix)

            # Analyze clusters
            cluster_info = {}
            for i in range(n_clusters):
                cluster_docs = np.where(clusters == i)[0]
                cluster_info[f'cluster_{i}'] = {
                    'size': len(cluster_docs),
                    'document_indices': cluster_docs.tolist(),
                    'top_features': self._get_cluster_features(kmeans, i, top_n=5)
                }

            return {
                'n_clusters': n_clusters,
                'clusters': cluster_info,
                'inertia': float(kmeans.inertia_)
            }

        except Exception as e:
            logger.error(f"Error clustering documents: {str(e)}")
            return {'error': str(e)}

    def _get_cluster_features(self, kmeans: Any, cluster_id: int, top_n: int = 5) -> List[str]:
        """Get top features for a cluster."""
        try:
            # Get cluster center
            center = kmeans.cluster_centers_[cluster_id]

            # Get top feature indices
            top_indices = np.argsort(center)[-top_n:][::-1]

            return [self.feature_names[idx] for idx in top_indices if center[idx] > 0]

        except Exception as e:
            logger.error(f"Error getting cluster features: {str(e)}")
            return []

    def get_statistics(self) -> Dict[str, Any]:
        """Get TF-IDF vectorizer statistics."""
        if self.vectorizer is None:
            return {'status': 'not_fitted'}

        return {
            'status': 'fitted',
            'num_documents': len(self.documents),
            'num_features': len(self.feature_names),
            'max_features': self.max_features,
            'min_df': self.min_df,
            'max_df': self.max_df,
            'ngram_range': self.ngram_range,
            'sparsity': float(self.tfidf_matrix.nnz) / (self.tfidf_matrix.shape[0] * self.tfidf_matrix.shape[1])
        }


# Global instance
tfidf_vectorizer = TfidfVectorizerWrapper()