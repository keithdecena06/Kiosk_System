from django.shortcuts import render

def waiting_page(request):
    return render(request, "kiosk/waiting.html")

def pharmacy_page(request):
    return render(request, "kiosk/pharmacy.html")