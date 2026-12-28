from decimal import Decimal
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone
from store.models import Category, ContactMessage, Order, OrderItem, Product

class Command(BaseCommand):
    help = 'Crée les données de démonstration TechStore'

    def handle(self, *args, **kwargs):
        admin, _ = User.objects.get_or_create(username='admin', defaults={'email': 'admin@techstore.ma', 'is_staff': True, 'is_superuser': True})
        admin.is_staff = admin.is_superuser = True
        admin.set_password('admin123')
        admin.save()
        client, _ = User.objects.get_or_create(username='client', defaults={'first_name': 'Client', 'last_name': 'Démo', 'email': 'client@techstore.ma'})
        client.set_password('client123')
        client.save()

        cats = {}
        for name, icon, desc in [
            ('Smartphones', 'bi-phone', 'Téléphones performants pour tous les budgets.'),
            ('Ordinateurs', 'bi-laptop', 'PC portables pour travail, étude et gaming.'),
            ('Audio', 'bi-headphones', 'Casques, écouteurs et enceintes.'),
            ('Gaming', 'bi-controller', 'Accessoires pour une meilleure expérience de jeu.'),
            ('Accessoires', 'bi-usb-symbol', 'Chargeurs, claviers, souris et stockage.'),
        ]:
            cats[name], _ = Category.objects.get_or_create(name=name, defaults={'icon': icon, 'description': desc})

        data = [
            ('Samsung Galaxy S24', 'Samsung', 'TS-PH-001', 'Smartphones', 7999, 8499, 12, 'galaxy-s24.svg', True, 'Smartphone premium avec écran AMOLED, excellente autonomie et appareil photo intelligent.'),
            ('iPhone 15', 'Apple', 'TS-PH-002', 'Smartphones', 8999, 9499, 8, 'iphone-15.svg', True, 'iPhone moderne avec puce rapide, caméra avancée et USB-C.'),
            ('Xiaomi Redmi Note 13 Pro', 'Xiaomi', 'TS-PH-003', 'Smartphones', 3299, 3599, 18, 'redmi-note.svg', False, 'Excellent rapport qualité-prix avec écran fluide et charge rapide.'),
            ('Lenovo ThinkPad E14', 'Lenovo', 'TS-PC-001', 'Ordinateurs', 7499, 7999, 7, 'thinkpad.svg', True, 'Ordinateur professionnel robuste, clavier confortable et autonomie longue durée.'),
            ('ASUS TUF Gaming A15', 'ASUS', 'TS-PC-002', 'Ordinateurs', 10999, 11999, 4, 'asus-tuf.svg', True, 'PC gaming puissant avec refroidissement optimisé et écran 144 Hz.'),
            ('MacBook Air M3', 'Apple', 'TS-PC-003', 'Ordinateurs', 12999, 13999, 5, 'macbook.svg', True, 'Portable fin et silencieux, très performant pour la création et la productivité.'),
            ('Sony WH-1000XM5', 'Sony', 'TS-AU-001', 'Audio', 3499, 3899, 10, 'sony-headphones.svg', True, 'Casque sans fil avec réduction de bruit haut de gamme.'),
            ('JBL Flip 6', 'JBL', 'TS-AU-002', 'Audio', 1299, 1499, 14, 'jbl-flip.svg', False, 'Enceinte Bluetooth résistante à l’eau avec son puissant.'),
            ('Logitech G502 X', 'Logitech', 'TS-GM-001', 'Gaming', 799, 899, 20, 'g502.svg', False, 'Souris gaming précise, légère et personnalisable.'),
            ('Clavier mécanique Redragon K552', 'Redragon', 'TS-GM-002', 'Gaming', 549, 649, 16, 'keyboard.svg', False, 'Clavier mécanique compact avec rétroéclairage rouge.'),
            ('SSD Samsung T7 1To', 'Samsung', 'TS-AC-001', 'Accessoires', 1099, 1199, 11, 'ssd.svg', True, 'SSD externe rapide et compact pour sauvegarder vos données.'),
            ('Chargeur USB-C 65W', 'Baseus', 'TS-AC-002', 'Accessoires', 399, 449, 25, 'charger.svg', False, 'Chargeur compact GaN compatible téléphone et ordinateur portable.'),
        ]
        products = []
        for name, brand, sku, cat, price, old, stock, image, featured, desc in data:
            p, _ = Product.objects.update_or_create(sku=sku, defaults={
                'category': cats[cat], 'name': name, 'brand': brand, 'short_description': desc[:180],
                'description': desc + ' Produit garanti 12 mois avec livraison partout au Maroc.',
                'price': Decimal(str(price)), 'old_price': Decimal(str(old)), 'stock': stock,
                'image': f'img/products/{image}', 'featured': featured, 'is_active': True,
            })
            products.append(p)

        if not Order.objects.exists():
            orders_specs = [('TS-DEMO-001', 'delivered', Decimal('7598')), ('TS-DEMO-002', 'confirmed', Decimal('3548')), ('TS-DEMO-003', 'pending', Decimal('11448'))]
            for idx, (ref, status, total) in enumerate(orders_specs):
                order = Order.objects.create(user=client, reference=ref, full_name='Client Démo', email=client.email,
                    phone='0612345678', city='Casablanca', address='12 Rue de la Démo', status=status,
                    payment_method='cod', subtotal=total-Decimal('49'), shipping=Decimal('49'), total=total)
                p = products[idx]
                OrderItem.objects.create(order=order, product=p, product_name=p.name, price=p.price, quantity=1)
        ContactMessage.objects.get_or_create(email='demo@example.com', subject='Disponibilité produit', defaults={'name': 'Visiteur Démo', 'phone': '0600000000', 'message': 'Bonjour, ce produit sera-t-il bientôt disponible ?'})
        self.stdout.write(self.style.SUCCESS('Données démo prêtes. Admin: admin / admin123 | Client: client / client123'))
