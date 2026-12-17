# ROSE-foundation

An event management web application for the ROSE Foundation, an organisation for cervical cancer screening.

Participants can register for an event and learn more about planned events. Organisers can access participant data and see attendance dashboard for event planning. Organisers and staff can check in participants and take in walk ins.

Built by group RR4 for the KV6014 Computing Group Project (Route B: a functional prototype, with some features shown as mockups).

---

## Setup

You need Python 3.9 or newer.

1. **Clone the repository and open the folder**

   ```
   git clone https://github.com/ErinRose2020/ROSE-foundation.git
   cd ROSE-foundation
   ```

2. **Create a virtual environment and install the libraries**

   ```
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Build the test database.** If `rose.db` already exists, delete it first. Then run these three scripts in this order:

   ```
   python local_setup.py
   python create_test_users.py
   python seed_test_events.py
   ```

## Run

The app is two small servers that share one database file (`rose.db`). Start each in its own terminal.

| App | Command | Address |
|---|---|---|
| Staff app (login, dashboard, events, check-in) | `python auth.py` | http://localhost:8080 |
| Participant app (public events and sign-up, no login) | `python participant_page.py` | http://localhost:8081 |

Run the tests from the top folder:

```
python -m pytest
```

## Test accounts

These are fake accounts for testing only. They are created by `create_test_users.py`.

| Role | Email | Password |
|---|---|---|
| Organiser | test_organiser@example.com | Oogaboogadoo@123 |
| Administrator | test_admin@example.com | Oogaboogadoo@123 |
| Staff | test_staff@example.com | Oogaboogadoo@123 |

Participants do not have accounts. They register on the participant app, and their phone number identifies them.

## Quick tour

1. Open http://localhost:8082, choose an event, fill out some details and register (the consent box must be ticked). Note the registration number.
2. Open http://localhost:8080 and sign in as the organiser. The dashboard now shows one more registration. Dashboard contains information about every event.
3. Go to **Check-in**, search for the registration number, name or phone number and check the person in. The dashboard's checked-in count goes up.
4. Open **Events** to add or edit an event with a time, description and picture(jpeg). The change shows on the participant events page.
5. Open **Messages** to see the WhatsApp links for registered people.
6. Sign out and sign in as staff to see the shorter menu.

## Architecture

```mermaid
flowchart LR
    P["Participant<br/>(phone or browser)"] -->|"localhost:8081"| PP["participant_page.py<br/>public pages, no login"]
    S["Staff, organiser or admin<br/>(browser)"] -->|"localhost:8080"| A["auth.py<br/>login, role guard, sidebar"]

    PP --> REG["registration.py<br/>sign-up rules"]
    PP --> LOGIC["logic.py<br/>validation and display rules"]
    A --> LOGIC
    A --> PAGES["Staff pages<br/>dashboard, events, messages,<br/>check-in, participants,<br/>safety, help, licences"]
    PAGES --> MODS["checkin.py, walkin.py,<br/>participants.py, licenses.py"]

    PP --> DATA["data.py<br/>database helpers"]
    A --> DATA
    REG --> DATA
    MODS --> DATA
    DATA --> DB[("rose.db<br/>SQLite")]
```

Both servers read and write the same database, so a registration made on the participant app appears straight away on the staff dashboard.

## Database

```mermaid
erDiagram
    Users ||--o{ Registrations : makes
    Events ||--o{ Registrations : has
    Events ||--o| EventDetails : "described by"
    Registrations ||--o| CheckIns : "checked in as"
    Events ||--o{ CheckIns : records

    Users {
        int User_ID PK
        text Full_Name
        text Phone_Number UK
        text Password_Hash
    }
    Staff {
        int Staff_ID PK
        text Email UK
        text Password_Hash
        text Role "organiser, admin or staff"
    }
    Events {
        int Event_ID PK
        text Title
        text Event_Date
        text Location
        int Event_Capacity
    }
    EventDetails {
        int Event_ID PK
        text Start_Time
        text Description
        text Image_Data
    }
    Registrations {
        int Registrations_ID PK
        int Event_ID FK
        int User_ID FK
        text Status
        text Age_Range
        int Screened_Before
        int Consent_Given
        text Consent_At
        text Assisted
    }
    CheckIns {
        int Registrations_ID FK
        int Event_ID FK
        int Checked_In
    }
```

The columns are summarised here. `schema.sql` is the full definition. The unique pair (Event_ID, User_ID) on `Registrations` stops the same person registering twice for one event.

## Roles

| Role | Can open |
|---|---|
| **Organiser** | Dashboard, Events (add and edit, with picture, time and description), Check-in, Participants (full details), Analytics (mockup), Messages, Safety, Help, Licences |
| **Admin** | The same pages as the organiser. Accounts are created by script, since there is no staff sign-up |
| **Staff** | Check-in, Participants (name, phone and check-in status only), Safety, Help, Licences |
| **Participant** | The participant app only. No login |

A role check runs on every page, not only on the menu.

## Features

| ID | Feature | Status |
|---|---|---|
| F1 | Registration | Implemented |
| F2 | Data protection and consent | Implemented. Consent is required and stored with a timestamp |
| F3 | Capacity cap | Implemented |
| F4 | Sign in with roles | Implemented. Salted PBKDF2 password hashes (600,000 iterations) |
| F5 | Event management | Implemented. Includes time, description and picture |
| F6 | Check-in | Implemented. Search by name, phone number or registration number. QR codes are planned |
| F7 | Attendance dashboard | Implemented |
| F8 | Event information page | Implemented |
| F9 | Timetable and task management | Mockup (Figma only) |
| F10 | Safety information | Implemented. Draft content |
| F11 | Help | Implemented. Dummy contact details |
| F12 | Participant data and walk-ins | Implemented |
| F13 | Organiser analytics | Mockup with sample data. Not read from the database |
| F14 | Feedback box | Mockup (Figma only) |
| F15 | Anonymous Q&A | Mockup (Figma only) |
| F16 | Licences | Implemented |
| F17 | Messaging | Implemented manually. The app builds WhatsApp click-to-chat links, and staff press send. Nothing is sent automatically |

## Project structure

| File or folder | What it does |
|---|---|
| `auth.py` | Staff app: login, role guard, sidebar, dashboard, events, messages, safety, help |
| `participant_page.py` | Participant app: event list, details, registration form and confirmation |
| `registration.py` | Sign-up rules: consent, duplicate phone number, capacity |
| `checkin.py`, `checkin_page.py` | Check-in logic and page |
| `walkin.py` | Walk-in registration and check-in |
| `participants.py`, `participants_page.py` | Participant list with role-based columns |
| `licenses.py`, `licenses_page.py` | Libraries and licences page |
| `data.py` | Database access |
| `logic.py` | Validation and display rules (password rules, event rules, dashboard colour bands) |
| `schema.sql` | Database tables |
| `local_setup.py`, `create_test_users.py`, `seed_test_events.py` | Build the test database |
| `auth_v1.py` | The password code as first taken from a web template, kept as testing evidence |
| `tests/` | pytest tests |

## Team

| Name | Role | Main work |
|---|---|---|
| Thomas Campbell | Project Manager | Competitor analysis, planning |
| Callum Morrison | Cyber Consultant | Security specification and risk assessment |
| Jolynn Tan | Designer | Figma wireframes and prototypes |
| Erin Rine | Developer | Login and roles (F4), events (F5), dashboard (F7), messages, safety and help |
| Paris Habib | Developer | Registration, consent and capacity (F1 to F3), event pages (F8), database schema |
| Bruk Gebremariam | Developer | Check-in (F6), participants and walk-ins (F12), licences (F16) |

## Sources and acknowledgements

- The password hashing code started from this template: https://til.simonwillison.net/python/password-hashing-with-pbkdf2. 
- The interface is built with PyWebIO. All libraries and their licences are listed on the Licences page.
