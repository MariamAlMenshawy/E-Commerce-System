# E-Commerce System

A web-based E-Commerce application built using the Django framework (Python), HTML, CSS, Bootstrap, and PostgreSQL.
The project provides a complete online shopping experience, allowing users to browse products, manage their shopping cart, apply coupons, securely pay using Stripe Checkout, and track their orders.

## Features

### Authentication System
- **Secure Registration & Login:** Users can create an account and securely log in.
- **Custom User Model:** Authentication is based on email instead of username.
- **Profile Management:** Users can manage their shipping addresses and phone numbers.


### Product Management
* **Product Variants:** Products are available in different colors and sizes.
* **Category Browsing:** Products are organized by category.
* **Search & Filtering:** Search products by name and filter by category, color, size, and price range.
* **Stock Management:** Each product variant has its own inventory.


### Shopping Cart
* **Session-Persistent Cart:** Guests can add products to the cart before logging in, and their cart is merged after authentication.
* **Update & Remove Items:** Users can change quantities or remove products from the cart.
* **Automatic Price Calculation:** Subtotal is calculated dynamically.


### Order Management
* **Create Orders:** Convert cart items into an order.
* **Order Tracking:** Users can view their order history and order details.
* **Order Status Workflow:** Orders move through the following stages:
    * Pending
    * Paid
    * Shipped
    * Delivered


### Coupon System
* **Discount Coupons:** Apply percentage or fixed-amount coupons.
* **Expiration Date Validation**
* **Usage Limits Per User**
* **One Coupon Per Order**


### Payment System
* **Stripe Checkout Integration:** Secure online payments using Stripe Checkout Sessions.
* **Order Confirmation:** Orders are marked as paid only after successful payment.

## Technologies Used 
* ***Backend:*** Python & Django Framework.
* ***Frontend:*** HTML5, CSS3, and Bootstrap for responsive design.
* ***Database:*** PostgreSQL.
* ***Payment Gateway:*** Stripe Checkout.



## How to Run
1. Clone the repository to your local machine.
2. Ensure Python and Django are installed.
3. Install dependencies `pip install -r requirements.txt` .
4. Create a `.env` file and configure:
    * SECRET_KEY
    * STRIPE_PUBLIC_KEY
    * STRIPE_SECRET_KEY
    * Database credentials
5. Run `py manage.py migrate` to set up the database.
6. Create a superuser `py manage.py createsuperuser`.
7. Start the server using `py manage.py runserver` .
8. Open http://127.0.0.1:8000/ in your browser.



## Created By
[**Maryam Al Menshawy**](https://github.com/MariamAlMenshawy)

