import faiss
import numpy as np

class FaissStore:

    def __init__(self, dimension):

        self.index = faiss.IndexFlatIP(
            dimension
        )

        self.metadata = []

    def add(
        self,
        embeddings,
        metadata
    ):

        vectors = np.array(
            embeddings,
            dtype="float32"
        )

        self.index.add(vectors)

        self.metadata.extend(
            metadata
        )

    def search(
        self,
        embedding,
        k=5
    ):

        embedding = np.array(
            [embedding],
            dtype="float32"
        )

        scores, indexes = self.index.search(
            embedding,
            k
        )

        results = []

        for idx in indexes[0]:

            if idx < len(self.metadata):

                results.append(
                    self.metadata[idx]
                )

        return results