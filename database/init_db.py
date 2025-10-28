"""
Database initialization script with sample data
"""
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from datetime import datetime, timedelta
import json
from db import SessionLocal, User, Order, Ticket, init_db


def create_sample_data():
    """Create sample data for testing"""
    db = SessionLocal()

    try:
        print("🔨 Creating sample data...")

        # Create sample users
        users_data = [
            {"name": "John Doe", "email": "john.doe@example.com"},
            {"name": "Jane Smith", "email": "jane.smith@example.com"},
            {"name": "Bob Johnson", "email": "bob.johnson@example.com"},
            {"name": "Alice Williams", "email": "alice.williams@example.com"},
        ]

        users = []
        for user_data in users_data:
            # Check if user exists
            existing_user = db.query(User).filter(User.email == user_data["email"]).first()
            if not existing_user:
                user = User(**user_data)
                db.add(user)
                users.append(user)
            else:
                users.append(existing_user)

        db.commit()
        print(f"✅ Created {len(users)} users")

        # Create sample orders
        orders_data = [
            {
                "user_id": 1,
                "status": "delivered",
                "items": json.dumps([
                    {"name": "Wireless Headphones", "quantity": 1, "price": "$79.99"}
                ]),
                "total_amount": "$79.99",
                "shipping_address": "123 Main St, New York, NY 10001",
                "tracking_number": "TRK123456789",
                "created_at": datetime.utcnow() - timedelta(days=15),
                "estimated_delivery": datetime.utcnow() - timedelta(days=10)
            },
            {
                "user_id": 1,
                "status": "shipped",
                "items": json.dumps([
                    {"name": "Running Shoes", "quantity": 1, "price": "$120.00"},
                    {"name": "Sports Socks", "quantity": 2, "price": "$15.00"}
                ]),
                "total_amount": "$150.00",
                "shipping_address": "123 Main St, New York, NY 10001",
                "tracking_number": "TRK987654321",
                "created_at": datetime.utcnow() - timedelta(days=3),
                "estimated_delivery": datetime.utcnow() + timedelta(days=3)
            },
            {
                "user_id": 2,
                "status": "pending",
                "items": json.dumps([
                    {"name": "Laptop Stand", "quantity": 1, "price": "$45.00"}
                ]),
                "total_amount": "$45.00",
                "shipping_address": "456 Oak Ave, Los Angeles, CA 90001",
                "tracking_number": None,
                "created_at": datetime.utcnow() - timedelta(days=1),
                "estimated_delivery": datetime.utcnow() + timedelta(days=7)
            },
            {
                "user_id": 2,
                "status": "delivered",
                "items": json.dumps([
                    {"name": "Bluetooth Speaker", "quantity": 1, "price": "$89.99"}
                ]),
                "total_amount": "$89.99",
                "shipping_address": "456 Oak Ave, Los Angeles, CA 90001",
                "tracking_number": "TRK555666777",
                "created_at": datetime.utcnow() - timedelta(days=20),
                "estimated_delivery": datetime.utcnow() - timedelta(days=15)
            },
            {
                "user_id": 3,
                "status": "shipped",
                "items": json.dumps([
                    {"name": "Mechanical Keyboard", "quantity": 1, "price": "$150.00"}
                ]),
                "total_amount": "$150.00",
                "shipping_address": "789 Pine Rd, Chicago, IL 60601",
                "tracking_number": "TRK111222333",
                "created_at": datetime.utcnow() - timedelta(days=2),
                "estimated_delivery": datetime.utcnow() + timedelta(days=4)
            },
        ]

        orders = []
        for order_data in orders_data:
            # Check if order exists
            existing_order = db.query(Order).filter(
                Order.tracking_number == order_data.get("tracking_number")
            ).first() if order_data.get("tracking_number") else None

            if not existing_order:
                order = Order(**order_data)
                db.add(order)
                orders.append(order)

        db.commit()
        print(f"✅ Created {len(orders)} orders")

        # Create sample tickets
        tickets_data = [
            {
                "user_id": 1,
                "issue_description": "I want to change my shipping address for order #2",
                "status": "open",
                "priority": "high"
            },
            {
                "user_id": 2,
                "issue_description": "Product arrived damaged, requesting replacement",
                "status": "in_progress",
                "priority": "high"
            },
            {
                "user_id": 3,
                "issue_description": "Question about warranty coverage",
                "status": "open",
                "priority": "medium"
            },
        ]

        tickets = []
        for ticket_data in tickets_data:
            ticket = Ticket(**ticket_data)
            db.add(ticket)
            tickets.append(ticket)

        db.commit()
        print(f"✅ Created {len(tickets)} support tickets")

        print("\n📊 Database Summary:")
        print(f"  - Users: {db.query(User).count()}")
        print(f"  - Orders: {db.query(Order).count()}")
        print(f"  - Tickets: {db.query(Ticket).count()}")

        print("\n✨ Sample data created successfully!")

        # Print some example queries
        print("\n📝 Example Data:")
        print("\n--- User 1 Orders ---")
        user1_orders = db.query(Order).filter(Order.user_id == 1).all()
        for order in user1_orders:
            print(f"  Order #{order.order_id}: {order.status} - {order.items[:50]}...")

    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("🚀 Initializing database...")
    init_db()
    create_sample_data()
    print("\n✅ Database setup complete!")