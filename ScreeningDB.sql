PRAGMA foreign_keys = ON;

CREATE TABLE Users (
    User_ID INTEGER PRIMARY KEY,
    Full_Name TEXT NOT NULL,
    Phone_Number TEXT UNIQUE,
    Password_Hash TEXT NOT NULL
);

CREATE TABLE Staff (
    Staff_ID INTEGER PRIMARY KEY,
    Email TEXT NOT NULL UNIQUE,
    Password_Hash TEXT NOT NULL,
    Role TEXT NOT NULL CHECK (Role IN ('organiser', 'admin', 'staff'))
);

CREATE TABLE Events (
    Event_ID INTEGER PRIMARY KEY,
    Title TEXT NOT NULL,
    Event_Date TEXT NOT NULL,
    Location TEXT NOT NULL,
    Event_Capacity INTEGER NOT NULL CHECK (Event_Capacity > 0)
);

CREATE TABLE Registrations (
    Registrations_ID INTEGER PRIMARY KEY,
    Event_ID INTEGER NOT NULL,
    User_ID INTEGER NOT NULL,
    Status TEXT NOT NULL DEFAULT 'registered',
    Age_Range TEXT,
    Screened_Before INTEGER CHECK (Screened_Before IN (0, 1)),
    Consent_Given INTEGER NOT NULL DEFAULT 0 CHECK (Consent_Given IN (0, 1)),
    Consent_At TEXT,
    Assisted TEXT,
    Created_At TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (Event_ID, User_ID),
    FOREIGN KEY (Event_ID) REFERENCES Events(Event_ID),
    FOREIGN KEY (User_ID) REFERENCES Users(User_ID)
);

CREATE TABLE CheckIns (
    Registrations_ID INTEGER NOT NULL,
    Event_ID INTEGER NOT NULL,
    Checked_In INTEGER NOT NULL DEFAULT 0 CHECK (Checked_In IN (0, 1)), 
    FOREIGN KEY (Registrations_ID) REFERENCES Registrations(Registrations_ID),
    FOREIGN KEY (Event_ID) REFERENCES Events(Event_ID)
);

CREATE TABLE EventDetails (
    Event_ID INTEGER PRIMARY KEY,
    Start_Time TEXT,
    Description TEXT,
    Image_Data TEXT,
    FOREIGN KEY (Event_ID) REFERENCES Events(Event_ID)
);