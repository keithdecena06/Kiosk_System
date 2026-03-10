from django.shortcuts import render, get_object_or_404, redirect
from .models import Card, Prescription, Medicine, Checkout
import json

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

def checkout(request):
    uid = request.POST.get('uid') or request.GET.get('uid')
    if uid:
        try:
            card = Card.objects.get(uid=uid)
            prescription = Prescription.objects.get(card=card)
            medicines = prescription.medicines.all()
            total = sum(float(med.price) for med in medicines)
            
            # Create Checkout record
            checkout = Checkout.objects.create(card=card, total_price=total)
            checkout.medicines.add(*medicines)
            
            return render(request, "kiosk/thank_you.html", {'checkout': checkout})
        except Exception as e:
            print(f"Checkout error: {e}")  # For debugging
            return render(request, "kiosk/pharmacy.html", {'error': 'Error during checkout.'})
    return render(request, "kiosk/pharmacy.html")