from pathlib import Path
import ast
import pandas as pd


class GraphEnricher:

    def __init__(self, graph_dir):

        graph_dir = Path(graph_dir)

        # ----------------------------------------------------
        # Load Phase 2A graph data
        # ----------------------------------------------------

        self.products = pd.read_csv(
            graph_dir / "nodes_products.csv"
        )

        self.brands = pd.read_csv(
            graph_dir / "nodes_brands.csv"
        )

        self.categories = pd.read_csv(
            graph_dir / "nodes_categories.csv"
        )

        self.features = pd.read_csv(
            graph_dir / "nodes_features.csv"
        )

        self.edges = pd.read_csv(
            graph_dir / "edges_metadata.csv"
        )

        # ----------------------------------------------------
        # Build node -> human-readable name lookups
        # ----------------------------------------------------

        self.brand_lookup = dict(
            zip(
                self.brands["node_id"],
                self.brands["brand_name"]
            )
        )

        self.category_lookup = dict(
            zip(
                self.categories["node_id"],
                self.categories["category_name"]
            )
        )

        self.feature_lookup = dict(
            zip(
                self.features["node_id"],
                self.features["feature_name"]
            )
        )

        print("=" * 70)
        print("GRAPH ENRICHER INITIALIZED")
        print("=" * 70)
        print("Products:", len(self.products))
        print("Brands:", len(self.brands))
        print("Categories:", len(self.categories))
        print("Features:", len(self.features))
        print("Edges:", len(self.edges))

    # --------------------------------------------------------
    # Clean malformed single text node
    # --------------------------------------------------------

    def _clean_text(self, value):

        if pd.isna(value):
            return ""

        value = str(value).strip()

        # Remove stray list boundaries.
        # These occur in a few Phase 2A feature nodes:
        #
        # ['New black ballistic fabric
        # Fits most cell phones']
        #
        # They are artifacts in the stored node value.

        while value.startswith("["):
            value = value[1:].strip()

        while value.endswith("]"):
            value = value[:-1].strip()

        # Remove surrounding single/double quotes.
        while (
            len(value) >= 2
            and value[0] == value[-1]
            and value[0] in ("'", '"')
        ):
            value = value[1:-1].strip()

        # Handle the case where only one side has a quote.
        if value.startswith("'"):
            value = value[1:].strip()

        if value.endswith("'"):
            value = value[:-1].strip()

        if value.startswith('"'):
            value = value[1:].strip()

        if value.endswith('"'):
            value = value[:-1].strip()

        return value

    # --------------------------------------------------------
    # Parse serialized category lists
    # --------------------------------------------------------

    def _parse_categories(self, value):

        if pd.isna(value):
            return []

        value = str(value).strip()

        # Categories may be stored as:
        #
        # ['Cell Phones & Accessories',
        #  'Cases, Holsters & Sleeves',
        #  'Holsters']

        if value.startswith("[") and value.endswith("]"):

            try:

                parsed = ast.literal_eval(value)

                if isinstance(parsed, list):

                    categories = []

                    for item in parsed:

                        cleaned = self._clean_text(item)

                        if cleaned:
                            categories.append(cleaned)

                    return categories

            except (ValueError, SyntaxError):
                pass

        cleaned = self._clean_text(value)

        return [cleaned] if cleaned else []

    # --------------------------------------------------------
    # Enrich one product using ASIN
    # --------------------------------------------------------

    def enrich(self, asin):

        asin = str(asin)

        # ----------------------------------------------------
        # Get all edges for this product
        # ----------------------------------------------------

        product_edges = self.edges[
            self.edges["source_asin"] == asin
        ]

        # ----------------------------------------------------
        # Brand
        # ----------------------------------------------------

        brand_edges = product_edges[
            product_edges["relation_type"] == "has_brand"
        ]

        brands = []

        for target_id in brand_edges["target_id"]:

            raw_brand = self.brand_lookup.get(
                target_id,
                target_id
            )

            cleaned = self._clean_text(raw_brand)

            if cleaned:
                brands.append(cleaned)

        brands = list(dict.fromkeys(brands))

        # ----------------------------------------------------
        # Category
        # ----------------------------------------------------

        category_edges = product_edges[
            product_edges["relation_type"] == "belongs_to"
        ]

        categories = []

        for target_id in category_edges["target_id"]:

            raw_category = self.category_lookup.get(
                target_id,
                target_id
            )

            categories.extend(
                self._parse_categories(raw_category)
            )

        categories = list(dict.fromkeys(categories))

        # ----------------------------------------------------
        # Features
        # ----------------------------------------------------

        feature_edges = product_edges[
            product_edges["relation_type"] == "has_feature"
        ]

        features = []

        for target_id in feature_edges["target_id"]:

            raw_feature = self.feature_lookup.get(
                target_id,
                target_id
            )

            cleaned = self._clean_text(raw_feature)

            if cleaned:
                features.append(cleaned)

        features = list(dict.fromkeys(features))

        # ----------------------------------------------------
        # Product information
        # ----------------------------------------------------

        product_rows = self.products[
            self.products["Asin"] == asin
        ]

        if len(product_rows) > 0:

            product = product_rows.iloc[0]

            title = product["title"]
            price = product["price"]
            main_category = product["main_cat"]

        else:

            title = "Unknown"
            price = None
            main_category = "Unknown"

        # ----------------------------------------------------
        # Final enriched context
        # ----------------------------------------------------

        return {
            "asin": asin,
            "title": title,
            "price": price,
            "main_category": main_category,
            "brands": brands,
            "categories": categories,
            "features": features
        }


# ============================================================
# QUICK TEST
# ============================================================

if __name__ == "__main__":

    PROJECT_ROOT = Path(__file__).resolve().parents[2]

    GRAPH_DIR = (
        PROJECT_ROOT
        / "data"
        / "phase2a"
        / "phase2a_metadata_graph"
    )

    enricher = GraphEnricher(GRAPH_DIR)

    test_asin = "B000040OEL"

    result = enricher.enrich(test_asin)

    print("\n" + "=" * 70)
    print("GRAPH ENRICHMENT TEST")
    print("=" * 70)

    print("ASIN:", result["asin"])
    print("Title:", result["title"])
    print("Price:", result["price"])
    print("Main category:", result["main_category"])
    print("Brands:", result["brands"])
    print("Categories:", result["categories"])
    print("Features:", result["features"][:10])