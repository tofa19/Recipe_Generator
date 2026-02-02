from django.core.management.base import BaseCommand
from recipes.models import Recipe, Ingredient
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Seed the database with pre-requisite recipes'

    def handle(self, *args, **options):
        self.stdout.write("Seeding recipes...")
        
        # Get or create a system user for these recipes
        system_user, created = User.objects.get_or_create(username='system_chef')
        if created:
            system_user.set_password('system_password_123')
            system_user.is_staff = True
            system_user.save()

        recipes_data = [
            {
                "title": "Classic Spaghetti Carbonara",
                "description": "A traditional Italian pasta dish made with eggs, cheese, pancetta, and pepper.",
                "instructions": "1. Cook pasta. 2. Fry pancetta. 3. Whisk eggs and cheese. 4. Mix everything together with some pasta water.",
                "prep_time": 10,
                "cook_time": 15,
                "servings": 2,
                "ingredients": [
                    {"name": "Spaghetti", "quantity": "200", "unit": "g"},
                    {"name": "Eggs", "quantity": "2", "unit": ""},
                    {"name": "Pancetta", "quantity": "100", "unit": "g"},
                    {"name": "Pecorino Romano", "quantity": "50", "unit": "g"}
                ]
            },
            {
                "title": "Chicken Tikka Masala",
                "description": "Chunks of roasted marinated chicken in a spiced curry sauce.",
                "instructions": "1. Marinate chicken. 2. Grill chicken. 3. Prepare sauce with tomatoes and spices. 4. Simmer chicken in sauce.",
                "prep_time": 20,
                "cook_time": 40,
                "servings": 4,
                "ingredients": [
                    {"name": "Chicken Breast", "quantity": "500", "unit": "g"},
                    {"name": "Yogurt", "quantity": "1", "unit": "cup"},
                    {"name": "Tomato Puree", "quantity": "400", "unit": "g"},
                    {"name": "Garam Masala", "quantity": "2", "unit": "tsp"}
                ]
            },
            {
                "title": "Guacamole",
                "description": "A fresh and creamy Mexican avocado dip.",
                "instructions": "1. Mash avocados. 2. Mix in onion, cilantro, and lime juice. 3. Season with salt.",
                "prep_time": 10,
                "cook_time": 0,
                "servings": 4,
                "ingredients": [
                    {"name": "Avocados", "quantity": "3", "unit": ""},
                    {"name": "Lime", "quantity": "1", "unit": ""},
                    {"name": "Onion", "quantity": "1/4", "unit": "cup"},
                    {"name": "Cilantro", "quantity": "2", "unit": "tbsp"}
                ]
            }
        ]

        for r_data in recipes_data:
            recipe, created = Recipe.objects.get_or_create(
                title=r_data["title"],
                defaults={
                    "author": system_user,
                    "description": r_data["description"],
                    "instructions": r_data["instructions"],
                    "prep_time": r_data["prep_time"],
                    "cook_time": r_data["cook_time"],
                    "servings": r_data["servings"]
                }
            )
            
            if created:
                for ing in r_data["ingredients"]:
                    Ingredient.objects.create(
                        recipe=recipe,
                        name=ing["name"],
                        quantity=ing["quantity"],
                        unit=ing["unit"]
                    )
                self.stdout.write(self.style.SUCCESS(f"Successfully added recipe: {recipe.title}"))
            else:
                self.stdout.write(self.style.WARNING(f"Recipe already exists: {recipe.title}"))
