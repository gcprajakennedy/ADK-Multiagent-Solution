"""
Payment processing API endpoints
"""
from fastapi import APIRouter, HTTPException, Header
from typing import Optional
import logging
from datetime import datetime

from app.models.booking import PaymentRequest, PaymentResponse, PaymentStatus
from app.services.payment import payment_service
from app.services.firebase_service import FirebaseService

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize services
firebase_service = FirebaseService()

@router.post("/create-order")
async def create_payment_order(
    booking_id: str,
    authorization: Optional[str] = Header(None)
):
    """
    Create a Razorpay payment order for a booking (or mock order in development)
    """
    try:
        from app.services.payment import payment_service
        
        # Get booking first (allow without strict auth in dev mode)
        booking_data = await firebase_service.get_booking(booking_id)
        if not booking_data:
            raise HTTPException(status_code=404, detail="Booking not found")
        
        # Try to verify authentication, but don't fail in dev mode
        user_id = booking_data.get('user_id', 'anonymous')
        
        if authorization and authorization.startswith("Bearer "):
            try:
                token = authorization.split("Bearer ")[1]
                decoded_token = await firebase_service.verify_token(token)
                user_id = decoded_token['uid']
                
                # Verify user owns the booking (but don't fail in dev mode)
                if booking_data.get('user_id') != user_id:
                    logger.warning(f"⚠️  User mismatch in payment, but allowing in dev mode")
            except Exception as e:
                logger.warning(f"⚠️  Auth verification failed, proceeding in dev mode: {e}")
        
        # Create payment order (will be mock if payment_service.use_mock is True)
        order = await payment_service.create_order(
            amount=booking_data.get('total_amount'),
            currency="INR",
            receipt=f"booking_{booking_id}",
            notes={
                'booking_id': booking_id,
                'user_id': user_id
            }
        )
        
        # Update booking with order ID
        await firebase_service.update_booking(
            booking_id,
            {'razorpay_order_id': order['order_id']}
        )
        
        logger.info(f"✅ Payment order created: {order['order_id']} (mock: {payment_service.use_mock})")
        
        return {
            "success": True,
            "order_id": order['order_id'],
            "amount": order['amount'],
            "currency": order['currency'],
            "is_mock": payment_service.use_mock,  # Important: Tell frontend it's mock
            "key": "RAZORPAY_KEY_ID"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating payment order: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/verify", response_model=PaymentResponse)
async def verify_payment(
    payment_request: PaymentRequest,
    authorization: Optional[str] = Header(None)
):
    """
    Verify Razorpay payment signature and update booking
    """
    try:
        # Verify authentication
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Unauthorized")
        
        token = authorization.split("Bearer ")[1]
        decoded_token = await firebase_service.verify_token(token)
        user_id = decoded_token['uid']
        
        # Get booking
        booking_data = await firebase_service.get_booking(payment_request.booking_id)
        if not booking_data:
            raise HTTPException(status_code=404, detail="Booking not found")
        
        # Verify user owns the booking
        if booking_data.get('user_id') != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized")
        
        # Verify payment signature
        is_valid = await payment_service.verify_payment(
            payment_request.razorpay_order_id,
            payment_request.razorpay_payment_id,
            payment_request.razorpay_signature
        )
        
        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail="Invalid payment signature"
            )
        
        # Get payment details
        payment_details = await payment_service.get_payment_details(
            payment_request.razorpay_payment_id
        )
        
        # Update booking with payment information
        update_data = {
            'payment_status': PaymentStatus.SUCCESS,
            'razorpay_payment_id': payment_request.razorpay_payment_id,
            'razorpay_signature': payment_request.razorpay_signature,
            'payment_id': payment_details.get('payment_id'),
            'status': 'processing'  # Move to processing after payment
        }
        await firebase_service.update_booking(payment_request.booking_id, update_data)
        
        return PaymentResponse(
            success=True,
            message="Payment verified successfully",
            payment_id=payment_request.razorpay_payment_id,
            status=PaymentStatus.SUCCESS
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error verifying payment: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/mock-complete")
async def complete_mock_payment(order_id: str, booking_id: str, method: str = "upi"):
    """Complete a mock payment (development only)"""
    from app.services.payment import payment_service
    
    if not payment_service.use_mock:
        raise HTTPException(status_code=403, detail="Mock payments not enabled")
    
    try:
        logger.info(f"💳 Processing mock payment for booking {booking_id}")
        
        # Create mock payment
        payment = payment_service.create_mock_payment(order_id, method)
        
        # Update booking using firebase service
        update_data = {
            'payment_id': payment['id'],
            'payment_status': 'completed',
            'status': 'confirmed',
            'payment_method': method,
            'updated_at': datetime.utcnow().isoformat()
        }
        
        await firebase_service.update_booking(booking_id, update_data)
        
        logger.info(f"✅ Mock payment completed successfully for booking {booking_id}")
        
        return {
            "success": True,
            "message": "Mock payment completed",
            "payment_id": payment['id'],
            "booking_id": booking_id,
            "is_mock": True
        }
    except Exception as e:
        logger.error(f"❌ Mock payment failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/verify")
async def verify_payment(payment_data: dict):
    """Verify payment signature"""
    from app.services.payment import payment_service
    
    order_id = payment_data.get('order_id')
    payment_id = payment_data.get('payment_id')
    signature = payment_data.get('signature', 'mock_signature')
    booking_id = payment_data.get('booking_id')
    
    if not all([order_id, payment_id, booking_id]):
        raise HTTPException(status_code=400, detail="Missing required fields")
    
    try:
        # Verify payment signature
        is_valid = payment_service.verify_payment_signature(order_id, payment_id, signature)
        
        if is_valid:
            # Update booking status
            booking_ref = db.collection('bookings').document(booking_id)
            booking_ref.update({
                'payment_id': payment_id,
                'payment_status': 'completed',
                'status': 'confirmed',
                'updated_at': datetime.utcnow()
            })
            
            return {
                "success": True,
                "message": "Payment verified successfully",
                "booking_id": booking_id
            }
        else:
            raise HTTPException(status_code=400, detail="Invalid payment signature")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{booking_id}")
async def get_payment_status(booking_id: str):
    """Get payment status for a booking"""
    booking_ref = db.collection('bookings').document(booking_id)
    booking = booking_ref.get()
    
    if not booking.exists:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    booking_data = booking.to_dict()
    
    return {
        "success": True,
        "booking_id": booking_id,
        "payment_status": booking_data.get('payment_status', 'pending'),
        "payment_method": booking_data.get('payment_method'),
        "amount": booking_data.get('total_amount', 0)
    }

@router.post("/refund/{booking_id}")
async def refund_payment(
    booking_id: str,
    amount: Optional[float] = None,
    reason: Optional[str] = None,
    authorization: Optional[str] = Header(None)
):
    """
    Initiate a refund for a booking
    """
    try:
        # Verify authentication
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Unauthorized")
        
        token = authorization.split("Bearer ")[1]
        decoded_token = await firebase_service.verify_token(token)
        user_id = decoded_token['uid']
        
        # Get booking
        booking_data = await firebase_service.get_booking(booking_id)
        if not booking_data:
            raise HTTPException(status_code=404, detail="Booking not found")
        
        # Verify user owns the booking
        if booking_data.get('user_id') != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized")
        
        # Check if payment was successful
        if booking_data.get('payment_status') != PaymentStatus.SUCCESS:
            raise HTTPException(
                status_code=400,
                detail="Can only refund successful payments"
            )
        
        # Get payment ID
        payment_id = booking_data.get('razorpay_payment_id')
        if not payment_id:
            raise HTTPException(
                status_code=400,
                detail="Payment ID not found"
            )
        
        # Initiate refund
        refund = await payment_service.refund_payment(
            payment_id=payment_id,
            amount=amount,
            notes={'reason': reason or 'Customer requested refund'}
        )
        
        # Update booking
        update_data = {
            'payment_status': PaymentStatus.REFUNDED,
            'status': 'cancelled'
        }
        await firebase_service.update_booking(booking_id, update_data)
        
        return {
            "success": True,
            "message": "Refund initiated successfully",
            "refund_id": refund.get('refund_id'),
            "amount": refund.get('amount')
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing refund: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
        logger.error(f"Error getting payment status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
