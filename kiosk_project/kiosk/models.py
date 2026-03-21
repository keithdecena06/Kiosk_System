from django.db import models

class Medicine(models.Model):
    name = models.CharField(max_length=100)
    form = models.CharField(max_length=50)  # e.g., Tablet, Capsule
    price = models.DecimalField(max_digits=6, decimal_places=2)
    type = models.CharField(max_length=50)  # e.g., acute, maintenance
    category = models.CharField(max_length=50, choices=[
        ('vitamins', 'Vitamins'),
        ('skincare', 'Skincare'),
        ('first_aid', 'First Aid'),
        ('wellness', 'Wellness'),
    ], default='wellness')

    def __str__(self):
        return f"{self.name} ({self.form})"

class Card(models.Model):
    uid = models.CharField(max_length=50, unique=True)
    owner_name = models.CharField(max_length=100)

    def __str__(self):
        return self.uid

class Prescription(models.Model):
    card = models.OneToOneField(Card, on_delete=models.SET_NULL, null=True)
    medicines = models.ManyToManyField(Medicine)
    photo = models.ImageField(upload_to='prescriptions/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.card is None:
            return "Prescription (card deleted)"
        return f"Prescription for {self.card.owner_name}"

class CheckoutMedicines(models.Model):
    checkout = models.ForeignKey('Checkout', on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.quantity} x {self.medicine.name} in {self.checkout}"

class Checkout(models.Model):
    card = models.ForeignKey(Card, on_delete=models.SET_NULL, null=True)
    medicines = models.ManyToManyField(Medicine, through=CheckoutMedicines)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.card is None:
            return f"Checkout (card deleted) on {self.created_at}"
        return f"Checkout for {self.card.owner_name} on {self.created_at}"