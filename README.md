# 🌆 CityWild Event Tracker

CityWild Event Tracker is a full-featured web-based **event discovery, booking, and payment platform** built with **Flask**.  
It allows users to discover events, **book tickets, make secure payments**, organizers to manage events, and administrators to oversee the entire system.

---

## 🚀 Features

### 👥 Users
- User registration and login
- View and edit profile (photo, gender, state, LGA, address)
- Browse available events
- Search events by name (AJAX-powered)
- View event details with date range
- **Book event tickets**
- **Make payments for events**
- View booking and payment history

### 🎟️ Ticket Booking
- Book single or multiple tickets
- Automatic ticket availability checks
- Booking linked to user account
- Ticket status tracking (Booked / Paid)

### 💳 Payments
- Secure event payment processing
- Payment linked to tickets and users
- Payment verification before booking confirmation
- Transaction history for users and admin

### 🏢 Organizers
- Organizer registration and login
- Create, edit, and delete events
- Upload event images
- Set ticket prices and availability
- View bookings for their events

### 🛡️ Admin
- Secure admin login
- Dashboard with statistics
- Manage users, organizers, events, bookings, and payments
- Delete organizers and **automatically delete their events, tickets, and payments**
- Monitor platform activity

---

## 🧰 Tech Stack

- **Backend:** Flask (Python)
- **Frontend:** HTML5, Bootstrap 5, JavaScript
- **Database:** MySQL / SQLite (SQLAlchemy ORM)
- **Authentication:** Flask sessions
- **Forms & Security:** Flask-WTF, CSRF protection
- **File Uploads:** Werkzeug `secure_filename`
- **Search:** AJAX (Fetch API)
- **Payments:** Payment gateway integration (e.g., Paystack / Flutterwave)
- **Icons:** Bootstrap Icons & Font Awesome


---

## 📌 Future Improvements

- 🎟️ **QR Code Tickets**  
  Enable QR code generation for tickets to allow fast check-in and validation at event venues.

- 📧 **Email & SMS Notifications**  
  Send automated notifications for:
  - Event booking confirmations  
  - Payment receipts  
  - Event reminders and updates  

- 💸 **Refund Management**  
  Allow users and organizers to process:
  - Ticket cancellations  
  - Partial or full refunds  
  - Automated refund status tracking  

- ⭐ **Event Reviews and Ratings**  
  Enable users to:
  - Rate events after attendance  
  - Leave reviews and feedback  
  - Help improve event quality and trust  

- 📱 **API Endpoints for Mobile Apps**  
  Provide RESTful APIs to support:
  - Mobile applications (Android / iOS)  
  - Third-party integrations  

- 💱 **Multi-Currency Payment Support**  
  Allow users to make payments in:
  - Multiple currencies  
  - Automatic currency conversion  
  - International payment support  

---

## 👨‍💻 Author

**Micheal Isaac**  
Computer Engineering | Web Developer  

---
