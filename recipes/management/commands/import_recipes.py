import csv
import requests
import io
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from recipes.models import Recipe, Ingredient

class Command(BaseCommand):
    help = 'Import recipes from a CSV file on GitHub'

    def handle(self, *args, **options):
        url = "https://raw.githubusercontent.com/Sachinart/Indian-Recipe-API/master/IndianFoodDataset.csv"
        self.stdout.write(f"Downloading data from {url}...")
        
        response = requests.get(url)
        if response.status_code != 200:
            self.stderr.write("Failed to download the CSV file.")
            return

        # Use io.StringIO to read the content as a file
        csv_data = io.StringIO(response.content.decode('utf-8'))
        reader = csv.DictReader(csv_data)

        # Get or create a system user for these recipes
        admin_user = User.objects.filter(is_superuser=True).first()
        if not admin_user:
            admin_user = User.objects.create_user(username='system_chef', password='password123')
            self.stdout.write("Created system_chef user.")

        count = 0
        max_recipes = 150
        
        self.stdout.write("Starting import...")
        
        for row in reader:
            if count >= max_recipes:
                break
            
            try:
                # Map CSV columns to Recipe model
                title = row.get('RecipeName') or row.get('TranslatedRecipeName')
                description = f"A delicious {row.get('Cuisine', 'Indian')} {row.get('Course', 'dish')}. Diet: {row.get('Diet', 'General')}."
                instructions = row.get('TranslatedInstructions') or row.get('Instructions')
                prep_time = int(row.get('PrepTimeInMins', 0))
                cook_time = int(row.get('CookTimeInMins', 0))
                servings = int(row.get('Servings', 4))

                if not title or not instructions:
                    continue

                # Create Recipe
                recipe = Recipe.objects.create(
                    author=admin_user,
                    title=title,
                    description=description,
                    instructions=instructions,
                    prep_time=prep_time,
                    cook_time=cook_time,
                    servings=servings
                )

                # Handle Ingredients
                ingredients_str = row.get('TranslatedIngredients') or row.get('Ingredients', '')
                if ingredients_str:
                    # Split by comma, but be careful with commas inside quotes (csv module handles this in row, 
                    # but ingredients_str is a single string from the CSV)
                    # Actually, the CSV format for ingredients in this dataset is usually comma-separated.
                    ingredients_list = ingredients_str.split(',')
                    for ing in ingredients_list:
                        ing = ing.strip()
                        if ing:
                            # Try to separate quantity and name if possible, otherwise just put in name
                            # For simplicity, we'll put the whole string in 'name' if it's complex
                            Ingredient.objects.create(
                                recipe=recipe,
                                name=ing,
                                quantity="As required",
                                unit=""
                            )

                count += 1
                if count % 10 == 0:
                    self.stdout.write(f"Imported {count} recipes...")

            except Exception as e:
                self.stderr.write(f"Error importing recipe {count}: {e}")
                continue

        self.stdout.write(self.style.SUCCESS(f"Successfully imported {count} recipes!"))
