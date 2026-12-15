import random
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faker import Faker

from PCShop.models import Category, Manufacturer, Component, Order, OrderItem, PcBuild


class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker('ru_RU')

        categories = list(Category.objects.all())
        if not categories:
            for name in ['CPU', 'GPU', 'RAM', 'SSD', 'PSU', 'Case', 'Cooler', 'Motherboard']:
                categories.append(Category.objects.create(name=name))

        manufacturers = list(Manufacturer.objects.all())
        if not manufacturers:
            for name, country in [('ASUS', 'USA'), ('INTEL', 'USA'), ('AMD', 'USA'), ('MSI', 'TAIWAN')]:
                manufacturers.append(Manufacturer.objects.create(name=name, country=country))

        components = []
        for _ in range(1000):
            cat = random.choice(categories)
            manuf = random.choice(manufacturers)
            model_code = fake.bothify('??-####').upper()
            component = Component.objects.create(
                name=f'{manuf.name} {model_code}',
                category=cat,
                manufacturer=manuf,
                price=random.randint(1500, 150000),
                stock=random.randint(0, 100),
                description=fake.sentence(nb_words=6),
            )
            components.append(component)

        users = list(User.objects.all())
        statuses = ['Новый', 'В обработке', 'Оплачен', 'Доставлен', 'Отменён']

        orders = []
        for _ in range(1000):
            order = Order.objects.create(
                customer_name=fake.name(),
                customer_phone=fake.phone_number(),
                customer=random.choice(users) if users else None,
                status=random.choice(statuses),
                date=fake.date_between(start_date='-1y', end_date='today'),
                time=fake.time(),
            )
            orders.append(order)

        for _ in range(1000):
            product = random.choice(components)
            OrderItem.objects.create(
                order=random.choice(orders),
                product=product,
                quantity=random.randint(1, 5),
                price=product.price,
            )

        for i in range(50):
            build = PcBuild.objects.create(
                name=f'Сборка ПК #{i + 1} ({fake.word().capitalize()})',
            )
            build.product.set(random.sample(components, 4))