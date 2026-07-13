# TrekFlow - 8-10 Minute Video Presentation & Viva Walkthrough Script

This script is designed to guide you through a comprehensive 8-to-10 minute video demonstration or live viva presentation of your **TrekFlow** trekking management application.

---

## ⏱️ Timeline Overview
- **0:00 - 1:15**: Introduction & Landing Page Overview
- **1:15 - 2:45**: Architecture, DB Schema & Tech Stack
- **2:45 - 4:15**: Trekker (User) Journey (Registration, Search & Booking)
- **4:15 - 5:45**: Trek Staff Journey (Registration Approval, Assigned Treks & Slot Updates)
- **5:45 - 7:45**: Admin Dashboard (Statistics, Chart.js Visualization & Route Management)
- **7:45 - 9:00**: Code Walkthrough (Modular File Structure & Setup)
- **9:00 - 10:00**: Summary, Viva Q&A Readiness & Wrap-up

---

## 🎙️ Section-by-Section Script

### 🎬 Part 1: Introduction & Landing Page (0:00 - 1:15)
* **What to show on screen**: Open the home page of TrekFlow (`http://127.0.0.1:5000/`) showing the clean, Alpine Slate Blue themed layout.
* **What to say**:
  > "Hello everyone, my name is Shri Krishna Pandey. Today, I am excited to demonstrate my App Development project called **TrekFlow**—a modern, responsive, online trek booking and management platform.
  >
  > The core objective of TrekFlow is to connect adventure-seeking trekkers with trained trek guides and staff, all managed under a central administrator.
  >
  > As you can see on the landing page, we have moved away from basic, generic layouts. The application features a premium **Alpine Slate Blue** theme with glassmorphic cards, custom utility badges, and clean spacing. The navbar dynamically adapts whether a user is logged out, or logged in as a Trekker, Staff, or Admin. Let's start by looking at the architecture behind the app."

---

### 🏗️ Part 2: Architecture & Database Schema (1:15 - 2:45)
* **What to show on screen**: Open the ER diagram in the project report or display the database tables structure.
* **What to say**:
  > "TrekFlow is built using **Flask** as the core backend framework, combined with **SQLAlchemy ORM** for database interaction, and **SQLite** for lightweight, local storage.
  >
  > The system revolves around three core database tables:
  > 1. The **User** table: Stores credentials, roles (`admin`, `staff`, or `trekker`), contact details, email addresses, and an `is_active` flag used for security approvals.
  > 2. The **Trek** table: Holds trek route information, including location, difficulty levels, duration, available slots, start and end dates, status, and the assigned staff member's foreign key.
  > 3. The **Booking** table: Captures user reservations, booking dates, and statuses (such as Confirmed or Cancelled).
  >
  > Our architecture implements a modular, decoupled file structure to prevent circular imports and keep the code clean. We have separate files for app configuration, model declarations, route controllers, and template rendering."

---

### 🥾 Part 3: Trekker (User) Journey (2:45 - 4:15)
* **What to show on screen**: Navigate to `/register` and create a user account. Log in with it, show the user dashboard, search for a trek, and book it.
* **What to say**:
  > "Let's walk through the user registration. A new trekker can easily create an account by filling out their name, username, contact details, email, and password. Trekkers are activated instantly upon registration.
  >
  > Once logged in, the user is greeted with the **Explore Adventures** dashboard. Here, trekkers can search for routes by name or location using the search bar, or filter treks by difficulty—Easy, Moderate, or Hard.
  >
  > When we find an open trek like 'Kedarkantha', we can click **Book This Trek**. The system dynamically reduces the trek's available slots by 1 and confirms the booking. 
  >
  > On the right, the trekker can see their **Trekking History** with confirmed booking cards. If a trekker decides to cancel, they can do so. The system instantly restores the slot back to the trek, maintaining database integrity."

---

### 🛡️ Part 4: Trek Staff Journey & Approval Gate (4:15 - 5:45)
* **What to show on screen**: Log out, go to `/register` and register a new account as "Trek Staff". Try to log in immediately and show the pending warning. Log in as admin, approve the staff, then log back in as staff and show the staff dashboard.
* **What to say**:
  > "Next, let's explore the **Trek Staff** experience. Trek staff members guide trekkers on the routes. When registering as staff, the account is created with `is_active = False`—meaning it is locked until approved by the admin.
  >
  > If the staff member tries to log in immediately, the login screen blocks access and displays a warning: *'Your staff account is pending administrator approval.'*
  >
  > Once approved by the administrator, the staff member can log in to their dedicated **Staff Dashboard**. Here, they see only the treks assigned specifically to them. They can view the participant roster with names and contact details, and update the trek's status to Open, Closed, or Completed, or edit available slots."

---

### 📊 Part 5: Admin Dashboard & Analytics (5:45 - 7:45)
* **What to show on screen**: Log in as `admin`/`admin`. Show the admin stats cards, the three Chart.js charts, and perform a search on the bookings tab.
* **What to say**:
  > "Now, let's log in as the System Administrator. The **Admin Dashboard** is the central control room of the application. 
  >
  > At the top, we have split stats cards showing: Total Treks, Active Trekkers, Active Staff, and Total Bookings.
  >
  > Below this, we have integrated **Chart.js** to visualize key business metrics:
  > - A horizontal bar chart showing the **Bookings Demand** for popular routes.
  > - A doughnut chart displaying **Bookings by Difficulty**.
  > - A pie chart showing the **Trek Status Split** (Open, Closed, Completed, Pending, Approved).
  >
  > The admin has tabs to manage Trek Routes, Trekkers, Staff members (including the registration requests queue), and Booking Records.
  >
  > We implemented **Active Tab State Preservation**. When the admin searches for a booking or blacklists a user, the page reloads but preserves the active view state instead of defaulting back to the first tab, ensuring a seamless user experience."

---

### 💻 Part 6: Code Walkthrough (7:45 - 9:00)
* **What to show on screen**: Open your IDE showing `app_setup.py`, `models.py`, `routes.py`, and `app.py`.
* **What to say**:
  > "Let's take a quick look at the codebase. 
  > 1. `app_setup.py` initializes the Flask app and bind-configures SQLAlchemy to avoid circular dependency loops.
  > 2. `models.py` defines our ORM schema maps. Notice the relational constraints and database columns.
  > 3. `routes.py` contains all endpoint handlers. This is where filters, active tab parameters, and Chart.js datasets are parsed and sent to our templates.
  > 4. `app.py` is the entry point which triggers table creation, seeds the default admin user on startup, and fires the server.
  >
  > The codebase is stripped of all comments and redundant spaces, making it highly readable and simple to present."

---

### 🏁 Part 7: Conclusion (9:00 - 10:00)
* **What to show on screen**: Go back to the dashboard home page and display the visual charts.
* **What to say**:
  > "In summary, TrekFlow delivers a complete, secure, and responsive web application. It integrates robust backend logic with an elegant Alpine Slate Blue theme, data visualizations, role boundaries, and search filters.
  >
  > Thank you for your time. I am open to any questions you may have regarding the database queries, routes, or design choices."

---

## 💡 Top Viva Prep Questions
1. **How do you prevent circular imports in Flask?**
   - *Answer*: By separating initialization into `app_setup.py` (which creates `app` and `db`), letting `models.py` and `routes.py` import from it, and importing routes in the main `app.py` wrapper context.
2. **How does slot recalculation work during booking/cancellation?**
   - *Answer*: When a booking is made, the route checks if `available_slots > 0`, decreases it by 1, and saves. On cancellation, it checks if status was 'Booked', sets it to 'Cancelled', and increases `available_slots` by 1.
3. **How does tab preservation work?**
   - *Answer*: Form submissions send a hidden `tab` input to the controller. The controller reads this query param and passes `active_tab` back to Jinja, which sets the `active show` Bootstrap classes on the matching tab button and pane.
