# Phase 0 Summary — BuyWize Data Foundation

## Phase 0A — Linked corpus extraction

A product-centred Amazon Cell Phones corpus was created for 1,000 matched
products.

Outputs:
- 1,000 metadata records
- 8,193 linked Q&A rows
- 26,013 linked review rows
- stable `qa_id` and `review_id` identifiers

## Phase 0B — Corpus profiling and task design

Products were split before evaluation design:
- development subset: 800 products
- held-out subset: 200 products

The development subset was used for corpus profiling, candidate issue taxonomy
exploration, and question-intent analysis.

A held-out frozen evaluation set was created before retrieval experiments:
- 10 direct-fact queries
- 10 review-evidence queries
- 10 relational queries
- 6 abstention/conflict queries

Issue/feature graph enrichment remains deferred until categories meet the
pre-defined per-label precision threshold of 0.75.

## Phase 0C — Level 1 direct graph

A direct graph was built from development products only.

Node counts:
- Product: 800
- Category: 36
- Brand: 360
- Metadata: 800
- Review: 21,014
- Question: 6,612
- Answer: 6,612

Total:
- Nodes: 36,234
- Edges: 36,638

Validation:
- held-out leakage check passed
- review/question/answer parent-link checks passed
- deterministic IDs used for reproducibility
- related-product references stored only as directional candidates, not graph edges

## Next phase

Phase 1 will establish a classical TF-IDF and cosine-similarity retrieval
baseline against the frozen held-out evaluation set.