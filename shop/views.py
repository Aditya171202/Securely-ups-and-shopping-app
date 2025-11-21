from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse, HttpResponseBadRequest
import stripe
from .models import Transaction
from django.utils import timezone

stripe.api_key = settings.STRIPE_SECRET_KEY

# Fixed product list
PRODUCTS = [
    {'slug': 'smart-watch', 'name': 'Smart Watch', 'price_cents': 39900, 'description': 'Stylish smart watch'},
    {'slug': 'wireless-headphones', 'name': 'Wireless Headphones', 'price_cents': 59900, 'description': 'Noise-cancelling headphones'},
    {'slug': 'powerbank', 'name': 'Power Bank 10000mAh', 'price_cents': 129900, 'description': 'Portable power bank'},
    {'slug': 'smartphone-case', 'name': 'Phone Case', 'price_cents': 49900, 'description': 'Durable phone case'},
    {'slug': 'usb-cable', 'name': 'USB-C Cable', 'price_cents': 19900, 'description': 'Fast charging cable'},
]


def get_product_by_slug(slug):
    for p in PRODUCTS:
        if p['slug'] == slug:
            return p
    return None


@login_required(login_url='/accounts/login/')
def shop_index(request):
    """
    Display all available products.
    Loads template: shop_index.html
    """
    return render(request, "shop_index.html", {
        'products': PRODUCTS,
        'stripe_pk': settings.STRIPE_PUBLISHABLE_KEY,
    })


@login_required(login_url='/accounts/login/')
def product_detail(request, slug):
    """
    Display detailed product info.
    Loads template: shop_product_detail.html
    """
    product = get_product_by_slug(slug)
    if not product:
        return redirect("shop:index")

    return render(request, "shop_product_detail.html", {
        'product': product,
        'stripe_pk': settings.STRIPE_PUBLISHABLE_KEY,
    })


@login_required(login_url='/accounts/login/')
@require_POST
def create_checkout_session(request):
    """
    Creates Stripe Checkout session.
    Returns sessionId as JSON.
    """
    product_slug = request.POST.get('product_slug')
    product = get_product_by_slug(product_slug)

    if not product:
        return HttpResponseBadRequest("Invalid product")

    # Domain URL for redirects
    domain_url = request.build_absolute_uri('/').rstrip('/')

    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            mode='payment',

            line_items=[{
                'price_data': {
                    'currency': 'inr',
                    'product_data': {
                        'name': product['name'],
                    },
                    'unit_amount': product['price_cents'],
                },
                'quantity': 1,
            }],

            success_url=domain_url + '/shop/success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=domain_url + '/shop/',
            customer_email=request.user.email if request.user.email else None,
        )

        # Create pending transaction
        Transaction.objects.create(
            user=request.user,
            product_name=product['name'],
            amount_cents=product['price_cents'],
            currency='inr',
            stripe_session_id=checkout_session.id,
            paid=False
        )

        return JsonResponse({'sessionId': checkout_session.id})

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required(login_url='/accounts/login/')
def checkout_success(request):
    """
    Stripe success page.
    Verifies Stripe session and updates DB Transaction.
    Loads template: shop_success.html
    """
    session_id = request.GET.get('session_id')
    if not session_id:
        return redirect("shop:index")

    try:
        session = stripe.checkout.Session.retrieve(session_id)
        payment_intent_id = session.payment_intent

        # Fetch pending transaction
        try:
            tx = Transaction.objects.get(
                stripe_session_id=session.id,
                user=request.user
            )
        except Transaction.DoesNotExist:
            tx = None

        # Check payment status
        paid = False

        if payment_intent_id:
            payment_intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            paid = payment_intent.status == "succeeded"

        else:
            paid = session.get("payment_status") in ("paid", "complete")

        # Update transaction if found
        if tx:
            tx.stripe_payment_intent = payment_intent_id
            tx.paid = paid
            tx.timestamp = timezone.now()
            tx.save()

        return render(request, "shop_success.html", {
            'paid': paid,
            'session': session
        })

    except Exception as e:
        return render(request, "shop_success.html", {
            'paid': False,
            'error': str(e)
        })
