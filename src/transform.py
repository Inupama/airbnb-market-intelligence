"""
Transformation and feature engineering functions for the Inside Airbnb project.

This module creates:

1. A listing level calendar summary
2. Review summary metrics
3. Neighbourhood level aggregates
4. An enriched listing master table

Note:
Unavailable calendar dates are treated as an occupancy proxy only.
They do not necessarily represent confirmed bookings.
"""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------
# Calendar summary
# ---------------------------------------------------------------------

def create_calendar_summary(
    calendar: pd.DataFrame,
) -> pd.DataFrame:
    """
    Aggregate daily calendar records into one row per listing.

    This dataset does not contain calendar level prices. Therefore,
    this function creates availability based measures only.

    Note:
    An unavailable date may represent a booking, a host blocked date,
    or temporarily inactive inventory. The occupancy measure is
    therefore a proxy, not confirmed occupancy.
    """
    logger.info("Creating availability  based calendar summary")

    required_columns = {
        "listing_id",
        "date",
        "available",
    }

    missing_columns = required_columns - set(calendar.columns)

    if missing_columns:
        raise ValueError(
            "Calendar dataset is missing required columns: "
            f"{sorted(missing_columns)}"
        )

    working = calendar.copy()

    working["date"] = pd.to_datetime(
        working["date"],
        errors="coerce",
    )

    working["available"] = (
        working["available"]
        .astype("boolean")
    )

    if "is_weekend" not in working.columns:
        working["is_weekend"] = (
            working["date"].dt.dayofweek >= 5
        )

    # True becomes 1, False becomes 0, and missing stays null.
    working["available_numeric"] = (
        working["available"]
        .astype("Int64")
    )

    # Main calendar measures.
    summary = (
        working.groupby(
            "listing_id",
            as_index=False,
        )
        .agg(
            calendar_days=("date", "nunique"),
            availability_observed_days=(
                "available_numeric",
                "count",
            ),
            available_days=(
                "available_numeric",
                "sum",
            ),
            first_calendar_date=("date", "min"),
            last_calendar_date=("date", "max"),
        )
    )

    summary["available_days"] = pd.to_numeric(
        summary["available_days"],
        errors="coerce",
    )

    summary["unavailable_days"] = (
        summary["availability_observed_days"]
        - summary["available_days"]
    )

    summary["availability_rate"] = np.where(
        summary["availability_observed_days"] > 0,
        (
            summary["available_days"]
            / summary["availability_observed_days"]
        ),
        np.nan,
    )

    summary["occupancy_proxy"] = (
        1 - summary["availability_rate"]
    )

    # Weekend availability summary.
    weekend_summary = (
        working.loc[working["is_weekend"]]
        .groupby("listing_id")
        .agg(
            weekend_observed_days=(
                "available_numeric",
                "count",
            ),
            weekend_available_days=(
                "available_numeric",
                "sum",
            ),
        )
    )

    # Weekday availability summary.
    weekday_summary = (
        working.loc[~working["is_weekend"]]
        .groupby("listing_id")
        .agg(
            weekday_observed_days=(
                "available_numeric",
                "count",
            ),
            weekday_available_days=(
                "available_numeric",
                "sum",
            ),
        )
    )

    summary = summary.merge(
        weekend_summary,
        left_on="listing_id",
        right_index=True,
        how="left",
        validate="one_to_one",
    )

    summary = summary.merge(
        weekday_summary,
        left_on="listing_id",
        right_index=True,
        how="left",
        validate="one_to_one",
    )

    summary["weekend_availability_rate"] = np.where(
        summary["weekend_observed_days"] > 0,
        (
            summary["weekend_available_days"]
            / summary["weekend_observed_days"]
        ),
        np.nan,
    )

    summary["weekday_availability_rate"] = np.where(
        summary["weekday_observed_days"] > 0,
        (
            summary["weekday_available_days"]
            / summary["weekday_observed_days"]
        ),
        np.nan,
    )

    summary["weekend_occupancy_proxy"] = (
        1 - summary["weekend_availability_rate"]
    )

    summary["weekday_occupancy_proxy"] = (
        1 - summary["weekday_availability_rate"]
    )

    rate_columns = [
        "availability_rate",
        "occupancy_proxy",
        "weekend_availability_rate",
        "weekday_availability_rate",
        "weekend_occupancy_proxy",
        "weekday_occupancy_proxy",
    ]

    for column in rate_columns:
        summary[column] = summary[column].round(4)

    logger.info(
        "Calendar summary created: %s rows, %s columns",
        summary.shape[0],
        summary.shape[1],
    )

    return summary


# ---------------------------------------------------------------------
# Review summary
# ---------------------------------------------------------------------

def create_review_summary(
    reviews: pd.DataFrame,
) -> pd.DataFrame:
    """
    Create one review-summary row per listing.

    Derived fields include:

    - Total review records
    - Unique reviewers
    - First review date
    - Latest review date
    - Reviews in the latest 12 months
    - Average comment length
    """
    logger.info("Creating review summary")

    required_columns = {
        "listing_id",
        "date",
    }

    missing_columns = required_columns - set(reviews.columns)

    if missing_columns:
        raise ValueError(
            "Reviews dataset is missing required columns: "
            f"{sorted(missing_columns)}"
        )

    working = reviews.copy()

    working["date"] = pd.to_datetime(
        working["date"],
        errors="coerce",
    )

    # Create comment length if it does not already exist.
    if (
        "comments" in working.columns
        and "review_comment_length" not in working.columns
    ):
        working["review_comment_length"] = (
            working["comments"]
            .astype("string")
            .str.len()
        )

    aggregation = {
        "total_review_records": (
            "listing_id",
            "size",
        ),
        "first_review_date": (
            "date",
            "min",
        ),
        "latest_review_date": (
            "date",
            "max",
        ),
    }

    if "reviewer_id" in working.columns:
        aggregation["unique_reviewers"] = (
            "reviewer_id",
            "nunique",
        )

    if "review_comment_length" in working.columns:
        aggregation["average_review_comment_length"] = (
            "review_comment_length",
            "mean",
        )

    summary = (
        working.groupby(
            "listing_id",
            as_index=False,
        )
        .agg(**aggregation)
    )

    # Determine the latest date in the review dataset.
    latest_dataset_date = working["date"].max()

    if pd.notna(latest_dataset_date):
        twelve_month_cutoff = (
            latest_dataset_date
            - pd.DateOffset(months=12)
        )

        reviews_last_12_months = (
            working.loc[
                working["date"] >= twelve_month_cutoff
            ]
            .groupby("listing_id")
            .size()
            .rename("reviews_last_12_months")
        )

        summary = summary.merge(
            reviews_last_12_months,
            left_on="listing_id",
            right_index=True,
            how="left",
            validate="one_to_one",
        )

        summary["reviews_last_12_months"] = (
            summary["reviews_last_12_months"]
            .fillna(0)
            .astype("Int64")
        )

    if "average_review_comment_length" in summary.columns:
        summary["average_review_comment_length"] = (
            summary["average_review_comment_length"]
            .round(2)
        )

    logger.info(
        "Review summary created: %s rows, %s columns",
        summary.shape[0],
        summary.shape[1],
    )

    return summary


# ---------------------------------------------------------------------
# Neighbourhood aggregates
# ---------------------------------------------------------------------

def create_neighbourhood_summary(
    listings: pd.DataFrame,
) -> pd.DataFrame:
    """
    Create neighbourhood level analytical measures.

    Metrics include:

    - Listing count
    - Median listing price
    - Average listing price
    - Average rating
    - Average availability
    """
    logger.info("Creating neighbourhood summary")

    if "neighbourhood_cleansed" not in listings.columns:
        raise ValueError(
            "Listings dataset must contain "
            "'neighbourhood_cleansed'."
        )

    aggregation = {
        "neighbourhood_listing_count": (
            "id",
            "nunique",
        ),
    }

    if "price" in listings.columns:
        aggregation[
            "neighbourhood_median_listing_price"
        ] = (
            "price",
            "median",
        )

        aggregation[
            "neighbourhood_average_listing_price"
        ] = (
            "price",
            "mean",
        )

    if "review_scores_rating" in listings.columns:
        aggregation[
            "neighbourhood_average_rating"
        ] = (
            "review_scores_rating",
            "mean",
        )

    if "availability_365" in listings.columns:
        aggregation[
            "neighbourhood_average_availability_365"
        ] = (
            "availability_365",
            "mean",
        )

    summary = (
        listings.groupby(
            "neighbourhood_cleansed",
            as_index=False,
            dropna=False,
        )
        .agg(**aggregation)
    )

    numeric_columns = summary.select_dtypes(
        include="number"
    ).columns

    summary[numeric_columns] = (
        summary[numeric_columns].round(2)
    )

    logger.info(
        "Neighbourhood summary created: %s rows, %s columns",
        summary.shape[0],
        summary.shape[1],
    )

    return summary


# ---------------------------------------------------------------------
# Listing master
# ---------------------------------------------------------------------

def create_listing_master(
    listings: pd.DataFrame,
    calendar_summary: pd.DataFrame,
    review_summary: pd.DataFrame | None = None,
    neighbourhood_summary: pd.DataFrame | None = None,
    reference_date: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """
    Create an enriched listing level analytical master table.

    One row represents one Airbnb listing.
    """
    logger.info("Creating listing master table")

    if "id" not in listings.columns:
        raise ValueError(
            "Listings dataset must contain the 'id' column."
        )

    master = listings.copy()

    # Join calendar summary.
    master = master.merge(
        calendar_summary,
        left_on="id",
        right_on="listing_id",
        how="left",
        validate="one_to_one",
        suffixes=("", "_calendar"),
    )

    # Join review summary.
    if review_summary is not None:
        master = master.merge(
            review_summary,
            left_on="id",
            right_on="listing_id",
            how="left",
            validate="one_to_one",
            suffixes=("", "_review"),
        )

    # Join neighbourhood summary.
    if neighbourhood_summary is not None:
        master = master.merge(
            neighbourhood_summary,
            on="neighbourhood_cleansed",
            how="left",
            validate="many_to_one",
        )

    # Use a reproducible reference date.
    if reference_date is None:
        possible_reference_columns = [
            "calendar_last_scraped",
            "last_scraped",
        ]

        available_reference_columns = [
            column
            for column in possible_reference_columns
            if column in master.columns
        ]

        if available_reference_columns:
            date_values = pd.concat(
                [
                    pd.to_datetime(
                        master[column],
                        errors="coerce",
                    )
                    for column
                    in available_reference_columns
                ],
                ignore_index=True,
            )

            reference_date = date_values.max()

        if reference_date is None or pd.isna(reference_date):
            reference_date = pd.Timestamp.today().normalize()

    reference_date = pd.Timestamp(reference_date)

    master["reference_date"] = reference_date

    # Host tenure.
    if "host_since" in master.columns:
        master["host_tenure_years"] = (
            (
                reference_date
                - pd.to_datetime(
                    master["host_since"],
                    errors="coerce",
                )
            ).dt.days
            / 365.25
        ).round(2)

    # Price per bedroom.
    if {
        "price",
        "bedrooms",
    }.issubset(master.columns):
        master["price_per_bedroom"] = np.where(
            master["bedrooms"] > 0,
            master["price"] / master["bedrooms"],
            np.nan,
        )

        master["price_per_bedroom"] = (
            master["price_per_bedroom"].round(2)
        )

    # Price per accommodated guest.
    if {
        "price",
        "accommodates",
    }.issubset(master.columns):
        master["price_per_guest"] = np.where(
            master["accommodates"] > 0,
            master["price"] / master["accommodates"],
            np.nan,
        )

        master["price_per_guest"] = (
            master["price_per_guest"].round(2)
        )

    # Host portfolio segmentation.
    host_count_column = None

    for candidate_column in [
        "calculated_host_listings_count",
        "host_total_listings_count",
        "host_listings_count",
    ]:
        if candidate_column in master.columns:
            host_count_column = candidate_column
            break

    if host_count_column is not None:
        host_count = pd.to_numeric(
            master[host_count_column],
            errors="coerce",
        )

        master["host_portfolio_segment"] = pd.cut(
            host_count,
            bins=[
                -np.inf,
                1,
                5,
                20,
                np.inf,
            ],
            labels=[
                "Single-listing host",
                "Small portfolio: 2-5",
                "Medium portfolio: 6-20",
                "Large portfolio: 21+",
            ],
        )

        master["is_multi_listing_host"] = (
            host_count > 1
        ).astype("boolean")

    # Review activity duration.
    if {
        "first_review_date",
        "latest_review_date",
    }.issubset(master.columns):
        review_activity_days = (
            master["latest_review_date"]
            - master["first_review_date"]
        ).dt.days

        master["review_activity_years"] = (
            review_activity_days / 365.25
        ).round(2)

    # Review frequency based on detailed review records.
    if {
        "total_review_records",
        "review_activity_years",
    }.issubset(master.columns):
        master["review_frequency_per_year"] = np.where(
            master["review_activity_years"] > 0,
            (
                master["total_review_records"]
                / master["review_activity_years"]
            ),
            np.nan,
        )

        master["review_frequency_per_year"] = (
            master["review_frequency_per_year"]
            .round(2)
        )

    logger.info(
        "Listing master created: %s rows, %s columns",
        master.shape[0],
        master.shape[1],
    )

    return master