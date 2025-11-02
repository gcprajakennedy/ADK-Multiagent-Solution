"""
Mock Payment Service
Simulates payment gateway for development/testing without requiring actual Razorpay setup
"""
import random
import string
from datetime import datetime
from typing import Dict, Any


class MockPaymentService:
    """Mock payment service that simulates Razorpay behavior"""
    
    def __init__(self):
        self.orders = {}
        self.payments = {}
    
    def create_order(self, amount: float, currency: str = "INR", receipt: str = None) -> Dict[str, Any]:
        """
        Simulate creating a payment order
        
        Args:
            amount: Amount in smallest currency unit (paise for INR)
            currency: Currency code
            receipt: Receipt identifier
            
        Returns:
            Mock order object
        """
        order_id = f"order_mock_{self._generate_id()}"
        
        order = {
            "id": order_id,
            "entity": "order",
            "amount": amount,
            "amount_paid": 0,
            "amount_due": amount,
            "currency": currency,
            "receipt": receipt or f"receipt_{self._generate_id(6)}",
            "status": "created",
            "attempts": 0,
            "created_at": int(datetime.utcnow().timestamp())
        }
        
        self.orders[order_id] = order
        return order
    
    def verify_payment_signature(self, order_id: str, payment_id: str, signature: str) -> bool:
        """
        Simulate payment signature verification
        In mock mode, we always return True for testing
        
        Args:
            order_id: Order ID
            payment_id: Payment ID
            signature: Payment signature
            
        Returns:
            Always True in mock mode
        """
        return True
    
    def create_mock_payment(self, order_id: str, method: str = "upi") -> Dict[str, Any]:
        """
        Create a mock successful payment
        
        Args:
            order_id: Order ID to pay for
            method: Payment method (upi, card, netbanking, etc.)
            
        Returns:
            Mock payment object
        """
        if order_id not in self.orders:
            raise ValueError(f"Order {order_id} not found")
        
        order = self.orders[order_id]
        payment_id = f"pay_mock_{self._generate_id()}"
        
        payment = {
            "id": payment_id,
            "entity": "payment",
            "amount": order["amount"],
            "currency": order["currency"],
            "status": "captured",
            "order_id": order_id,
            "method": method,
            "captured": True,
            "description": f"Payment for {order['receipt']}",
            "email": "test@example.com",
            "contact": "+919999999999",
            "created_at": int(datetime.utcnow().timestamp())
        }
        
        self.payments[payment_id] = payment
        
        # Update order
        order["status"] = "paid"
        order["amount_paid"] = order["amount"]
        order["amount_due"] = 0
        
        return payment
    
    def get_payment_status(self, payment_id: str) -> Dict[str, Any]:
        """
        Get payment status
        
        Args:
            payment_id: Payment ID
            
        Returns:
            Payment object
        """
        if payment_id not in self.payments:
            raise ValueError(f"Payment {payment_id} not found")
        
        return self.payments[payment_id]
    
    def refund_payment(self, payment_id: str, amount: float = None) -> Dict[str, Any]:
        """
        Simulate payment refund
        
        Args:
            payment_id: Payment ID to refund
            amount: Amount to refund (full refund if None)
            
        Returns:
            Mock refund object
        """
        if payment_id not in self.payments:
            raise ValueError(f"Payment {payment_id} not found")
        
        payment = self.payments[payment_id]
        refund_amount = amount or payment["amount"]
        refund_id = f"rfnd_mock_{self._generate_id()}"
        
        refund = {
            "id": refund_id,
            "entity": "refund",
            "amount": refund_amount,
            "currency": payment["currency"],
            "payment_id": payment_id,
            "status": "processed",
            "speed_requested": "normal",
            "speed_processed": "instant",
            "created_at": int(datetime.utcnow().timestamp())
        }
        
        # Update payment status
        payment["status"] = "refunded"
        payment["amount_refunded"] = refund_amount
        
        return refund
    
    def _generate_id(self, length: int = 14) -> str:
        """Generate random ID"""
        chars = string.ascii_uppercase + string.ascii_lowercase + string.digits
        return ''.join(random.choices(chars, k=length))


# Global mock payment service instance
mock_payment_service = MockPaymentService()
