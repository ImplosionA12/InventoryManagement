# Inventory Management System (IMS)

A simple and efficient web-based inventory management system built with Python Flask, featuring user authentication, product management, stock tracking, and comprehensive reporting.

## Features

### 🔐 Authentication System
- **Admin Role**: Full access to all features including product management
- **Staff Role**: Limited access - can manage stock but cannot delete products
- Secure login with password hashing
- Session management

### 📊 Dashboard
- Real-time statistics (total products, total stock count)
- Low stock alerts (products with quantity < 5)
- Quick action buttons for common tasks
- Role-based navigation

### 📦 Product Management (Admin Only)
- Add new products with categories, prices, and quantities
- Edit existing product information
- Delete products from inventory
- Product categorization system

### 📈 Stock Management
- **Stock In**: Add inventory to existing products
- **Stock Out**: Remove inventory from products
- Transaction history tracking
- Automatic stock validation (prevents negative stock)

### 📋 Reports
- Current stock report with total inventory value
- Transaction history with filtering capabilities
- Summary statistics and analytics
- Export-ready data tables

### 🎨 User Interface
- Responsive Bootstrap design
- Modern and clean interface
- Mobile-friendly navigation
- Intuitive user experience

## Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite (auto-created on first run)
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Icons**: Font Awesome
- **Authentication**: Werkzeug Security

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/ImplosionA12/InventoryManagement.git
   cd InventoryManagement
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   - Open your web browser
   - Navigate to `http://localhost:5000`
   - Use the demo accounts below to login

### Demo Accounts

| Role  | Username | Password |
|-------|----------|----------|
| Admin | admin    | admin123 |
| Staff | staff    | staff123 |

## Project Structure

```
InventoryManagement/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── inventory.db          # SQLite database (auto-created)
├── templates/            # HTML templates
│   ├── base.html         # Base template with navigation
│   ├── login.html        # Login page
│   ├── dashboard.html    # Main dashboard
│   ├── products.html     # Product listing
│   ├── add_product.html  # Add new product
│   ├── edit_product.html # Edit existing product
│   ├── transactions.html # Transaction history
│   ├── stock_in.html     # Stock in form
│   ├── stock_out.html    # Stock out form
│   └── reports.html      # Reports and analytics
└── static/               # Static files (CSS, JS, images)
```

## Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `password_hash`: Hashed password
- `role`: User role (admin/staff)

### Products Table
- `id`: Primary key
- `name`: Product name
- `category`: Product category
- `price`: Product price
- `quantity`: Current stock quantity

### Transactions Table
- `id`: Primary key
- `product_id`: Foreign key to products
- `type`: Transaction type (IN/OUT)
- `quantity`: Quantity changed
- `date`: Transaction timestamp
- `user_id`: Foreign key to users

## Usage Guide

### For Administrators

1. **Login** with admin credentials
2. **Add Products**: Navigate to Products → Add Product
3. **Manage Inventory**: Use Stock In/Out for inventory adjustments
4. **View Reports**: Access comprehensive reports and analytics
5. **User Management**: Full access to all system features

### For Staff Members

1. **Login** with staff credentials
2. **View Products**: Browse current inventory
3. **Stock Management**: Add or remove stock as needed
4. **Transaction History**: View all stock movements
5. **Reports**: Access current stock and transaction reports

## Key Features Explained

### Low Stock Alerts
- Automatically identifies products with quantity < 5
- Displayed prominently on dashboard
- Color-coded status indicators throughout the system

### Transaction Tracking
- Every stock movement is recorded
- Includes user information and timestamps
- Supports filtering and reporting

### Role-Based Access Control
- Admin users have full system access
- Staff users have limited access (cannot delete products)
- Secure session management

### Responsive Design
- Works on desktop, tablet, and mobile devices
- Bootstrap-based responsive layout
- Touch-friendly interface elements

## Development

### Adding New Features

1. **Database Changes**: Modify the `init_db()` function in `app.py`
2. **New Routes**: Add new Flask routes with appropriate decorators
3. **Templates**: Create new HTML templates in the `templates/` folder
4. **Styling**: Use Bootstrap classes for consistent styling

### Security Considerations

- Passwords are hashed using Werkzeug's security functions
- SQL injection protection through parameterized queries
- Session-based authentication
- Role-based access control

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

For support, email your-email@example.com or create an issue in the GitHub repository.

## Changelog

### Version 1.0.0
- Initial release
- Complete inventory management system
- User authentication with role-based access
- Product and stock management
- Comprehensive reporting system
- Responsive web interface

---

**Note**: This is a demo application. For production use, consider implementing additional security measures, data validation, and backup strategies.
