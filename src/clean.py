"""
Cleaning functions for the Inside Airbnb datasets.

This module:
- Standardises currency, percentage, boolean, date, numeric, and text fields.
- Preserves meaningful missing values as NULL.
- Removes exact duplicate records using appropriate keys.
- Creates useful indicator fields such as has_review_score.
- Avoids unsupported imputation such as replacing all missing values with means.
"""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------
# General helper functions
# ---------------------------------------------------------------------

def clean_currency(series: pd.Series) -> pd.Series:
    """
    Convert a currency-formatted text column into numeric values.

    Examples:
        "$150.00" -> 150.00
        "$1,250.00" -> 1250.00
        None -> NaN

    Missing or invalid values remain NULL.
    """
    cleaned = (
        series.astype("string")
        .str.replace(r"[^\d.\-]", "", regex=True)
        .str.strip()
    )

    return pd.to_numeric(cleaned, errors="coerce")


def clean_percentage(series: pd.Series) -> pd.Series:
    """
    Convert percentage text into decimal values.

    Examples:
        "95%" -> 0.95
        "100%" -> 1.00
        None -> NaN

    Missing values remain NULL because missing does not mean 0%.
    """
    cleaned = (
        series.astype("string")
        .str.replace("%", "", regex=False)
        .str.strip()
    )

    numeric = pd.to_numeric(cleaned, errors="coerce")

    return numeric / 100


def clean_boolean(series: pd.Series) -> pd.Series:
    """
    Standardise boolean-like values.

    Supported examples:
        t, true, 1, yes -> True
        f, false, 0, no -> False

    Unknown or missing values remain NULL.
    """
    mapping = {
        "t": True,
        "true": True,
        "1": True,
        "yes": True,
        "y": True,
        "f": False,
        "false": False,
        "0": False,
        "no": False,
        "n": False,
    }

    cleaned = (
        series.astype("string")
        .str.strip()
        .str.lower()
        .map(mapping)
    )

    return cleaned.astype("boolean")


def clean_text(
    series: pd.Series,
    title_case: bool = False,
    lowercase: bool = False,
) -> pd.Series:
    """
    Clean free-text or categorical fields.

    Operations:
    - Converts values to pandas string type.
    - Removes leading and trailing spaces.
    - Replaces empty strings with NULL.
    - Optionally applies title case or lowercase.
    """
    cleaned = series.astype("string").str.strip()

    cleaned = cleaned.replace(
        {
            "": pd.NA,
            "nan": pd.NA,
            "None": pd.NA,
            "<NA>": pd.NA,
        }
    )

    if title_case:
        cleaned = cleaned.str.title()

    if lowercase:
        cleaned = cleaned.str.lower()

    return cleaned


def clean_numeric(series: pd.Series) -> pd.Series:
    """
    Convert values to numeric while preserving invalid or missing values as NULL.
    """
    return pd.to_numeric(series, errors="coerce")


def clean_date(series: pd.Series) -> pd.Series:
    """
    Convert values to pandas datetime.

    Invalid or missing dates remain NULL.
    """
    return pd.to_datetime(series, errors="coerce")


def existing_columns(
    dataframe: pd.DataFrame,
    requested_columns: list[str],
) -> list[str]:
    """
    Return only the requested columns that exist in the DataFrame.

    This allows the pipeline to handle small schema differences safely.
    """
    return [
        column
        for column in requested_columns
        if column in dataframe.columns
    ]


# ---------------------------------------------------------------------
# Listings cleaning
# ---------------------------------------------------------------------

def clean_listings(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the detailed listings dataset.

    Missing-value policy:
    - Review scores remain NULL if a listing has no score.
    - Bedrooms and beds remain NULL if they cannot be reliably inferred.
    - Host response and acceptance rates remain NULL when unavailable.
    - Zero is used only when zero has a real business meaning.
    """
    logger.info("Cleaning listings dataset")

    cleaned = dataframe.copy()

    # -------------------------------------------------------------
    # Remove fully duplicated rows
    # -------------------------------------------------------------
    before_rows = len(cleaned)
    cleaned = cleaned.drop_duplicates()
    logger.info(
        "Removed %s fully duplicated listing rows",
        before_rows - len(cleaned),
    )

    # -------------------------------------------------------------
    # Clean listing ID and host ID
    # -------------------------------------------------------------
    identifier_columns = existing_columns(
        cleaned,
        [
            "id",
            "host_id",
        ],
    )

    for column in identifier_columns:
        cleaned[column] = pd.to_numeric(
            cleaned[column],
            errors="coerce",
        ).astype("Int64")

    # -------------------------------------------------------------
    # Remove duplicate listing IDs
    # -------------------------------------------------------------
    if "id" in cleaned.columns:
        duplicate_listing_ids = cleaned["id"].duplicated(
            keep="last"
        ).sum()

        if duplicate_listing_ids > 0:
            logger.warning(
                "Found %s duplicate listing IDs. "
                "Keeping the last occurrence.",
                duplicate_listing_ids,
            )

            cleaned = cleaned.drop_duplicates(
                subset=["id"],
                keep="last",
            )

    # -------------------------------------------------------------
    # Clean currency fields
    # -------------------------------------------------------------
    currency_columns = existing_columns(
        cleaned,
        [
            "price",
        ],
    )

    for column in currency_columns:
        cleaned[column] = clean_currency(cleaned[column])

    # -------------------------------------------------------------
    # Clean percentage fields
    # -------------------------------------------------------------
    percentage_columns = existing_columns(
        cleaned,
        [
            "host_response_rate",
            "host_acceptance_rate",
        ],
    )

    for column in percentage_columns:
        cleaned[column] = clean_percentage(cleaned[column])

    # -------------------------------------------------------------
    # Clean boolean fields
    # -------------------------------------------------------------
    boolean_columns = existing_columns(
        cleaned,
        [
            "host_is_superhost",
            "host_has_profile_pic",
            "host_identity_verified",
            "instant_bookable",
            "has_availability",
        ],
    )

    for column in boolean_columns:
        cleaned[column] = clean_boolean(cleaned[column])

    # -------------------------------------------------------------
    # Clean date fields
    # -------------------------------------------------------------
    date_columns = existing_columns(
        cleaned,
        [
            "host_since",
            "first_review",
            "last_review",
            "calendar_last_scraped",
            "calendar_updated",
            "last_scraped",
        ],
    )

    for column in date_columns:
        cleaned[column] = clean_date(cleaned[column])

    # -------------------------------------------------------------
    # Clean numeric fields
    # -------------------------------------------------------------
    numeric_columns = existing_columns(
        cleaned,
        [
            "latitude",
            "longitude",
            "accommodates",
            "bathrooms",
            "bedrooms",
            "beds",
            "minimum_nights",
            "maximum_nights",
            "minimum_minimum_nights",
            "maximum_minimum_nights",
            "minimum_maximum_nights",
            "maximum_maximum_nights",
            "minimum_nights_avg_ntm",
            "maximum_nights_avg_ntm",
            "availability_30",
            "availability_60",
            "availability_90",
            "availability_365",
            "number_of_reviews",
            "number_of_reviews_ltm",
            "number_of_reviews_l30d",
            "review_scores_rating",
            "review_scores_accuracy",
            "review_scores_cleanliness",
            "review_scores_checkin",
            "review_scores_communication",
            "review_scores_location",
            "review_scores_value",
            "calculated_host_listings_count",
            "calculated_host_listings_count_entire_homes",
            "calculated_host_listings_count_private_rooms",
            "calculated_host_listings_count_shared_rooms",
            "reviews_per_month",
            "host_listings_count",
            "host_total_listings_count",
        ],
    )

    for column in numeric_columns:
        cleaned[column] = clean_numeric(cleaned[column])

    # -------------------------------------------------------------
    # Clean categorical and text fields
    # -------------------------------------------------------------
    title_case_columns = existing_columns(
        cleaned,
        [
            "neighbourhood",
            "neighbourhood_cleansed",
            "neighbourhood_group_cleansed",
            "host_location",
        ],
    )

    for column in title_case_columns:
        cleaned[column] = clean_text(
            cleaned[column],
            title_case=True,
        )

    normal_text_columns = existing_columns(
        cleaned,
        [
            "name",
            "description",
            "neighborhood_overview",
            "host_name",
            "host_about",
            "host_response_time",
            "property_type",
            "room_type",
            "bathrooms_text",
            "amenities",
            "license",
        ],
    )

    for column in normal_text_columns:
        cleaned[column] = clean_text(cleaned[column])

    # -------------------------------------------------------------
    # Preserve meaningful missing values
    # -------------------------------------------------------------

    # Review scores remain NULL.
    # A missing review score does not mean the listing has a score of zero.
    review_score_columns = existing_columns(
        cleaned,
        [
            "review_scores_rating",
            "review_scores_accuracy",
            "review_scores_cleanliness",
            "review_scores_checkin",
            "review_scores_communication",
            "review_scores_location",
            "review_scores_value",
        ],
    )

    for column in review_score_columns:
        cleaned[column] = pd.to_numeric(
            cleaned[column],
            errors="coerce",
        )

    # Bedroom and bed counts remain NULL if not available.
    # We do not replace them with the mean or median.
    bedroom_columns = existing_columns(
        cleaned,
        [
            "bedrooms",
            "beds",
            "bathrooms",
        ],
    )

    for column in bedroom_columns:
        cleaned[column] = pd.to_numeric(
            cleaned[column],
            errors="coerce",
        )

    # -------------------------------------------------------------
    # Create missing value indicator flags
    # -------------------------------------------------------------
    if "review_scores_rating" in cleaned.columns:
        cleaned["has_review_score"] = (
            cleaned["review_scores_rating"].notna()
        )

    if "bedrooms" in cleaned.columns:
        cleaned["has_bedroom_information"] = (
            cleaned["bedrooms"].notna()
        )

    if "host_response_rate" in cleaned.columns:
        cleaned["has_host_response_rate"] = (
            cleaned["host_response_rate"].notna()
        )

    if "price" in cleaned.columns:
        cleaned["has_valid_price"] = (
            cleaned["price"].notna()
            & cleaned["price"].ge(0)
        )

    # -------------------------------------------------------------
    # Flag suspicious values without automatically deleting them
    # -------------------------------------------------------------
    if "price" in cleaned.columns:
        cleaned["is_negative_price"] = (
            cleaned["price"].lt(0).fillna(False)
        )

    if "latitude" in cleaned.columns:
        cleaned["is_invalid_latitude"] = (
            ~cleaned["latitude"].between(-90, 90)
            & cleaned["latitude"].notna()
        )

    if "longitude" in cleaned.columns:
        cleaned["is_invalid_longitude"] = (
            ~cleaned["longitude"].between(-180, 180)
            & cleaned["longitude"].notna()
        )

    if "accommodates" in cleaned.columns:
        cleaned["is_invalid_capacity"] = (
            cleaned["accommodates"].le(0)
            & cleaned["accommodates"].notna()
        )

    if "availability_30" in cleaned.columns:
        cleaned["is_invalid_availability_30"] = (
            ~cleaned["availability_30"].between(0, 30)
            & cleaned["availability_30"].notna()
        )

    if "availability_60" in cleaned.columns:
        cleaned["is_invalid_availability_60"] = (
            ~cleaned["availability_60"].between(0, 60)
            & cleaned["availability_60"].notna()
        )

    if "availability_90" in cleaned.columns:
        cleaned["is_invalid_availability_90"] = (
            ~cleaned["availability_90"].between(0, 90)
            & cleaned["availability_90"].notna()
        )

    if "availability_365" in cleaned.columns:
        cleaned["is_invalid_availability_365"] = (
            ~cleaned["availability_365"].between(0, 365)
            & cleaned["availability_365"].notna()
        )

    logger.info(
        "Listings cleaning completed: %s rows, %s columns",
        cleaned.shape[0],
        cleaned.shape[1],
    )

    return cleaned


# ---------------------------------------------------------------------
# Calendar cleaning
# ---------------------------------------------------------------------

def clean_calendar(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the calendar dataset.

    The expected unique key is:
        listing_id + date
    """
    logger.info("Cleaning calendar dataset")

    cleaned = dataframe.copy()

    before_rows = len(cleaned)
    cleaned = cleaned.drop_duplicates()
    logger.info(
        "Removed %s fully duplicated calendar rows",
        before_rows - len(cleaned),
    )

    if "listing_id" in cleaned.columns:
        cleaned["listing_id"] = pd.to_numeric(
            cleaned["listing_id"],
            errors="coerce",
        ).astype("Int64")

    if "date" in cleaned.columns:
        cleaned["date"] = clean_date(cleaned["date"])

    if "available" in cleaned.columns:
        cleaned["available"] = clean_boolean(
            cleaned["available"]
        )

    calendar_currency_columns = existing_columns(
        cleaned,
        [
            "price",
            "adjusted_price",
        ],
    )

    for column in calendar_currency_columns:
        cleaned[column] = clean_currency(cleaned[column])

    calendar_numeric_columns = existing_columns(
        cleaned,
        [
            "minimum_nights",
            "maximum_nights",
        ],
    )

    for column in calendar_numeric_columns:
        cleaned[column] = clean_numeric(cleaned[column])

    # Remove duplicate listing-date combinations.
    if {
        "listing_id",
        "date",
    }.issubset(cleaned.columns):
        duplicate_calendar_keys = cleaned.duplicated(
            subset=["listing_id", "date"],
            keep="last",
        ).sum()

        if duplicate_calendar_keys > 0:
            logger.warning(
                "Found %s duplicate calendar keys. "
                "Keeping the last occurrence.",
                duplicate_calendar_keys,
            )

            cleaned = cleaned.drop_duplicates(
                subset=["listing_id", "date"],
                keep="last",
            )

    # Add useful date fields.
    if "date" in cleaned.columns:
        cleaned["year"] = cleaned["date"].dt.year
        cleaned["month"] = cleaned["date"].dt.month
        cleaned["day_of_week"] = cleaned["date"].dt.day_name()
        cleaned["day_of_week_number"] = (
            cleaned["date"].dt.dayofweek
        )
        cleaned["is_weekend"] = (
            cleaned["date"].dt.dayofweek >= 5
        )

    # Preserve missing prices as NULL.
    if "price" in cleaned.columns:
        cleaned["has_valid_price"] = (
            cleaned["price"].notna()
            & cleaned["price"].ge(0)
        )

        cleaned["is_negative_price"] = (
            cleaned["price"].lt(0).fillna(False)
        )

    # Preserve missing availability as NULL.
    if "available" in cleaned.columns:
        cleaned["has_availability_status"] = (
            cleaned["available"].notna()
        )

    logger.info(
        "Calendar cleaning completed: %s rows, %s columns",
        cleaned.shape[0],
        cleaned.shape[1],
    )

    return cleaned


# ---------------------------------------------------------------------
# Reviews cleaning
# ---------------------------------------------------------------------

def clean_reviews(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the detailed reviews dataset.
    """
    logger.info("Cleaning reviews dataset")

    cleaned = dataframe.copy()

    before_rows = len(cleaned)
    cleaned = cleaned.drop_duplicates()
    logger.info(
        "Removed %s fully duplicated review rows",
        before_rows - len(cleaned),
    )

    identifier_columns = existing_columns(
        cleaned,
        [
            "id",
            "listing_id",
            "reviewer_id",
        ],
    )

    for column in identifier_columns:
        cleaned[column] = pd.to_numeric(
            cleaned[column],
            errors="coerce",
        ).astype("Int64")

    if "date" in cleaned.columns:
        cleaned["date"] = clean_date(cleaned["date"])

    text_columns = existing_columns(
        cleaned,
        [
            "reviewer_name",
            "comments",
        ],
    )

    for column in text_columns:
        cleaned[column] = clean_text(cleaned[column])

    # Remove duplicate review IDs.
    if "id" in cleaned.columns:
        duplicate_review_ids = cleaned["id"].duplicated(
            keep="last"
        ).sum()

        if duplicate_review_ids > 0:
            logger.warning(
                "Found %s duplicate review IDs. "
                "Keeping the last occurrence.",
                duplicate_review_ids,
            )

            cleaned = cleaned.drop_duplicates(
                subset=["id"],
                keep="last",
            )

    if "comments" in cleaned.columns:
        cleaned["has_review_comment"] = (
            cleaned["comments"].notna()
        )

        cleaned["review_comment_length"] = (
            cleaned["comments"].str.len()
        )

    if "date" in cleaned.columns:
        cleaned["review_year"] = cleaned["date"].dt.year
        cleaned["review_month"] = cleaned["date"].dt.month

    logger.info(
        "Reviews cleaning completed: %s rows, %s columns",
        cleaned.shape[0],
        cleaned.shape[1],
    )

    return cleaned


# ---------------------------------------------------------------------
# Neighbourhood cleaning
# ---------------------------------------------------------------------

def clean_neighbourhoods(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Clean the neighbourhood lookup dataset.
    """
    logger.info("Cleaning neighbourhood dataset")

    cleaned = dataframe.copy()

    cleaned = cleaned.drop_duplicates()

    neighbourhood_columns = existing_columns(
        cleaned,
        [
            "neighbourhood",
            "neighbourhood_group",
        ],
    )

    for column in neighbourhood_columns:
        cleaned[column] = clean_text(
            cleaned[column],
            title_case=True,
        )

    # Remove duplicate neighbourhood rows.
    if "neighbourhood" in cleaned.columns:
        duplicate_columns = ["neighbourhood"]

        if "neighbourhood_group" in cleaned.columns:
            duplicate_columns = [
                "neighbourhood_group",
                "neighbourhood",
            ]

        cleaned = cleaned.drop_duplicates(
            subset=duplicate_columns,
            keep="first",
        )

    logger.info(
        "Neighbourhood cleaning completed: %s rows, %s columns",
        cleaned.shape[0],
        cleaned.shape[1],
    )

    return cleaned


# ---------------------------------------------------------------------
# Optional cleaning summary
# ---------------------------------------------------------------------

def create_cleaning_summary(
    raw_dataframe: pd.DataFrame,
    cleaned_dataframe: pd.DataFrame,
    dataset_name: str,
) -> pd.DataFrame:
    """
    Create a simple comparison between raw and cleaned datasets.
    """
    summary = {
        "dataset": dataset_name,
        "raw_rows": len(raw_dataframe),
        "cleaned_rows": len(cleaned_dataframe),
        "rows_removed": (
            len(raw_dataframe) - len(cleaned_dataframe)
        ),
        "raw_columns": raw_dataframe.shape[1],
        "cleaned_columns": cleaned_dataframe.shape[1],
        "raw_missing_values": int(
            raw_dataframe.isna().sum().sum()
        ),
        "cleaned_missing_values": int(
            cleaned_dataframe.isna().sum().sum()
        ),
    }

    return pd.DataFrame([summary])