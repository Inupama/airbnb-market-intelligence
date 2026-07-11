"""
Data validation functions for the cleaned Inside Airbnb datasets.

This module checks:
- Primary key uniqueness
- Composite key uniqueness
- Price validity
- Coordinate validity
- Availability ranges
- Review score ranges
- Foreign key relationships
- Missing critical fields

"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import pandas as pd


@dataclass
class ValidationResult:
    """
    Store the result of one validation rule.
    """

    dataset: str
    rule_name: str
    description: str
    failed_rows: int
    total_rows: int
    status: str
    severity: str


def create_result(
    dataset: str,
    rule_name: str,
    description: str,
    failed_rows: int,
    total_rows: int,
    severity: str = "Error",
) -> ValidationResult:
    """
    Create one standard validation result.
    """
    status = "PASS" if failed_rows == 0 else "FAIL"

    return ValidationResult(
        dataset=dataset,
        rule_name=rule_name,
        description=description,
        failed_rows=int(failed_rows),
        total_rows=int(total_rows),
        status=status,
        severity=severity,
    )


# ---------------------------------------------------------------------
# Listings validation
# ---------------------------------------------------------------------

def validate_listings(
    listings: pd.DataFrame,
) -> list[ValidationResult]:
    """
    Validate the cleaned listings dataset.
    """
    results: list[ValidationResult] = []
    total_rows = len(listings)

    # Rule 1: Listing ID must not be missing.
    if "id" in listings.columns:
        failed_rows = listings["id"].isna().sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="listing_id_not_null",
                description="Listing ID must not be null.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 2: Listing ID must be unique.
    if "id" in listings.columns:
        failed_rows = listings["id"].duplicated().sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="listing_id_unique",
                description="Each listing ID must be unique.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 3: Price must not be negative.
    if "price" in listings.columns:
        failed_rows = (
            listings["price"].lt(0)
            & listings["price"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="price_non_negative",
                description="Listing price must not be negative.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 4: Latitude must be valid.
    if "latitude" in listings.columns:
        failed_rows = (
            ~listings["latitude"].between(-90, 90)
            & listings["latitude"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="latitude_valid_range",
                description="Latitude must be between -90 and 90.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 5: Longitude must be valid.
    if "longitude" in listings.columns:
        failed_rows = (
            ~listings["longitude"].between(-180, 180)
            & listings["longitude"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="longitude_valid_range",
                description="Longitude must be between -180 and 180.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 6: Accommodates should be positive.
    if "accommodates" in listings.columns:
        failed_rows = (
            listings["accommodates"].le(0)
            & listings["accommodates"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="accommodates_positive",
                description=(
                    "The number of accommodated guests "
                    "should be greater than zero."
                ),
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 7: Availability 30 must be between 0 and 30.
    if "availability_30" in listings.columns:
        failed_rows = (
            ~listings["availability_30"].between(0, 30)
            & listings["availability_30"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="availability_30_valid_range",
                description="Availability 30 must be between 0 and 30.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 8: Availability 60 must be between 0 and 60.
    if "availability_60" in listings.columns:
        failed_rows = (
            ~listings["availability_60"].between(0, 60)
            & listings["availability_60"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="availability_60_valid_range",
                description="Availability 60 must be between 0 and 60.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 9: Availability 90 must be between 0 and 90.
    if "availability_90" in listings.columns:
        failed_rows = (
            ~listings["availability_90"].between(0, 90)
            & listings["availability_90"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="availability_90_valid_range",
                description="Availability 90 must be between 0 and 90.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 10: Availability 365 must be between 0 and 365.
    if "availability_365" in listings.columns:
        failed_rows = (
            ~listings["availability_365"].between(0, 365)
            & listings["availability_365"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="availability_365_valid_range",
                description="Availability 365 must be between 0 and 365.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 11: Review score must be within 0 to 5.
    if "review_scores_rating" in listings.columns:
        failed_rows = (
            ~listings["review_scores_rating"].between(0, 5)
            & listings["review_scores_rating"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="review_score_valid_range",
                description=(
                    "Review score must be between 0 and 5. "
                    "Missing values are allowed."
                ),
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 12: Room type should not be missing.
    if "room_type" in listings.columns:
        failed_rows = listings["room_type"].isna().sum()

        results.append(
            create_result(
                dataset="listings",
                rule_name="room_type_not_null",
                description="Room type should not be null.",
                failed_rows=failed_rows,
                total_rows=total_rows,
                severity="Warning",
            )
        )

    # Rule 13: Neighbourhood should not be missing.
    if "neighbourhood_cleansed" in listings.columns:
        failed_rows = (
            listings["neighbourhood_cleansed"]
            .isna()
            .sum()
        )

        results.append(
            create_result(
                dataset="listings",
                rule_name="neighbourhood_not_null",
                description=(
                    "Cleaned neighbourhood should not be null."
                ),
                failed_rows=failed_rows,
                total_rows=total_rows,
                severity="Warning",
            )
        )

    return results


# ---------------------------------------------------------------------
# Calendar validation
# ---------------------------------------------------------------------

def validate_calendar(
    calendar: pd.DataFrame,
    listings: pd.DataFrame | None = None,
) -> list[ValidationResult]:
    """
    Validate the cleaned calendar dataset.

    Optionally checks whether each listing_id exists in listings.
    """
    results: list[ValidationResult] = []
    total_rows = len(calendar)

    # Rule 1: Listing ID must not be null.
    if "listing_id" in calendar.columns:
        failed_rows = calendar["listing_id"].isna().sum()

        results.append(
            create_result(
                dataset="calendar",
                rule_name="calendar_listing_id_not_null",
                description="Calendar listing ID must not be null.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 2: Date must not be null.
    if "date" in calendar.columns:
        failed_rows = calendar["date"].isna().sum()

        results.append(
            create_result(
                dataset="calendar",
                rule_name="calendar_date_not_null",
                description="Calendar date must not be null.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 3: Composite key must be unique.
    if {"listing_id", "date"}.issubset(calendar.columns):
        failed_rows = calendar.duplicated(
            subset=["listing_id", "date"]
        ).sum()

        results.append(
            create_result(
                dataset="calendar",
                rule_name="calendar_composite_key_unique",
                description=(
                    "The combination of listing_id and date "
                    "must be unique."
                ),
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 4: Price must not be negative.
    if "price" in calendar.columns:
        failed_rows = (
            calendar["price"].lt(0)
            & calendar["price"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="calendar",
                rule_name="calendar_price_non_negative",
                description="Calendar price must not be negative.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 5: Availability must be True, False, or null.
    if "available" in calendar.columns:
        invalid_mask = (
            calendar["available"].notna()
            & ~calendar["available"].isin([True, False])
        )

        failed_rows = invalid_mask.sum()

        results.append(
            create_result(
                dataset="calendar",
                rule_name="calendar_availability_valid",
                description=(
                    "Availability must be True, False, or null."
                ),
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 6: Foreign key must exist in listings.
    if (
        listings is not None
        and "listing_id" in calendar.columns
        and "id" in listings.columns
    ):
        listing_ids = set(listings["id"].dropna())

        failed_rows = (
            ~calendar["listing_id"].isin(listing_ids)
            & calendar["listing_id"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="calendar",
                rule_name="calendar_listing_id_exists",
                description=(
                    "Every calendar listing_id should exist "
                    "in the listings dataset."
                ),
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    return results


# ---------------------------------------------------------------------
# Reviews validation
# ---------------------------------------------------------------------

def validate_reviews(
    reviews: pd.DataFrame,
    listings: pd.DataFrame | None = None,
) -> list[ValidationResult]:
    """
    Validate the cleaned reviews dataset.

    Optionally checks whether each review listing_id exists in listings.
    """
    results: list[ValidationResult] = []
    total_rows = len(reviews)

    # Rule 1: Review ID must not be null.
    if "id" in reviews.columns:
        failed_rows = reviews["id"].isna().sum()

        results.append(
            create_result(
                dataset="reviews",
                rule_name="review_id_not_null",
                description="Review ID must not be null.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 2: Review ID must be unique.
    if "id" in reviews.columns:
        failed_rows = reviews["id"].duplicated().sum()

        results.append(
            create_result(
                dataset="reviews",
                rule_name="review_id_unique",
                description="Each review ID must be unique.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 3: Listing ID must not be null.
    if "listing_id" in reviews.columns:
        failed_rows = reviews["listing_id"].isna().sum()

        results.append(
            create_result(
                dataset="reviews",
                rule_name="review_listing_id_not_null",
                description="Review listing ID must not be null.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    # Rule 4: Review date must not be null.
    if "date" in reviews.columns:
        failed_rows = reviews["date"].isna().sum()

        results.append(
            create_result(
                dataset="reviews",
                rule_name="review_date_not_null",
                description="Review date must not be null.",
                failed_rows=failed_rows,
                total_rows=total_rows,
                severity="Warning",
            )
        )

    # Rule 5: Foreign key must exist in listings.
    if (
        listings is not None
        and "listing_id" in reviews.columns
        and "id" in listings.columns
    ):
        listing_ids = set(listings["id"].dropna())

        failed_rows = (
            ~reviews["listing_id"].isin(listing_ids)
            & reviews["listing_id"].notna()
        ).sum()

        results.append(
            create_result(
                dataset="reviews",
                rule_name="review_listing_id_exists",
                description=(
                    "Every review listing_id should exist "
                    "in the listings dataset."
                ),
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    return results


# ---------------------------------------------------------------------
# Neighbourhood validation
# ---------------------------------------------------------------------

def validate_neighbourhoods(
    neighbourhoods: pd.DataFrame,
) -> list[ValidationResult]:
    """
    Validate the cleaned neighbourhood dataset.
    """
    results: list[ValidationResult] = []
    total_rows = len(neighbourhoods)

    if "neighbourhood" in neighbourhoods.columns:
        failed_rows = neighbourhoods[
            "neighbourhood"
        ].isna().sum()

        results.append(
            create_result(
                dataset="neighbourhoods",
                rule_name="neighbourhood_not_null",
                description="Neighbourhood name must not be null.",
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

        duplicate_columns = ["neighbourhood"]

        if "neighbourhood_group" in neighbourhoods.columns:
            duplicate_columns = [
                "neighbourhood_group",
                "neighbourhood",
            ]

        failed_rows = neighbourhoods.duplicated(
            subset=duplicate_columns
        ).sum()

        results.append(
            create_result(
                dataset="neighbourhoods",
                rule_name="neighbourhood_key_unique",
                description=(
                    "Neighbourhood lookup keys must be unique."
                ),
                failed_rows=failed_rows,
                total_rows=total_rows,
            )
        )

    return results


# ---------------------------------------------------------------------
# Combined validation
# ---------------------------------------------------------------------

def run_all_validations(
    listings: pd.DataFrame,
    calendar: pd.DataFrame,
    reviews: pd.DataFrame,
    neighbourhoods: pd.DataFrame,
) -> pd.DataFrame:
    """
    Run all validation rules and return one combined report.
    """
    all_results: list[ValidationResult] = []

    all_results.extend(
        validate_listings(listings)
    )

    all_results.extend(
        validate_calendar(
            calendar=calendar,
            listings=listings,
        )
    )

    all_results.extend(
        validate_reviews(
            reviews=reviews,
            listings=listings,
        )
    )

    all_results.extend(
        validate_neighbourhoods(neighbourhoods)
    )

    report = pd.DataFrame(
        [asdict(result) for result in all_results]
    )

    if not report.empty:
        report["failure_rate_percentage"] = (
            report["failed_rows"]
            / report["total_rows"]
            * 100
        ).round(4)

    return report