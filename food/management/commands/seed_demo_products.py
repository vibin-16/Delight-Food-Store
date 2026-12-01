from pathlib import Path
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from food.models import Product


class Command(BaseCommand):
    help = 'Add descriptions and sample products to the Delight catalogue.'

    existing_descriptions = {
        'kesar-dry petha 350gm': (
            'A classic North Indian sweet with a delicate kesar flavour and a soft, '
            'gently sweet bite. A lovely treat to share after a meal.'
        ),
        'calcutta meetha paan': (
            'A paan-inspired sweet with refreshing aromatic flavours and a smooth finish. '
            'A distinctive after-meal favourite.'
        ),
        'Dry peetha 350gm': (
            'A traditional dry petha sweet with a light texture and gentle sweetness, '
            'ready to enjoy or share with family and friends.'
        ),
        'Banarasi Meetha Paan': (
            'A Banarasi-inspired paan sweet with a refreshing aroma and a satisfyingly '
            'sweet finish.'
        ),
    }

    sample_products = [
        {
            'name': 'Mango Pickle',
            'description': 'A tangy, savoury pickle that adds a bold kick alongside rice, flatbreads, and everyday meals.',
            'price': '180.00',
            'image': 'col2.webp',
        },
        {
            'name': 'Date Cake',
            'description': 'A comforting tea-time cake with a rich date flavour, perfect for slicing and sharing.',
            'price': '220.00',
            'image': 'col3.webp',
        },
        {
            'name': 'Homestyle Lentil Bowl',
            'description': 'A hearty lentil dish with warming spices, made for a satisfying lunch or dinner.',
            'price': '199.00',
            'image': 'col4.webp',
        },
        {
            'name': 'Whole Spice Collection',
            'description': 'A colourful selection of aromatic spices to bring warmth and depth to home cooking.',
            'price': '250.00',
            'image': 'col5.webp',
        },
        {
            'name': 'Summer Sharbat',
            'description': 'A refreshing sharbat-style drink to mix and serve chilled on a warm day.',
            'price': '150.00',
            'image': 'col6.webp',
        },
    ]

    def handle(self, *args, **options):
        for name, description in self.existing_descriptions.items():
            product = Product.objects.filter(name=name).order_by('pk').first()
            if product:
                product.description = description
                product.save(update_fields=['description'])

        source_dir = Path(settings.BASE_DIR) / 'food' / 'static' / 'images'
        upload_dir = Path(settings.MEDIA_ROOT) / 'uploads' / 'product'
        upload_dir.mkdir(parents=True, exist_ok=True)
        created_count = 0

        for item in self.sample_products:
            image_name = f"sample_{item['image']}"
            source = source_dir / item['image']
            destination = upload_dir / image_name
            if not source.is_file():
                raise CommandError(f'Missing sample product image: {source}')
            shutil.copyfile(source, destination)

            product, created = Product.objects.get_or_create(
                name=item['name'],
                defaults={
                    'description': item['description'],
                    'price': item['price'],
                    'sale_price': '0.00',
                    'image': f'uploads/product/{image_name}',
                },
            )
            if created:
                created_count += 1
            else:
                product.description = item['description']
                product.save(update_fields=['description'])

        self.stdout.write(self.style.SUCCESS(
            f"Product descriptions updated; {created_count} sample products added."
        ))
