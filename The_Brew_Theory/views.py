from django.shortcuts import render
from .models import Category
from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from .models import Order, OrderItem

def home(request):
    categories = Category.objects.prefetch_related('items').all()

    return render(request, 'The_Brew_Theory/home.html', {
        'categories': categories
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Category, MenuItem


def home(request):
    categories = Category.objects.prefetch_related('items').all()

    return render(request, 'The_Brew_Theory/home.html', {
        'categories': categories
    })


@require_POST
def add_to_cart(request, item_id):

    item = get_object_or_404(
        MenuItem,
        id=item_id,
        is_available=True
    )

    cart = request.session.get('cart', {})

    key = str(item.id)
    quantity = int(request.POST.get('quantity', 1))

    if quantity < 1 or quantity > 50:
        quantity = 1

    cart[key] = cart.get(key, 0) + quantity

    request.session['cart'] = cart

    return redirect('cart')


def cart(request):

    cart_data = request.session.get('cart', {})

    items = []
    total = 0

    for item_id, quantity in cart_data.items():

        try:
            food = MenuItem.objects.get(
                id=item_id,
                is_available=True
            )
        except MenuItem.DoesNotExist:
            continue

        subtotal = food.price * quantity

        items.append({
            'food': food,
            'quantity': quantity,
            'subtotal': subtotal
        })

        total += subtotal

    return render(request, 'The_Brew_Theory/cart.html', {
        'items': items,
        'total': total
    })


@require_POST
def update_cart(request, item_id):

    cart = request.session.get('cart', {})

    key = str(item_id)

    if key in cart:

        quantity = int(request.POST.get('quantity', 1))

        if 1 <= quantity <= 50:
            cart[key] = quantity
        else:
            cart.pop(key)

    request.session['cart'] = cart

    return redirect('cart')


@require_POST
def remove_from_cart(request, item_id):

    cart = request.session.get('cart', {})

    cart.pop(str(item_id), None)

    request.session['cart'] = cart

    return redirect('cart')


def checkout(request):

    cart_data = request.session.get('cart', {})

    if not cart_data:
        return redirect('home')

    items = []
    subtotal = Decimal('0.00')

    for item_id, quantity in cart_data.items():

        try:
            food = MenuItem.objects.get(
                id=item_id,
                is_available=True
            )
        except MenuItem.DoesNotExist:
            continue

        amount = food.price * quantity

        items.append({
            'food': food,
            'quantity': quantity,
            'subtotal': amount
        })

        subtotal += amount

    if not items:
        request.session['cart'] = {}
        return redirect('home')

    tax = (subtotal * Decimal('0.05')).quantize(
        Decimal('0.01')
    )

    grand_total = subtotal + tax

    if request.method == 'POST':

        name = request.POST.get('customer_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        order_type = request.POST.get('order_type', '')
        table_number = request.POST.get('table_number', '').strip()

        if not name or not phone or not phone.isdigit() or not 7 <= len(phone) <= 15:
            return render(request, 'The_Brew_Theory/checkout.html', {
                'items': items,
                'subtotal': subtotal,
                'tax': tax,
                'grand_total': grand_total,
                'error': 'Enter a valid name and phone number.'
            })

        if order_type not in ['Dine In', 'Takeaway']:
            return render(request, 'The_Brew_Theory/checkout.html', {
                'items': items,
                'subtotal': subtotal,
                'tax': tax,
                'grand_total': grand_total,
                'error': 'Please select a valid order type.'
            })

        if order_type == 'Dine In':
            if not table_number.isdigit() or int(table_number) < 1:
                return render(request, 'The_Brew_Theory/checkout.html', {
                    'items': items,
                    'subtotal': subtotal,
                    'tax': tax,
                    'grand_total': grand_total,
                    'error': 'Enter a valid table number.'
                })

        else:
            table_number = None

        with transaction.atomic():

            order = Order.objects.create(
                customer_name=name,
                phone=phone,
                order_type=order_type,
                table_number=table_number,
                total_amount=grand_total
            )

            for item in items:

                OrderItem.objects.create(
                    order=order,
                    menu_item=item['food'],
                    item_name=item['food'].name,
                    price=item['food'].price,
                    quantity=item['quantity']
                )

        request.session['cart'] = {}

        return redirect(
            'order_success',
            order_number=order.order_number
        )

    return render(request, 'The_Brew_Theory/checkout.html', {
        'items': items,
        'subtotal': subtotal,
        'tax': tax,
        'grand_total': grand_total
    })

from django.shortcuts import get_object_or_404

def order_success(request, order_number):

    order = get_object_or_404(
        Order.objects.prefetch_related('items'),
        order_number=order_number
    )

    subtotal = sum(
        (item.subtotal for item in order.items.all()),
        Decimal('0.00')
    )

    tax = order.total_amount - subtotal

    return render(
        request,
        'The_Brew_Theory/order_success.html',
        {
            'order': order,
            'subtotal': subtotal,
            'tax': tax
        }
    )