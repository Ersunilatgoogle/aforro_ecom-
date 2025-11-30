import random
from django.core.management.base import BaseCommand
from django.db import transaction
from faker import Faker

# Import models from their new location inside the 'apps' directory
from apps.products.models import Category, Product
from apps.stores.models import Store, Inventory

# Configuration constants to meet assignment requirements
NUM_CATEGORIES = 12 
NUM_STORES = 25     
NUM_PRODUCTS = 1500 
INVENTORY_PER_STORE = 350 # We ensure at least 350 products are stocked per store

class Command(BaseCommand):
    help = 'Generates dummy data for Categories, Products, Stores, and Inventory.'

    def handle(self, *args, **kwargs):
        self.stdout.write("--- Starting Data Seeding ---")

        # Clean existing data for a fresh start
        Category.objects.all().delete()
        Product.objects.all().delete()
        Store.objects.all().delete()
        Inventory.objects.all().delete()
        
        fake = Faker()
        
        try:
            with transaction.atomic():
                # --- 1. Create Categories ---
                self.stdout.write("Creating Categories...")
                category_names = [fake.unique.word().capitalize() for _ in range(NUM_CATEGORIES)]
                categories = [Category(name=name) for name in category_names]
                Category.objects.bulk_create(categories)
                categories = list(Category.objects.all())
                self.stdout.write(self.style.SUCCESS(f"Created {len(categories)} Categories."))

                # --- 2. Create Stores ---
                self.stdout.write("Creating Stores...")
                store_data = [
                    Store(name=f"{fake.company()} Store #{i+1}", location=fake.city()) 
                    for i in range(NUM_STORES)
                ]
                Store.objects.bulk_create(store_data)
                stores = list(Store.objects.all())
                self.stdout.write(self.style.SUCCESS(f"Created {len(stores)} Stores."))

                # --- 3. Create Products ---
                self.stdout.write("Creating Products...")
                product_data = [
                    Product(
                        title=fake.unique.sentence(nb_words=4).strip('.'),
                        price=round(random.uniform(1.0, 500.0), 2),
                        description=fake.text(max_nb_chars=200),
                        category=random.choice(categories)
                    )
                    for _ in range(NUM_PRODUCTS)
                ]
                Product.objects.bulk_create(product_data)
                products = list(Product.objects.all())
                self.stdout.write(self.style.SUCCESS(f"Created {len(products)} Products."))

                # --- 4. Create Inventory for Each Store ---
                self.stdout.write("Creating Inventory...")
                inventory_items = []
                
                # We need to ensure each store has enough unique products (INVENTORY_PER_STORE)
                if len(products) < INVENTORY_PER_STORE:
                    self.stdout.write(self.style.WARNING("Not enough total products to guarantee 350 unique products per store. Adjusting down."))
                    products_to_stock = products
                else:
                    products_to_stock = random.sample(products, INVENTORY_PER_STORE) # Select 350 unique products
                
                for store in stores:
                    # For simplicity, each store stocks the same subset of products 
                    # with randomized quantity.
                    for product in products_to_stock:
                        inventory_items.append(Inventory(
                            store=store,
                            product=product,
                            quantity=random.randint(10, 200) 
                        ))
                
                Inventory.objects.bulk_create(inventory_items)
                self.stdout.write(self.style.SUCCESS(f"Created {len(inventory_items)} Inventory rows."))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"An error occurred during seeding: {e}"))
            raise e

        self.stdout.write(self.style.SUCCESS('--- Phase 1 Models and Data Complete! ---'))