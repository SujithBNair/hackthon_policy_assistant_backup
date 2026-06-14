from sentence_transformers import util

from services.embedding_service import (
    create_embeddings
)

def similarity(
    text1,
    text2
):

    emb = create_embeddings(
        [text1, text2]
    )

    score = util.cos_sim(
        emb[0],
        emb[1]
    )

    return float(score)