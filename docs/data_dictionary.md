# Data Dictionary

## 1. Purpose

This document describes the datasets, business entities, key relationships, important fields, data types, assumptions, and limitations used in the Airbnb Market Intelligence project.

The purpose of this data dictionary is to make the dataset easier to understand for both technical and non technical users.

---

## 2. Selected Dataset

**Data Source:** Inside Airbnb  
**Selected City:** Amsterdam  
**Dataset Type:** Public city level Airbnb data  
**Main Files Used:**

- `listings.csv.gz`
- `calendar.csv.gz`
- `reviews.csv.gz`
- `neighbourhoods.csv`
- `neighbourhoods.geojson`

All files should come from the same dataset snapshot date to avoid inconsistencies between listings, calendar records, and reviews.

---

## 3. Business Entities

### 3.1 Listing

A listing represents an Airbnb property advertised for short term rental.

A listing may include information such as:

- Listing ID
- Listing name
- Host ID
- Property type
- Room type
- Price
- Number of bedrooms
- Number of beds
- Maximum number of guests
- Minimum nights
- Location
- Neighbourhood
- Review score
- Availability
- Instant booking status

Each listing is expected to have one unique listing ID.

---

### 3.2 Host

A host is the person or organisation responsible for managing one or more Airbnb listings.

A host may be:

- A single listing host
- A multi listing host
- A professional or commercial operator

Host related information may include:

- Host ID
- Host name
- Host start date
- Superhost status
- Response rate
- Acceptance rate
- Number of listings managed
- Identity verification status

One host can manage many listings.

---

### 3.3 Calendar Record

A calendar record represents the price and availability of one listing on one specific date.

A calendar record may include:

- Listing ID
- Date
- Availability status
- Price
- Adjusted price
- Minimum nights
- Maximum nights

The combination of `listing_id` and `date` should normally be unique.

One listing can have many calendar records.

---

### 3.4 Review

A review represents feedback submitted by a guest for a particular Airbnb listing.

A review may include:

- Review ID
- Listing ID
- Reviewer ID
- Reviewer name
- Review date
- Review comments

Each review is linked to one listing through `listing_id`.

One listing can have many reviews.

---

### 3.5 Neighbourhood

A neighbourhood represents a geographical area within the selected city.

Neighbourhood information is used to compare:

- Listing prices
- Listing density
- Review scores
- Availability
- Room types
- Property types

The neighbourhood dataset may contain:

- Neighbourhood group
- Neighbourhood name

---

### 3.6 Geographic Boundary

The `neighbourhoods.geojson` file contains the geographic boundaries of neighbourhoods.

It can be used for:

- Mapping listing density
- Visualising neighbourhood price differences
- Comparing geographic market patterns
- Creating interactive maps

---

## 4. Dataset Relationships

| Dataset | Primary Key | Foreign Key | Relationship |
|---|---|---|---|
| Listings | `id` | `host_id` | Each listing belongs to one host |
| Calendar | `listing_id + date` | `listing_id` | Each listing has many daily calendar records |
| Reviews | `id` | `listing_id` | Each listing can have many reviews |
| Neighbourhoods | `neighbourhood` | None | Listings are grouped by neighbourhood |
| GeoJSON | Neighbourhood name or geometry identifier | None | Geographic boundaries represent neighbourhood areas |

---

## 5. Key Relationship Summary

```text
HOST
  |
  | one host can manage many listings
  v
LISTING
  |
  | one listing can have many calendar records
  v
CALENDAR

LISTING
  |
  | one listing can have many reviews
  v
REVIEWS

LISTING
  |
  | one listing belongs to one neighbourhood
  v
NEIGHBOURHOOD