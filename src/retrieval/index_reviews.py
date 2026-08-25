from pathlib import Path
import pandas as pd

from whoosh import index
from whoosh.fields import Schema, TEXT, ID, NUMERIC
from whoosh.analysis import StemmingAnalyzer


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CORPUS_PATH = (
    PROJECT_ROOT
    / "data"
    / "phase0"
    / "phase0_linked_corpus"
    / "linked_reviews.csv"
)

INDEX_DIR = PROJECT_ROOT / "outputs" / "phase3" / "whoosh_index"


# ============================================================
# LOAD CORPUS
# ============================================================

print("=" * 70)
print("BUY WIZE — PHASE 3A: BUILDING BM25 INDEX")
print("=" * 70)

print("\nLoading:", CORPUS_PATH)

df = pd.read_csv(CORPUS_PATH)

print("Reviews loaded:", len(df))
print("Columns:", df.columns.tolist())


# ============================================================
# BASIC CLEANING
# ============================================================

df["reviewText"] = df["reviewText"].fillna("").astype(str)
df["summary"] = df["summary"].fillna("").astype(str)
df["review_id"] = df["review_id"].fillna("").astype(str)
df["Asin"] = df["Asin"].fillna("").astype(str)

# Combine title/summary + review body.
df["search_text"] = (
    df["summary"] + " " + df["reviewText"]
).str.strip()

# Remove documents with no searchable text.
df = df[df["search_text"].str.len() > 0].copy()

print("Documents with searchable text:", len(df))


# ============================================================
# CREATE INDEX DIRECTORY
# ============================================================

INDEX_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# WHOOSH SCHEMA
# ============================================================

schema = Schema(
    review_id=ID(stored=True, unique=True),
    asin=ID(stored=True),
    text=TEXT(
        analyzer=StemmingAnalyzer(),
        stored=True
    ),
    rating=NUMERIC(
        stored=True,
        decimal_places=1
    )
)


# ============================================================
# CREATE INDEX
# ============================================================

if index.exists_in(INDEX_DIR):
    print("\nExisting index found.")
    print("Opening existing index...")
    ix = index.open_dir(INDEX_DIR)

else:
    print("\nCreating new Whoosh index...")
    ix = index.create_in(INDEX_DIR, schema)


# ============================================================
# WRITE DOCUMENTS
# ============================================================

writer = ix.writer()

for _, row in df.iterrows():

    rating = row["overall"]

    if pd.isna(rating):
        rating = 0.0

    writer.update_document(
        review_id=row["review_id"],
        asin=row["Asin"],
        text=row["search_text"],
        rating=float(rating)
    )

writer.commit()


# ============================================================
# FINAL CHECK
# ============================================================

with ix.searcher() as searcher:
    print("\nIndexed documents:", searcher.doc_count())

print("\n" + "=" * 70)
print("BM25 INDEX BUILD COMPLETE")
print("=" * 70)