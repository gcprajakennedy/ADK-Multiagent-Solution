"""
Payment Service
Handles payments through Razorpay or Mock Payment Service
"""
from typing import Dict, Any, Optional
import os
from datetime import datetime
from .mock_payment import mock_payment_service


class PaymentService:
    """Service for handling payments through Razorpay or Mock Payment"""
    
    def __init__(self, use_mock: bool = None):
        """
        Initialize payment service
        
        Args:
            use_mock: If True, use mock payments. If None, check environment variable
        """
        # Check if we should use mock payments
        if use_mock is None:
            use_mock = os.getenv('USE_MOCK_PAYMENTS', 'true').lower() == 'true'
        
        self.use_mock = use_mock
        
        if not use_mock:
            try:
                import razorpay
                # Initialize real Razorpay client
                self.client = razorpay.Client(
                    auth=(
                        os.getenv('RAZORPAY_KEY_ID'),
                        os.getenv('RAZORPAY_KEY_SECRET')
                    )
                )
                print("✅ Using real Razorpay payment service")
            except ImportError:
                print("⚠️  Razorpay not installed, falling back to mock payments")
                self.use_mock = True
                self.client = None
        else:
            # Use mock payment service
            self.client = None
            print("⚠️  Using MOCK payment service for development")
    
    def create_order(self, amount: float, currency: str = "INR", receipt: str = None) -> Dict[str, Any]:
        """
        Create a payment order
        
        Args:
            amount: Amount in base currency (will be converted to paise)
            currency: Currency code (default: INR)
            receipt: Receipt identifier
            
        Returns:
            Order object with id, amount, currency, etc.
        """
        # Convert amount to paise (smallest unit)
        amount_paise = int(amount * 100)
        
        if self.use_mock:
            return mock_payment_service.create_order(
                amount=amount_paise,
                currency=currency,
                receipt=receipt
            )
        else:
            data = {
                "amount": amount_paise,
                "currency": currency,
                "receipt": receipt or f"receipt_{int(datetime.utcnow().timestamp())}"
            }
            return self.client.order.create(data=data)
    
    def verify_payment_signature(
        self,
        order_id: str,
        payment_id: str,
        signature: str
    ) -> bool:
        """
        Verify payment signature
        
        Args:
            order_id: Order ID
            payment_id: Payment ID
            signature: Payment signature
            
        Returns:
            True if signature is valid
        """
        if self.use_mock:
            return mock_payment_service.verify_payment_signature(
                order_id, payment_id, signature
            )
        else:
            params_dict = {
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            }
            try:
                self.client.utility.verify_payment_signature(params_dict)
                return True
            except Exception:
                return False
    
    def capture_payment(self, payment_id: str, amount: float) -> Dict[str, Any]:
        """
        Capture a payment
        
        Args:
            payment_id: Payment ID to capture
            amount: Amount to capture
            
        Returns:
            Payment object
        """
        amount_paise = int(amount * 100)
        
        if self.use_mock:
            # In mock mode, we auto-capture payments
            return mock_payment_service.get_payment_status(payment_id)
        else:
            return self.client.payment.capture(payment_id, amount_paise)
    
    def get_payment_status(self, payment_id: str) -> Dict[str, Any]:
        """
        Get payment status
        
        Args:
            payment_id: Payment ID
            
        Returns:
            Payment object with status
        """
        if self.use_mock:
            return mock_payment_service.get_payment_status(payment_id)
        else:
            return self.client.payment.fetch(payment_id)
    
    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Refund a payment
        
        Args:
            payment_id: Payment ID to refund
            amount: Amount to refund (full refund if None)
            
        Returns:
            Refund object
        """
        if self.use_mock:
            amount_paise = int(amount * 100) if amount else None
            return mock_payment_service.refund_payment(payment_id, amount_paise)
        else:
            if amount:
                amount_paise = int(amount * 100)
                return self.client.payment.refund(payment_id, amount_paise)
            else:
                return self.client.payment.refund(payment_id)
    
    def create_mock_payment(self, order_id: str, method: str = "upi") -> Dict[str, Any]:
        """
        Create a mock successful payment (only works in mock mode)
        
        Args:
            order_id: Order ID to pay for
            method: Payment method
            
        Returns:
            Payment object
        """
        if not self.use_mock:
            raise ValueError("Mock payments only available in mock mode")
        
        return mock_payment_service.create_mock_payment(order_id, method)


# Global payment service instance
payment_service = PaymentService()
