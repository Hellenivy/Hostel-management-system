# Smart Hostel Management and Automated Rent Collection System

A web system for small, independently run hostels in Sukari, Nairobi.
Managers track rooms, tenants, rent and complaints, and rent can be paid by M-Pesa.
Students can register and book a room online.

Built with Python, Django and SQLite.

## Features

- Room occupancy dashboard
- Tenant management: add, edit, move out, delete
- Payments: cash or M-Pesa (Safaricom Daraja STK Push), with rent balances
- Automated rent reminders by SMS (Africa's Talking)
- Complaints: add, mark as resolved, clear resolved
- Student registration and room booking (a room is locked while a booking is made, so two students cannot take the last bed)
- Tenant room change requests, approved or rejected by the manager, with rent adjusted
- Reports as PDF or CSV: rent per month, tenants who owe rent, room occupancy, payments, complaints
- User accounts for managers and tenants

## How to run it

1. Open a terminal in this folder and create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install the requirements:
   ```
   pip install -r requirement.txt
   ```
3. In `hostel_system/hostel_system/`, copy `.env.example` to `.env` and fill it in.
   At minimum set `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=True`.
   The M-Pesa and SMS values are only needed to test those features.
4. Set up the database and create a manager account:
   ```
   cd hostel_system
   python manage.py migrate
   python manage.py createsuperuser
   ```
5. Start the server:
   ```
   python manage.py runserver
   ```
   Then open http://127.0.0.1:8000/

## Running the tests

```
cd hostel_system
python manage.py test
```

## Notes

- Never commit your real `.env` file. It is already in `.gitignore`.
- M-Pesa payments need a public callback URL (for example an ngrok link) set as `MPESA_CALLBACK_URL`.
- Use `AT_USERNAME=sandbox` while testing SMS.

## Author

Hellen Ivy Akinyi, KCA University, Diploma in Information Technology# rental-management

