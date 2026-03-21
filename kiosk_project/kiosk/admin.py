from django.contrib import admin
from django.utils.html import format_html
from .models import Card, Prescription, Medicine, Checkout

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name', 'form', 'price', 'type', 'category')

@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ('card', 'created_at', 'photo_display')
    readonly_fields = ('photo_display', 'created_at')
    fields = ('card', 'photo', 'medicines')

    def photo_display(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="max-height:200px;" />', obj.photo.url)
        return "(No image)"
    photo_display.short_description = 'Prescription Image'

    def delete_queryset(self, request, queryset):
        for obj in queryset:
            # Clear many-to-many entries first
            obj.medicines.clear()

            # Delete attached image file
            if obj.photo:
                obj.photo.delete(save=False)

            obj.delete()

@admin.register(Checkout)
class CheckoutAdmin(admin.ModelAdmin):
    list_display = ('card', 'total_price', 'created_at')
    list_filter = ('created_at',)
    date_hierarchy = 'created_at'

    def has_add_permission(self, request):
        return False

    def delete_queryset(self, request, queryset):
        for obj in queryset:
            obj.medicines.clear()
            obj.delete()

@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ('uid', 'owner_name')

    def delete_queryset(self, request, queryset):
        for obj in queryset:
            # Manually delete related prescriptions and checkouts to avoid CASCADE issues
            from .models import Prescription

            prescriptions = Prescription.objects.filter(card=obj)
            for prescription in prescriptions:
                prescription.medicines.clear()
                prescription.delete()

            for checkout in obj.checkout_set.all():
                checkout.medicines.clear()
                checkout.delete()

            obj.delete()