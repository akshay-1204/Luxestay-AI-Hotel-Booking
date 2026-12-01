from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.booking import Booking
from app.models.payment import Payment
from app.payments.razorpay_service import razorpay_service

class PaymentService:
    @staticmethod
    def create_advance_order(db: Session, booking_id: int) -> Dict[str, Any]:
        booking = db.get(Booking, booking_id)
        if not booking:
            raise ValueError(f"Booking {booking_id} not found.")

        # Calculate advance amount if not already recorded
        advance_amount = float(booking.advance_amount) if booking.advance_amount else float(booking.total_amount) * 0.20
        receipt = f"rcpt_bk_{booking.id}"

        order = razorpay_service.create_order(amount_in_rupees=advance_amount, receipt_id=receipt)

        # Record payment transaction in pending state
        payment = Payment(
            booking_id=booking.id,
            razorpay_order_id=order["id"],
            amount=advance_amount,
            payment_status="PENDING",
            payment_method="RAZORPAY"
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)

        return {
            "order_id": order["id"],
            "booking_id": booking.id,
            "amount": advance_amount,
            "currency": "INR",
            "key_id": razorpay_service.key_id
        }

    @staticmethod
    def verify_and_confirm_payment(
        db: Session,
        booking_id: int,
        razorpay_order_id: str,
        razorpay_payment_id: str,
        razorpay_signature: str
    ) -> Booking:
        booking = db.get(Booking, booking_id)
        if not booking:
            raise ValueError(f"Booking {booking_id} not found.")

        is_valid = razorpay_service.verify_payment_signature(
            order_id=razorpay_order_id,
            payment_id=razorpay_payment_id,
            signature=razorpay_signature
        )

        if not is_valid:
            raise ValueError("Payment signature verification failed.")

        # Find or create payment record
        payment = db.scalars(
            select(Payment).where(Payment.razorpay_order_id == razorpay_order_id)
        ).first()

        if not payment:
            payment = Payment(
                booking_id=booking.id,
                razorpay_order_id=razorpay_order_id,
                amount=float(booking.advance_amount or booking.total_amount * 0.20),
            )
            db.add(payment)

        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_signature = razorpay_signature
        payment.payment_status = "PAID"

        booking.status = "CONFIRMED"
        booking.payment_status = "PAID"
        db.commit()
        db.refresh(booking)
        return booking

    @staticmethod
    def process_webhook(db: Session, event_payload: Dict[str, Any]):
        event = event_payload.get("event")
        payload = event_payload.get("payload", {})
        if event == "payment.captured":
            payment_entity = payload.get("payment", {}).get("entity", {})
            order_id = payment_entity.get("order_id")
            payment_id = payment_entity.get("id")
            if order_id:
                payment = db.scalars(select(Payment).where(Payment.razorpay_order_id == order_id)).first()
                if payment:
                    payment.razorpay_payment_id = payment_id
                    payment.payment_status = "PAID"
                    booking = db.get(Booking, payment.booking_id)
                    if booking:
                        booking.status = "CONFIRMED"
                        booking.payment_status = "PAID"
                    db.commit()

payment_service = PaymentService()

