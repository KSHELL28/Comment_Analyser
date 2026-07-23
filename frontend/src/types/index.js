/**
 * @typedef {Object} Comment
 * @property {number} id
 * @property {string} username
 * @property {string} comment
 * @property {string} sentiment
 * @property {number} sentiment_confidence
 * @property {number} toxicity_score
 * @property {string} severity
 * @property {string} category
 * @property {string} language
 */

/**
 * @typedef {Object} DashboardData
 * @property {number} total_comments
 * @property {number} positive_pct
 * @property {number} negative_pct
 * @property {number} neutral_pct
 * @property {number} avg_toxicity
 * @property {number} most_toxic_comment_id
 * @property {string} most_frequent_category
 * @property {number} threat_count
 * @property {number} spam_count
 * @property {number} bullying_count
 * @property {string} summary
 */

/**
 * @typedef {Object} UploadResponse
 * @property {number} post_id
 * @property {number} comments_ingested
 * @property {number} comments_skipped
 */

export {};
