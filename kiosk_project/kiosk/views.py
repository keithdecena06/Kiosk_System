from django.shortcuts import render, get_object_or_404, redirect
from .models import Card, Prescription, Medicine, Checkout, CheckoutMedicines
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

def waiting_page(request):
    if request.method == 'POST':
        uid = request.POST.get('uid')
        if uid:
            if Card.objects.filter(uid=uid).exists():
                return redirect(f'/pharmacy/?uid={uid}')
            else:
                return render(request, "kiosk/waiting.html", {'error': 'UID not registered. Please check your card.'})
    return render(request, "kiosk/waiting.html")

def pharmacy_page(request):
    uid = request.POST.get('uid') or request.GET.get('uid')
    if uid:
        try:
            card = Card.objects.get(uid=uid)
            prescription = Prescription.objects.get(card=card)
            rx_medicines = prescription.medicines.all()
            all_medicines = Medicine.objects.all()
            
            # Format medicines for JavaScript
            rx_meds_json = []
            for i, med in enumerate(rx_medicines, 1):
                rx_meds_json.append({
                    'id': f'rx{i}',
                    'medicine_id': med.id,
                    'name': med.name,
                    'form': med.form,
                    'type': med.type,
                    'price': float(med.price),
                    'box': 30
                })
            
            store_products_json = []
            for i, med in enumerate(all_medicines, 1):
                store_products_json.append({
                    'id': f'p{i}',
                    'medicine_id': med.id,
                    'name': med.name,
                    'sub': med.form,
                    'cat': med.category,
                    'price': float(med.price),
                    'emoji': '💊',
                    'box': 30
                })
            
            # prescription image (if uploaded in admin)
            rx_photos = []
            if hasattr(prescription, 'photo') and prescription.photo:
                rx_photos.append({'url': prescription.photo.url, 'label': 'Prescription'})
            
            return render(request, "kiosk/pharmacy.html", {
                'card': card,
                'uid': uid,
                'rx_meds': json.dumps(rx_meds_json),
                'store_products': json.dumps(store_products_json),
                'rx_photos': json.dumps(rx_photos),
                'has_prescription': True
            })
        except (Card.DoesNotExist, Prescription.DoesNotExist):
            return render(request, "kiosk/pharmacy.html", {
                'error': 'Invalid card or no prescription found.',
                'uid': uid
            })
    return render(request, "kiosk/pharmacy.html")

@csrf_exempt
def checkout(request):
    uid = request.POST.get('uid') or request.GET.get('uid')
    if request.method == 'POST':
        try:
            # Parse cart data from JSON body
            cart_data = json.loads(request.body)
            rx_items = cart_data.get('rx', [])
            store_items = cart_data.get('store', [])
            
            card = Card.objects.get(uid=uid)
            
            # Calculate total price
            total = 0
            checkout_items = []
            
            # Process prescription medicines
            for item in rx_items:
                medicine = Medicine.objects.get(id=item['medicine_id'])
                quantity = item['quantity']
                subtotal = float(medicine.price) * quantity
                total += subtotal
                checkout_items.append({
                    'medicine': medicine,
                    'quantity': quantity
                })
            
            # Process store products
            for item in store_items:
                medicine = Medicine.objects.get(id=item['medicine_id'])
                quantity = item['quantity']
                subtotal = float(medicine.price) * quantity
                total += subtotal
                checkout_items.append({
                    'medicine': medicine,
                    'quantity': quantity
                })
            
            # Create Checkout record
            checkout = Checkout.objects.create(card=card, total_price=total)
            
            # Create CheckoutMedicines records
            for item in checkout_items:
                CheckoutMedicines.objects.create(
                    checkout=checkout,
                    medicine=item['medicine'],
                    quantity=item['quantity']
                )
            
            return JsonResponse({'success': True, 'checkout_id': checkout.id})
            
        except Exception as e:
            print(f"Checkout error: {e}")  # For debugging
            return JsonResponse({'success': False, 'error': str(e)})
    
    # GET request - redirect to pharmacy page
    return redirect(f'/pharmacy/?uid={uid}')