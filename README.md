# 💼 Billing & Inventory Management System

A **full-stack Django-based Billing & Room Management System** designed to simplify guest-house operations by automating billing, room management, and invoice generation.  
It provides a seamless workflow for managing rooms, customers, payments, and real-time booking analytics — all in one scalable platform.

## 🏗️ Features

- 🔐 User Authentication — Secure access for admin and staff  
- 👥 Customer Management — Add, update, and track customer details  
- 🛏️ Room Management — Manage rooms, availability, and pricing  
- 🧾 Invoice System — Create, view, and print invoices in PDF format  
- 💰 Payments Module — Record and track cash, UPI, card, or bank payments  
- 📊 Analytics Dashboard — Visualize bookings, revenue, and room trends  
- 🕓 Timezone Safe — Automatically adjusts timestamps to local timezone  
- ⚙️ Responsive UI — Built with HTML5, CSS3, Bootstrap 5, and JS  

## 🧠 Tech Stack

| Layer | Technology |
|-------|-------------|
| Backend | Django (Python) |
| Frontend | HTML5, CSS3, Bootstrap 5, JavaScript |
| Database | SQLite (development; configurable to MySQL/Postgres) |
| PDF Generation | xhtml2pdf |
| Analytics | Plotly Dash |
| DevOps | Git, GitHub, GitHub Actions |
| Tools | VS Code, Postman |

## 📂 Folder Structure

```
billing_system/
│
├── core/                     # Main app: customers, rooms, invoices, payments
│   ├── models.py             # Database models
│   ├── views.py              # Business logic and rendering
│   ├── urls.py               # Routing for core modules
│   ├── templates/            # HTML pages
│   └── static/               # CSS, JS, and images
│
├── billing_system/           # Project configuration
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── manage.py
```

## ⚙️ Installation

### 1️⃣ Clone Repository
```bash
git clone https://github.com/jocoderx/host-haven-management-system.git
cd billing-system
```

### 2️⃣ Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate   # On Windows
source venv/bin/activate # On Mac/Linux
```

### 3️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5️⃣ Create Superuser
```bash
python manage.py createsuperuser
```

### 6️⃣ Run Server
```bash
python manage.py runserver
```

Then visit 👉 http://127.0.0.1:8000/

## 🧾 Invoice Logic

- Invoices represent room bookings and charges
- Guest members, Aadhaar attachments, and signatures are recorded per invoice
- PDF invoices are generated using xhtml2pdf and include guest details and signatures


## 📊 Analytics Dashboard

- Sales trends by date & category  
- Revenue visualization  
- Top-booked rooms  
- Stock movement insights  

## 🤝 Contributing

Contributions are always welcome!  
1. Fork the repository  
2. Create your feature branch  
3. Commit changes  
4. Push and create a pull request  

## 👨‍💻 Author

**Sanjay S (Sanju)**  
💼 Data Analyst | Python & Django Developer  
🔗 [GitHub](https://github.com/sk-sanju) | [LinkedIn](https://linkedin.com/in/sanjay_s953925)

## 🧩 License

This project is licensed under the **MIT License** — you’re free to modify and use it for your business or research.

⭐ **Star this repo** if you find it helpful!
