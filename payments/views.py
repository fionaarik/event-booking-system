import json

from django.http import JsonResponse
import requests
import base64
from datetime import datetime
from requests.auth import HTTPBasicAuth
from django.conf import settings
from .models import Payment
from bookings.models import Booking


CONSUMER_KEY = "O8bxZrRpe5HZHCSkB80U9KPvl3miDX3U6CYKYjPEXTSTH8Om"
CONSUMER_SECRET = "9FZUsxupLRHwCAtdheBzCNKeANpjjgmMtGAIbAIM7PhNoLa3OKNG5q8gAQHi0kuf"
BUSINESS_SHORT_CODE = "174379"
PASSKEY = "YOUR_PASSKEY"


def get_access_token():
    url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"

    response = requests.get(
        url,
        auth=HTTPBasicAuth(CONSUMER_KEY, CONSUMER_SECRET)
    )

    return response.json()['access_token']


def stk_push(phone, amount, booking_id):

    access_token = get_access_token()

    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    password = base64.b64encode(
        (BUSINESS_SHORT_CODE + PASSKEY + timestamp).encode()
    ).decode()

    url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    payload = {
        "BusinessShortCode": BUSINESS_SHORT_CODE,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": int(amount),
        "PartyA": phone,
        "PartyB": BUSINESS_SHORT_CODE,
        "PhoneNumber": phone,
        "CallBackURL": "https://yourdomain.com/payments/callback/",
        "AccountReference": "Event Ticket",
        "TransactionDesc": "Ticket Payment"
    }

    response = requests.post(url, json=payload, headers=headers)

    Payment.objects.create(
        booking_id=booking_id,
        phone_number=phone,
        amount=amount,
        status="Pending"
    )

    return response.json()
def mpesa_callback(request):
    data = json.loads(request.body)

    try:
        result = data['Body']['stkCallback']

        result_code = result['ResultCode']
        checkout_request_id = result['CheckoutRequestID']

        # You can match booking using AccountReference instead
        metadata = result.get('CallbackMetadata', {})
        
        if result_code == 0:
            # Payment Successful
            Payment.objects.filter(status="Pending").update(status="Paid")
            Booking.objects.filter(status="Pending").update(status="Paid")

    except Exception as e:
        print("Callback error:", e)

    return JsonResponse({"ResultCode": 0, "ResultDesc": "Accepted"})
