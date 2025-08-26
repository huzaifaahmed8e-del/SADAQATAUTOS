# Overview

This is a Flask-based Auto Parts Order Management System designed for managing product inventory, customer database, and order processing. The application provides a comprehensive web interface for creating orders, managing products, tracking customers, and generating professional PDF invoices. It features a modern dark-themed responsive UI with customer search functionality, product autocomplete, and comprehensive order management capabilities.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Template Engine**: Jinja2 templates with Bootstrap 5 dark theme and modern gradient design
- **JavaScript**: Vanilla JavaScript for dynamic interactions, product search, customer autocomplete, and order calculations
- **UI Framework**: Bootstrap 5 with custom CSS featuring gradient backgrounds, modern cards, and responsive design
- **Icons**: Font Awesome for consistent iconography
- **Dashboard**: Modern Sadaqat Autos branded interface with gradient hero section and interactive cards

## Backend Architecture
- **Web Framework**: Flask with SQLAlchemy ORM for database operations
- **Database**: SQLite as default with PostgreSQL support via environment configuration
- **Models**: Three main entities - Product, Order, and OrderItem with proper relationships
- **Session Management**: Flask sessions with configurable secret key
- **Proxy Support**: ProxyFix middleware for HTTPS URL generation

## Data Model Design
- **Product**: Stores auto parts with code, description, and price (7,905+ imported products)
- **Customer**: Stores customer names with creation timestamp and order relationships
- **Order**: Contains customer information, order number (auto-incremented starting from 1522), customer relationship, and timestamp
- **OrderItem**: Junction table linking orders to products with quantity and pricing information
- **Relationships**: Customer has many Orders, Order has many OrderItems, OrderItem belongs to Product and Order

## PDF Generation
- **Library**: ReportLab for creating professional order documents
- **Features**: Formatted order lists with company branding and itemized details
- **Output**: In-memory PDF generation with proper styling and table formatting

## Database Configuration
- **ORM**: SQLAlchemy with declarative base model
- **Connection Pooling**: Configured with pool recycling and pre-ping for reliability
- **Migration Strategy**: Auto-creation of tables on application startup
- **Sample Data**: Predefined product catalog initialization for new databases

# External Dependencies

## Python Packages
- **Flask**: Web application framework
- **Flask-SQLAlchemy**: Database ORM integration
- **ReportLab**: PDF document generation
- **Werkzeug**: WSGI utilities and middleware

## Frontend Libraries
- **Bootstrap 5**: CSS framework for responsive design
- **Font Awesome**: Icon library for UI elements

## Database Support
- **SQLite**: Default development database
- **PostgreSQL**: Production database support via DATABASE_URL environment variable

## Environment Configuration
- **SESSION_SECRET**: Flask session encryption key
- **DATABASE_URL**: Database connection string with fallback to SQLite