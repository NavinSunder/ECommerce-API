# E-Commerce API

A backend E-Commerce application built using **FastAPI, Python, and PostgreSQL**, following a modular, layered architecture.

The project provides RESTful APIs for managing users, products, shopping carts, orders, and payment processing. It implements JWT-based authentication, role-based authorization, database migrations, and Stripe Checkout integration.

### Key Features

- **User Authentication:** User registration, login, JWT access and refresh tokens, and logout.
- **Role-Based Access Control:** Separate permissions for regular users and administrators.
- **Product Management:** Create, retrieve, update, and delete products.
- **Shopping Cart:** Add products, update quantities, remove items, and manage user carts.
- **Order Management:** Checkout, order creation, order history, and order details.
- **Payment Integration:** Stripe Checkout integration with webhook-based payment confirmation.
- **Database Management:** PostgreSQL integration using SQLAlchemy ORM and Alembic migrations.

### Tech Stack

- **Backend:** Python, FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Authentication:** JWT, pwdlib (Argon2)
- **Payment Gateway:** Stripe
- **Database Migrations:** Alembic
- **API Documentation:** Swagger UI / OpenAPI

### Architecture

The application follows a layered architecture to maintain separation of concerns:

`Routers → Services → Repositories → Database`

This structure improves maintainability, modularity, and scalability.

### Project Status

Core authentication, product, cart, and order workflows have been implemented and tested. Stripe payment integration is implemented; end-to-end payment testing is pending.
