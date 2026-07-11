"""
Main ETL pipeline for the Airbnb Market Intelligence project.

Pipeline stages:
1. Load configuration
2. Ingest raw datasets
3. Clean datasets
4. Validate data quality
5. Remove orphan records
6. Create analytical summaries
7. Create listing master table
8. Save processed Parquet files
9. Load permanent tables into DuckDB
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from clean import (
    clean_calendar,
    clean_listings,
    clean_neighbourhoods,
    clean_reviews,
)
from database import create_connection
from ingest import ingest_all, load_config
from transform import (
    create_calendar_summary,
    create_listing_master,
    create_neighbourhood_summary,
    create_review_summary,
)
from validate import run_all_validations


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


def save_parquet(
    dataframe: pd.DataFrame,
    output_path: Path,
) -> None:
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataframe.to_parquet(
        output_path,
        index=False,
    )


def load_table_to_duckdb(
    connection,
    table_name: str,
    dataframe: pd.DataFrame,
) -> None:
    temporary_name = f"{table_name}_df"

    connection.register(
        temporary_name,
        dataframe,
    )

    connection.execute(
        f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT *
        FROM {temporary_name}
        """
    )

    connection.unregister(temporary_name)


def main() -> None:
    configure_logging()
    logger = logging.getLogger(__name__)

    project_root = Path(__file__).resolve().parent.parent

    config_path = project_root / "config" / "config.yaml"

    logger.info("Starting Airbnb ETL pipeline")

    config = load_config(str(config_path))

    raw_path = Path(config["paths"]["raw_data"])

    if not raw_path.is_absolute():
        config["paths"]["raw_data"] = str(
            project_root / raw_path
        )

    raw = ingest_all(config)

    logger.info("Cleaning raw datasets")

    listings_clean = clean_listings(
        raw["listings"]
    )

    calendar_clean = clean_calendar(
        raw["calendar"]
    )

    reviews_clean = clean_reviews(
        raw["reviews"]
    )

    neighbourhoods_clean = clean_neighbourhoods(
        raw["neighbourhoods"]
    )

    logger.info("Running data validation")

    validation_report_before_filtering = (
        run_all_validations(
            listings=listings_clean,
            calendar=calendar_clean,
            reviews=reviews_clean,
            neighbourhoods=neighbourhoods_clean,
        )
    )

    valid_listing_ids = set(
        listings_clean["id"].dropna()
    )

    calendar_fact = calendar_clean[
        calendar_clean["listing_id"].isin(
            valid_listing_ids
        )
    ].copy()

    reviews_fact = reviews_clean[
        reviews_clean["listing_id"].isin(
            valid_listing_ids
        )
    ].copy()

    logger.info(
        "Removed %s orphan calendar rows",
        len(calendar_clean) - len(calendar_fact),
    )

    logger.info(
        "Removed %s orphan review rows",
        len(reviews_clean) - len(reviews_fact),
    )

    validation_report_after_filtering = (
        run_all_validations(
            listings=listings_clean,
            calendar=calendar_fact,
            reviews=reviews_fact,
            neighbourhoods=neighbourhoods_clean,
        )
    )

    logger.info("Creating analytical summaries")

    calendar_summary = create_calendar_summary(
        calendar_fact
    )

    review_summary = create_review_summary(
        reviews_fact
    )

    neighbourhood_summary = (
        create_neighbourhood_summary(
            listings_clean
        )
    )

    listing_master = create_listing_master(
        listings=listings_clean,
        calendar_summary=calendar_summary,
        review_summary=review_summary,
        neighbourhood_summary=neighbourhood_summary,
    )

    if {
        "price",
        "unavailable_days",
    }.issubset(listing_master.columns):
        listing_master[
            "estimated_revenue_proxy"
        ] = (
            listing_master["price"]
            * listing_master["unavailable_days"]
        ).round(2)

    processed_dir = (
        project_root
        / "data"
        / "processed"
    )

    output_dir = (
        project_root
        / "data"
        / "outputs"
    )

    logger.info("Saving processed Parquet files")

    save_parquet(
        listings_clean,
        processed_dir / "listings_clean.parquet",
    )

    save_parquet(
        calendar_fact,
        processed_dir / "calendar_fact.parquet",
    )

    save_parquet(
        reviews_fact,
        processed_dir / "reviews_fact.parquet",
    )

    save_parquet(
        neighbourhoods_clean,
        processed_dir
        / "neighbourhoods_clean.parquet",
    )

    save_parquet(
        calendar_summary,
        processed_dir
        / "calendar_summary.parquet",
    )

    save_parquet(
        review_summary,
        processed_dir
        / "review_summary.parquet",
    )

    save_parquet(
        neighbourhood_summary,
        processed_dir
        / "neighbourhood_summary.parquet",
    )

    save_parquet(
        listing_master,
        processed_dir
        / "listing_master.parquet",
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    validation_report_before_filtering.to_csv(
        output_dir
        / "validation_report_before_filtering.csv",
        index=False,
    )

    validation_report_after_filtering.to_csv(
        output_dir
        / "validation_report_after_filtering.csv",
        index=False,
    )

    logger.info("Loading analytical tables into DuckDB")

    connection = create_connection()

    try:
        load_table_to_duckdb(
            connection,
            "listing_master",
            listing_master,
        )

        load_table_to_duckdb(
            connection,
            "calendar_summary",
            calendar_summary,
        )

        load_table_to_duckdb(
            connection,
            "review_summary",
            review_summary,
        )

        load_table_to_duckdb(
            connection,
            "neighbourhood_summary",
            neighbourhood_summary,
        )

    finally:
        connection.close()

    logger.info(
        "Pipeline completed successfully"
    )


if __name__ == "__main__":
    main()