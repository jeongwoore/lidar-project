CREATE SCHEMA IF NOT EXISTS lidarsystem;
USE lidarsystem;

CREATE TABLE IF NOT EXISTS lidardata (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    ranges JSON NOT NULL,
    `when` DATETIME NOT NULL,
    action VARCHAR(50) NOT NULL
);

SELECT * FROM lidarsystem.lidardata;