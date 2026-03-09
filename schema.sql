-- ==============================
-- TASK 6: MYSQL DATABASE SCHEMA
-- ==============================

-- Table 1: Channels
CREATE TABLE IF NOT EXISTS channels (
    channel_id VARCHAR(100) PRIMARY KEY,
    channel_name VARCHAR(200),
    description TEXT,
    subscribers BIGINT DEFAULT 0,
    total_videos INT DEFAULT 0,
    total_views BIGINT DEFAULT 0,
    created_date TIMESTAMP NULL,
    last_analyzed TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    thumbnail_url TEXT
);

-- Table 2: Videos
CREATE TABLE IF NOT EXISTS videos (
    video_id VARCHAR(100) PRIMARY KEY,
    channel_id VARCHAR(100),

    title VARCHAR(300),
    description TEXT,
    publish_date TIMESTAMP NULL,
    duration_seconds INT,
    thumbnail_url TEXT,

    CONSTRAINT fk_channel
        FOREIGN KEY(channel_id)
        REFERENCES channels(channel_id)
        ON DELETE CASCADE
);

-- Table 3: Video Statistics
CREATE TABLE IF NOT EXISTS video_statistics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    video_id VARCHAR(100) UNIQUE,

    views BIGINT DEFAULT 0,
    likes BIGINT DEFAULT 0,
    comments BIGINT DEFAULT 0,

    CONSTRAINT fk_video
        FOREIGN KEY(video_id)
        REFERENCES videos(video_id)
        ON DELETE CASCADE
);
