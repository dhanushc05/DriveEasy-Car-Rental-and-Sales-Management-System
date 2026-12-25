\# DriveEasy – Car Rental and Sales Management System



DriveEasy is a backend-based Car Rental and Sales Management System developed using FastAPI and MySQL. It provides APIs to manage vehicle rentals, vehicle sales, customers, staff, payments, invoices, maintenance, and other business operations.



\## Features



\- User authentication and role-based authorization

\- User, customer, staff, and branch management

\- Car management and image handling

\- Car rental booking and availability management

\- Rental pickup and return management

\- Vehicle sales management

\- Online payment integration using Razorpay

\- Invoice generation with PDF support

\- Coupon and discount management

\- Vehicle inspection and damage tracking

\- Vehicle maintenance management

\- Customer reviews and ratings

\- Dynamic pricing

\- Car comparison

\- Car recommendation system

\- Dashboard and reports

\- Audit logs and notifications



\## Technology Stack



| Technology | Purpose |

|---|---|

| Python | Backend programming |

| FastAPI | REST API framework |

| SQLAlchemy | ORM |

| MySQL | Database |

| Pydantic | Data validation |

| Alembic | Database migrations |

| JWT | Authentication |

| Pytest | Automated testing |

| Razorpay | Payment integration |



\## Project Structure



```text

DriveEasy/

├── backend/

│   ├── app/

│   │   ├── dependencies/

│   │   ├── integrations/

│   │   ├── models/

│   │   ├── repositories/

│   │   ├── routes/

│   │   ├── schemas/

│   │   ├── services/

│   │   └── utils/

│   ├── migrations/

│   ├── tests/

│   ├── requirements.txt

│   └── main.py

├── .gitignore

└── README.md

