from services.embedding_service import create_embeddings


def build_vector_data(
    clauses,
    policy_name
):

    texts = []

    metadata = []

    for clause in clauses:

        texts.append(
            clause["text"]
        )

        metadata.append(
            {
                "policy": policy_name,
                "page": clause["page"],
                "text": clause["text"]
            }
        )

    embeddings = create_embeddings(
        texts
    )

    return embeddings, metadata


def search_clauses(
    store,
    question
):

    query_embedding = create_embeddings(
        [question]
    )[0]

    return store.search(
        query_embedding,
        k=5
    )