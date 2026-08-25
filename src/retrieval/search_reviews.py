from pathlib import Path

from whoosh import index
from whoosh.qparser import MultifieldParser

from graph_enricher import GraphEnricher


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INDEX_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "phase3"
    / "whoosh_index"
)

GRAPH_DIR = (
    PROJECT_ROOT
    / "data"
    / "phase2a"
    / "phase2a_metadata_graph"
)


# ============================================================
# OPEN BM25 INDEX
# ============================================================

if not index.exists_in(INDEX_DIR):
    raise RuntimeError(
        f"Whoosh index not found at:\n{INDEX_DIR}\n"
        "Run index_reviews.py first."
    )

ix = index.open_dir(INDEX_DIR)


# ============================================================
# INITIALIZE GRAPH ENRICHER
# ============================================================

enricher = GraphEnricher(GRAPH_DIR)


# ============================================================
# SEARCH FUNCTION
# ============================================================

def search_reviews(query_text, top_k=10):

    with ix.searcher() as searcher:

        parser = MultifieldParser(
            ["text"],
            schema=ix.schema
        )

        query = parser.parse(query_text)

        results = searcher.search(
            query,
            limit=top_k
        )

        print("\n" + "=" * 70)
        print(f"QUERY: {query_text}")
        print("=" * 70)

        print(f"Results found: {len(results)}")

        for rank, result in enumerate(results, start=1):

            asin = result["asin"]

            # ------------------------------------------------
            # BM25 result
            # ------------------------------------------------

            print("\n" + "-" * 70)
            print(f"Rank: {rank}")
            print(f"BM25 score: {result.score:.4f}")
            print(f"Review ID: {result['review_id']}")
            print(f"ASIN: {asin}")
            print(f"Rating: {result['rating']}")
            print(f"Review: {result['text'][:500]}")

            # ------------------------------------------------
            # Graph enrichment
            # ------------------------------------------------

            graph_context = enricher.enrich(asin)

            print("\nGRAPH CONTEXT")
            print(f"Product: {graph_context['title']}")
            print(f"Price: {graph_context['price']}")
            print(
                f"Main category: "
                f"{graph_context['main_category']}"
            )

            print(
                f"Brands: "
                f"{graph_context['brands']}"
            )

            print(
                f"Categories: "
                f"{graph_context['categories']}"
            )

            print(
                f"Features: "
                f"{graph_context['features'][:5]}"
            )


# ============================================================
# INTERACTIVE SEARCH
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("BUY WIZE — BM25 + KNOWLEDGE GRAPH SEARCH")
    print("=" * 70)

    while True:

        query = input(
            "\nEnter search query (or 'exit'): "
        ).strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        search_reviews(
            query,
            top_k=5
        )