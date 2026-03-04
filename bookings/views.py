from django.shortcuts import render, redirect, get_object_or_404
from events.models import Event
from .models import Booking
from payments.views import stk_push


def book_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if request.method == "POST":
        quantity = int(request.POST['quantity'])
        phone = request.POST['phone']

        total_price = quantity * event.price

        booking = Booking.objects.create(
            user=request.user,
            event=event,
            quantity=quantity,
            total_price=total_price
        )

        stk_push(phone, total_price, booking.id)

        return redirect('dashboard')

    return render(request, 'book_event.html', {'event': event})
