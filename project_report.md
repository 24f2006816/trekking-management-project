# App Development Project Report

## 1. Student Details

- **Name**: Shri Krishna Pandey
- **Roll Number**: BS22XXXX
- **Email**: skpandey@onlinedegree.iitm.ac.in
- **About Me**: I am a Course Instructor at IIT Madras BS Degree program with a deep interest in web application development and data-driven technologies. I enjoy building meaningful applications that combine learning, analytics, and user experience.

---

## 2. Project Details

- **Project Title**: TrekFlow - Online Trek Booking & Management Platform
- **Problem Statement**:
  To design and build a web-based application that allows users to explore and book trekking routes, and allows trek staff and administrators to manage routes, available slots, approvals, and user accounts efficiently.
- **Approach**:
  The app was built using Flask as the backend framework with SQLite as the database. It follows a modular structure where database models, application routes, and setup configurations are separated. The frontend uses Bootstrap 5 with responsive CSS to deliver a premium user interface themed in Alpine Slate Blue, integrated with Chart.js for booking analytics.

---

## 3. AI/LLM Declaration

I used Antigravity AI coding assistant to assist in refactoring routes and model files, writing database queries, generating Chart.js layouts, styling theme elements with CSS, and cleaning up comments.
The extent of AI/LLM usage is around 15–20%, limited to code suggestions, style refactoring, and documentation formatting.
All final implementation logic, debugging, and integration were done manually.

---

## 4. Technologies and Frameworks Used

| Technology / Library | Purpose |
| :--- | :--- |
| **Flask** | Core backend web framework |
| **SQLAlchemy** | Object Relational Mapper for SQLite database |
| **Jinja2** | Template engine for rendering dynamic HTML pages |
| **Bootstrap 5** | Frontend styling and responsive design |
| **Chart.js** | To visualize trends such as top trek bookings demand, bookings by difficulty, and trek status split on the admin dashboard |
| **FontAwesome** | Icon library for UI elements |
| **SQLite** | Lightweight local database for storing user, trek, and booking data |

---

## 5. Database Schema / ER Diagram

### Tables:

1. **User** — stores user profile details (`id`, `username`, `password`, `name`, `role`, `contact`, `email`, `is_active`)
2. **Trek** — stores trek routes information (`id`, `name`, `location`, `difficulty`, `duration`, `available_slots`, `assigned_staff_id`, `status`, `start_date`, `end_date`)
3. **Booking** — stores user booking records (`id`, `user_id`, `trek_id`, `booking_date`, `status`)

### Relationships:
- **One-to-Many** -> User -> Booking (A user can have multiple bookings)
- **One-to-Many** -> Trek -> Booking (A trek can have multiple bookings)
- **One-to-Many** -> User (Staff) -> Trek (A staff member can be assigned to multiple treks)

### ER Diagram:

```mermaid
erDiagram
    USER {
        int id PK
        string username
        string password
        string name
        string role
        string contact
        string email
        boolean is_active
    }
    TREK {
        int id PK
        string name
        string location
        string difficulty
        int duration
        int available_slots
        int assigned_staff_id FK
        string status
        string start_date
        string end_date
    }
    BOOKING {
        int id PK
        int user_id FK
        int trek_id FK
        string booking_date
        string status
    }
    USER ||--o{ BOOKING : places
    TREK ||--o{ BOOKING : contains
    USER ||--o{ TREK : manages
```

---

## 6. API Resource Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/` | GET | Index landing page |
| `/login` | GET/POST | User/staff/admin login and session generation |
| `/register` | GET/POST | Self-registration page for users and staff (requires admin approval) |
| `/logout` | GET | Logs out active session |
| `/profile` | GET/POST | Edit user profile details |
| `/admin/dashboard` | GET | Admin panel showing stats cards, visual charts, trek routes management, trekkers status management, staff approval lists, and booking records search |
| `/admin/trek/add` | POST | Add a new trek route |
| `/admin/trek/edit/<id>` | GET/POST | Edit trek route details |
| `/admin/trek/delete/<id>` | POST | Delete a trek route |
| `/admin/user/toggle_status/<id>` | POST | Toggle user active status (blacklist/activate/approve staff) |
| `/staff/dashboard` | GET | Staff dashboard showing assigned treks, participant lists, and trek status/slot updates |
| `/staff/trek/update/<id>` | POST | Update assigned trek available slots and status |
| `/user/dashboard` | GET | User dashboard to explore and search treks with difficulty/keyword filters, and view booking history |
| `/user/book/<id>` | POST | Book a trek route |
| `/user/booking/cancel/<id>` | POST | Cancel a booking |

---

## 7. Architecture and Features

### Architecture Overview:
- **`app_setup.py`**: Core Flask app and SQLAlchemy database binding setup.
- **`models.py`**: Database model definitions (`User`, `Trek`, `Booking`).
- **`routes.py`**: Controller endpoints, dashboard analytics calculations, registration logic, and action controllers.
- **`app.py`**: Main entry point to initialize database, pre-seed admin credentials, and run local server.
- **`templates/`**: Jinja2 HTML templates (`base.html`, `login.html`, `register.html`, `profile.html`, `edit_trek.html`, `admin_dashboard.html`, `staff_dashboard.html`, `user_dashboard.html`).
- **`static/`**: Contains stylesheet `style.css` (custom variables, responsive layout alignments, Glassmorphic containers).

### Implemented Features:
- **Three-Tier Role Architecture**: Admin (System operations), Trek Staff (Guiding and updates), and Trekker (Exploring and booking).
- **Staff Approval Workflow**: Self-registering staff accounts are created as inactive and require explicit activation from the Admin Dashboard.
- **Analytics Charts**: Dynamic booking demand, status splits, and difficulty metrics rendered via Chart.js on the admin panel.
- **Booking Lifecycle**: Reservation and cancellation flows that dynamically recalculate available slots.
- **Search and Filter Gates**: Fast keyword search and difficulty filter controls on the trek lists, and booking records search.
- **Preserved Tab States**: Tab state URL tracking that prevents page refreshes from resetting active views.
- **Clean Premium Theme**: Styled in a custom Alpine Slate Blue layout with Glassmorphism properties.

---

## 8. Video Presentation

- **Drive Link**: [Google Drive Link](https://drive.google.com/file/d/your-video-link-here)
  *(Accessible to all with "View" permission)*
