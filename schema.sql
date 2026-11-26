CREATE DATABASE IF NOT EXISTS weather_prediction CHARACTER SET utf8mb4;
USE weather_prediction;

CREATE TABLE IF NOT EXISTS predictions (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    dataset_name VARCHAR(255) NOT NULL,
    temperature DOUBLE NOT NULL,
    humidity DOUBLE NOT NULL,
    rainfall DOUBLE NOT NULL,
    predicted_temperature DOUBLE NOT NULL,
    predicted_humidity DOUBLE NOT NULL,
    predicted_rainfall DOUBLE NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
