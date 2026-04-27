-- delete old table
DROP TABLE IF EXISTS Observation_Type, Incidental_Sightings, Trap_Catches, Bait_Type, Status, Trap_Condition, Species, Traps, Trap_Type, Operator_Line, Lines, Users CASCADE;

DROP TYPE user_role;

-- 1. user(ENUM，delete table role)
CREATE TYPE user_role AS ENUM ('Admin','Operator','Observer');

CREATE TABLE Users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role user_role NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    emergency_contact VARCHAR(100),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- 2. Line
CREATE TABLE Lines (
    line_id SERIAL PRIMARY KEY,
    line_name VARCHAR(100) NOT NULL UNIQUE,
    line_type VARCHAR(20) NOT NULL DEFAULT 'Trap'
        CHECK (line_type = 'Trap'),
    description TEXT,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_by INT REFERENCES Users(user_id),                   
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
ALTER TABLE Lines
ADD COLUMN boundary_geojson JSONB,
ADD COLUMN track_geojson JSONB,
ADD COLUMN center_latitude DECIMAL(9,6),
ADD COLUMN center_longitude DECIMAL(9,6);



-- 3. Operator --- Line  transfer
CREATE TABLE Operator_Line (
    operator_line_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES Users(user_id),
    line_id INT NOT NULL REFERENCES Lines(line_id),
    UNIQUE(user_id, line_id)
);

-- 4. Trap_Type
CREATE TABLE Trap_Type (
    trap_type_id SERIAL PRIMARY KEY,
    trap_name VARCHAR(50) NOT NULL UNIQUE,
    active BOOLEAN NOT NULL DEFAULT TRUE,                   
    created_by INT NOT NULL REFERENCES Users(user_id),   
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
);

-- 5. Trap
CREATE TABLE Traps (
    trap_id SERIAL PRIMARY KEY,
    trap_code VARCHAR(50) NOT NULL UNIQUE,
    trap_type_id INT NOT NULL REFERENCES Trap_Type(trap_type_id),
    line_id INT NOT NULL REFERENCES Lines(line_id),
    latitude DECIMAL(9,6) NOT NULL,
    longitude DECIMAL(9,6) NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_by INT NOT NULL REFERENCES Users(user_id),   
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
ALTER TABLE Traps
ADD COLUMN retired_by_line BOOLEAN NOT NULL DEFAULT FALSE;

-- 6. Species
CREATE TABLE Species (
    species_id SERIAL PRIMARY KEY,
    species_name VARCHAR(50) NOT NULL UNIQUE,
    active BOOLEAN NOT NULL DEFAULT TRUE,                    
    created_by INT REFERENCES Users(user_id),                   
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Trap_Condition
CREATE TABLE Trap_Condition (
    condition_id SERIAL PRIMARY KEY,
    condition_name VARCHAR(50) NOT NULL UNIQUE,
    active BOOLEAN NOT NULL DEFAULT TRUE,              
    created_by INT REFERENCES Users(user_id),                   
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 8. Status for catch record
CREATE TABLE Status (
    status_id SERIAL PRIMARY KEY,
    status_name VARCHAR(50) NOT NULL UNIQUE,
    active BOOLEAN NOT NULL DEFAULT TRUE,                                   
    created_by INT REFERENCES Users(user_id),                                   
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP             
);

-- 9. Bait_Type
CREATE TABLE Bait_Type (
    bait_id SERIAL PRIMARY KEY,
    bait_name VARCHAR(50) NOT NULL UNIQUE,
    active BOOLEAN NOT NULL DEFAULT TRUE,                                  
    created_by INT REFERENCES Users(user_id),                                  
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP          
);

-- 10. Trap_Catches
CREATE TABLE Trap_Catches (
    catch_id SERIAL PRIMARY KEY,
    trap_id INT NOT NULL REFERENCES Traps(trap_id),
    date_checked TIMESTAMP NOT NULL,
    operator_id INT NOT NULL REFERENCES Users(user_id),
    species_id INT NOT NULL REFERENCES Species(species_id),
    sex VARCHAR(10) CHECK (sex IN ('Male','Female')),
    maturity VARCHAR(10) CHECK (maturity IN ('Juvenile','Adult')),
    status_id INT NOT NULL REFERENCES Status(status_id),
    rebaited BOOLEAN NOT NULL DEFAULT FALSE,
    bait_id INT NOT NULL REFERENCES Bait_Type(bait_id),
    condition_id INT NOT NULL REFERENCES Trap_Condition(condition_id),
    strikes INT NOT NULL DEFAULT 0 CHECK (strikes >= 0),
    notes TEXT,
    active BOOLEAN NOT NULL DEFAULT TRUE,                                     
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by INT REFERENCES Users(user_id),
    updated_at TIMESTAMP
);

-- 11. Observation_Type
CREATE TABLE Observation_Type (
    observation_id SERIAL PRIMARY KEY,
    observation_name VARCHAR(50) NOT NULL UNIQUE,
    active BOOLEAN NOT NULL DEFAULT TRUE,                                   
    created_by INT REFERENCES Users(user_id),                                  
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP             
);

-- 12.Incidental_Sightings
CREATE TABLE Incidental_Sightings (
    sighting_id SERIAL PRIMARY KEY,
    date_observed TIMESTAMP NOT NULL,
    operator_id INT REFERENCES Users(user_id),
    observation_id INT REFERENCES Observation_Type(observation_id),
    species_id INT REFERENCES Species(species_id),
    line_id INT REFERENCES Lines(line_id),
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    count INT DEFAULT 1,
    notes TEXT,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by INT REFERENCES Users(user_id),
    updated_at TIMESTAMP
);




