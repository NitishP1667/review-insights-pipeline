/*How many reviews per rating (rating distributions) ? */

Select rating, COUNT(*) As review_count
FROM reviews
GROUP BY rating
ORDER BY rating;

/* 2. Reviews per month (trend over time) */

SELECT strftime('%Y-%m', reviewed_at) AS month, COUNT(*) AS review_count
FROM reviews
GROUP BY month
ORDER BY month;

/* 3. Products with the most reviews and their average rating */

SELECT product_id, COUNT(*) AS review_count, ROUND(AVG(rating), 2) AS avg_rating
FROM reviews
GROUP BY product_id
ORDER BY review_count DESC
LIMIT 10;

/* -- 4. Most helpful reviews (at least 5 votes) */
SELECT review_id, rating, helpful_votes, total_votes, summary
FROM reviews
WHERE total_votes >= 5
ORDER BY helpful_votes * 1.0 / total_votes DESC, total_votes DESC
LIMIT 10;


/* -- 5. Longest reviews */

SELECT review_id, rating, LENGTH(review_text) AS text_length, summary
FROM reviews
ORDER BY text_length DESC
LIMIT 5;

/*-- 6. Average rating per year using a CTE (a named temporary result) */

WITH yearly AS (
    SELECT strftime('%Y', reviewed_at) AS year, rating
    FROM reviews
)
SELECT year, COUNT(*) AS review_count, ROUND(AVG(rating), 2) AS avg_rating
FROM yearly
GROUP BY year
ORDER BY year;

/* -- 7. Which rating gets the longest reviews on average? */

select rating, ROUND(AVG(LENGTH(review_text))) AS avg_length
from reviews
GROUP BY rating
ORDER BY rating;

/*-- 8. Products with at least 5 reviews, ranked by average rating */

SELECT product_id, COUNT(*) AS review_count, ROUND(AVG(rating), 2) AS avg_rating
FROM reviews
GROUP BY product_id
HAVING COUNT(*) >= 5
ORDER BY avg_rating DESC
LIMIT 10;

/* 9. how many reviews have a rating of 1 or 2? */
SELECT rating, COUNT(*) AS total_reviews
from reviews
WHERE rating IN (1,2)
GROUP BY rating
ORDER BY rating;

/* -- 10. How many reviews have a rating of 5? */

SELECT COUNT(*) AS total_reviews
FROM reviews
WHERE rating = 5;

/* -- 11. Sentiment counts */
SELECT sentiment, COUNT(*) AS review_count
FROM review_insights
GROUP BY sentiment;

/* -- 12. Average rating by AI sentiment */
SELECT i.sentiment, ROUND(AVG(r.rating), 2) AS avg_rating, COUNT(*) AS review_count
FROM review_insights i
JOIN reviews r ON r.review_id = i.review_id
GROUP BY i.sentiment;

/* 13. -- 14. Reviews per topic */
Select topic, COUNT(*) review_count
FROM review_insights
GROUP BY topic
ORDER BY review_count desc;

