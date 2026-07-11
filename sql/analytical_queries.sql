-- =========================================================
-- Query 1: Amsterdam Market Overview
-- Business question:
-- What is the overall size, price level, rating profile, and availability based demand profile of the market?
-- =========================================================

SELECT
    COUNT(*) AS total_listings,
    COUNT(DISTINCT host_id) AS total_hosts,
    COUNT(DISTINCT neighbourhood_cleansed) AS neighbourhoods,
    ROUND(AVG(price), 2) AS average_listing_price,
    ROUND(MEDIAN(price), 2) AS median_listing_price,
    ROUND(AVG(review_scores_rating), 2) AS average_rating,
    ROUND(AVG(occupancy_proxy) * 100, 2)
        AS average_occupancy_proxy_pct
FROM listing_master;


-- =========================================================
-- Query 2: Room Type Analysis
-- Business question:
-- How do room types differ in market share, pricing, ratings, and occupancy proxy?
-- =========================================================

SELECT
    room_type,
    COUNT(*) AS listing_count,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (),
        2
    ) AS market_share_pct,
    ROUND(AVG(price), 2) AS average_price,
    ROUND(MEDIAN(price), 2) AS median_price,
    ROUND(AVG(review_scores_rating), 2) AS average_rating,
    ROUND(AVG(occupancy_proxy) * 100, 2)
        AS occupancy_proxy_pct
FROM listing_master
GROUP BY room_type
ORDER BY listing_count DESC;


-- =========================================================
-- Query 3: Neighbourhood Price Analysis
-- Business question:
-- Which neighbourhoods have the highest price levels, and how do their ratings and occupancy proxies compare?
-- =========================================================

SELECT
    neighbourhood_cleansed AS neighbourhood,
    COUNT(*) AS listing_count,
    ROUND(AVG(price), 2) AS average_price,
    ROUND(MEDIAN(price), 2) AS median_price,
    ROUND(AVG(review_scores_rating), 2) AS average_rating,
    ROUND(AVG(occupancy_proxy) * 100, 2)
        AS occupancy_proxy_pct
FROM listing_master
WHERE price IS NOT NULL
GROUP BY neighbourhood_cleansed
HAVING COUNT(*) >= 30
ORDER BY median_price DESC;


-- =========================================================
-- Query 4: Host Portfolio Analysis
-- Business question:
-- How do single listing hosts and larger host portfolios differ in price, ratings, and occupancy proxy?
-- =========================================================

SELECT
    host_portfolio_segment,
    COUNT(*) AS listing_count,
    COUNT(DISTINCT host_id) AS host_count,
    ROUND(AVG(price), 2) AS average_price,
    ROUND(MEDIAN(price), 2) AS median_price,
    ROUND(AVG(review_scores_rating), 2) AS average_rating,
    ROUND(AVG(occupancy_proxy) * 100, 2)
        AS occupancy_proxy_pct
FROM listing_master
WHERE host_portfolio_segment IS NOT NULL
GROUP BY host_portfolio_segment
ORDER BY listing_count DESC;


-- =========================================================
-- Query 5: Superhost Comparison
-- Business question:
-- Do superhosts differ from non superhosts in pricing, ratings, reviews, and occupancy proxy?
-- =========================================================

SELECT
    CASE
        WHEN host_is_superhost = TRUE THEN 'Superhost'
        WHEN host_is_superhost = FALSE THEN 'Non-superhost'
        ELSE 'Unknown'
    END AS host_status,
    COUNT(*) AS listing_count,
    ROUND(AVG(price), 2) AS average_price,
    ROUND(MEDIAN(price), 2) AS median_price,
    ROUND(AVG(review_scores_rating), 2) AS average_rating,
    ROUND(AVG(total_review_records), 2) AS average_review_count,
    ROUND(AVG(occupancy_proxy) * 100, 2)
        AS occupancy_proxy_pct
FROM listing_master
GROUP BY host_status
ORDER BY listing_count DESC;


-- =========================================================
-- Query 6: Weekend vs Weekday Availability
-- Business question:
-- Are listings marked unavailable more frequently on weekends than on weekdays across room types?
-- =========================================================

SELECT
    room_type,
    COUNT(*) AS listing_count,
    ROUND(
        AVG(weekend_availability_rate) * 100,
        2
    ) AS weekend_availability_pct,
    ROUND(
        AVG(weekday_availability_rate) * 100,
        2
    ) AS weekday_availability_pct,
    ROUND(
        (
            AVG(weekend_occupancy_proxy)
            - AVG(weekday_occupancy_proxy)
        ) * 100,
        2
    ) AS weekend_occupancy_proxy_difference_pct
FROM listing_master
WHERE weekend_availability_rate IS NOT NULL
  AND weekday_availability_rate IS NOT NULL
GROUP BY room_type
ORDER BY listing_count DESC;


-- =========================================================
-- Query 7: Supply Concentration
-- Business question:
-- What percentage of all listings is controlled by the largest 10% of hosts?
-- =========================================================

WITH host_supply AS (
    SELECT
        host_id,
        COUNT(*) AS listings_managed
    FROM listing_master
    WHERE host_id IS NOT NULL
    GROUP BY host_id
),
ranked_hosts AS (
    SELECT
        host_id,
        listings_managed,
        SUM(listings_managed) OVER (
            ORDER BY listings_managed DESC
        ) AS cumulative_listings,
        SUM(listings_managed) OVER () AS total_listings,
        ROW_NUMBER() OVER (
            ORDER BY listings_managed DESC
        ) AS host_rank,
        COUNT(*) OVER () AS total_hosts
    FROM host_supply
)
SELECT
    ROUND(
        SUM(
            CASE
                WHEN host_rank <= CEIL(total_hosts * 0.10)
                THEN listings_managed
                ELSE 0
            END
        ) * 100.0 / MAX(total_listings),
        2
    ) AS listings_controlled_by_top_10_pct_hosts
FROM ranked_hosts;


-- =========================================================
-- Query 8: Highest Revenue Proxy Listings
-- Business question:
-- Which listings have the highest estimated revenue proxy based on listing price and unavailable calendar days?
-- =========================================================

SELECT
    id AS listing_id,
    neighbourhood_cleansed AS neighbourhood,
    room_type,
    price,
    unavailable_days,
    ROUND(occupancy_proxy * 100, 2)
        AS occupancy_proxy_pct,
    estimated_revenue_proxy
FROM listing_master
WHERE estimated_revenue_proxy IS NOT NULL
ORDER BY estimated_revenue_proxy DESC
LIMIT 20;