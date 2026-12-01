import urllib.parse
import requests
from typing import List, Dict, Any

# Local offline database of staple foods (Indian & Global) with verified nutritional data
COMMON_FOODS_DB = [
    # Grains & Breads
    {"name": "Whole Wheat Roti / Chapati", "portion": "1 piece (35g)", "calories": 104, "protein_g": 3.1, "carbs_g": 20.2, "fat_g": 0.8, "fiber_g": 2.8},
    {"name": "Plain Paratha (Light Oil)", "portion": "1 paratha (60g)", "calories": 180, "protein_g": 4.2, "carbs_g": 26.5, "fat_g": 6.8, "fiber_g": 3.2},
    {"name": "Steamed White Basmati Rice", "portion": "1 cup cooked (150g)", "calories": 195, "protein_g": 4.1, "carbs_g": 43.0, "fat_g": 0.6, "fiber_g": 1.0},
    {"name": "Steamed Brown Rice", "portion": "1 cup cooked (150g)", "calories": 165, "protein_g": 3.8, "carbs_g": 35.0, "fat_g": 1.4, "fiber_g": 2.5},
    {"name": "Vegetable Moong Dal Khichdi", "portion": "1 bowl (200g)", "calories": 215, "protein_g": 8.5, "carbs_g": 36.0, "fat_g": 4.2, "fiber_g": 4.8},
    {"name": "Poha with Roasted Peanuts", "portion": "1 medium bowl (150g)", "calories": 240, "protein_g": 5.8, "carbs_g": 41.0, "fat_g": 6.2, "fiber_g": 3.0},
    {"name": "Vegetable Sooji Upma", "portion": "1 medium bowl (150g)", "calories": 190, "protein_g": 5.0, "carbs_g": 32.0, "fat_g": 4.8, "fiber_g": 2.5},
    {"name": "Rolled Oatmeal with Almonds & Milk", "portion": "1 bowl (40g oats + 150ml milk)", "calories": 260, "protein_g": 10.2, "carbs_g": 36.0, "fat_g": 7.5, "fiber_g": 4.5},
    {"name": "Idli with Sambar & Coconut Chutney", "portion": "2 idlis (100g) + sambar", "calories": 210, "protein_g": 6.5, "carbs_g": 36.0, "fat_g": 4.2, "fiber_g": 3.4},
    {"name": "Masala Dosa with Sambar", "portion": "1 dosa + 100ml sambar", "calories": 285, "protein_g": 7.0, "carbs_g": 44.0, "fat_g": 9.2, "fiber_g": 3.8},
    {"name": "Bajra Roti (Pearl Millet)", "portion": "1 medium (45g)", "calories": 115, "protein_g": 3.5, "carbs_g": 23.0, "fat_g": 1.2, "fiber_g": 3.6},
    {"name": "Ragi Roti / Mudde (Finger Millet)", "portion": "1 piece (45g)", "calories": 110, "protein_g": 2.8, "carbs_g": 24.0, "fat_g": 0.6, "fiber_g": 4.2},

    # Dals & Legumes
    {"name": "Yellow Dal Tadka (Toor / Moong)", "portion": "1 katori / bowl (150g)", "calories": 142, "protein_g": 7.5, "carbs_g": 21.0, "fat_g": 3.2, "fiber_g": 4.5},
    {"name": "Punjabi Rajma Masala (Kidney Beans)", "portion": "1 bowl (180g)", "calories": 195, "protein_g": 9.8, "carbs_g": 29.0, "fat_g": 4.5, "fiber_g": 6.2},
    {"name": "Chole Masala (Chickpeas)", "portion": "1 bowl (180g)", "calories": 220, "protein_g": 10.5, "carbs_g": 32.0, "fat_g": 5.8, "fiber_g": 7.0},
    {"name": "Dal Makhani (Black Lentils with Light Butter)", "portion": "1 bowl (180g)", "calories": 240, "protein_g": 9.0, "carbs_g": 26.0, "fat_g": 11.2, "fiber_g": 5.5},
    {"name": "South Indian Vegetable Sambar", "portion": "1 bowl (150ml)", "calories": 95, "protein_g": 4.2, "carbs_g": 16.0, "fat_g": 1.8, "fiber_g": 3.6},
    {"name": "Sprouted Moong Salad with Lemon", "portion": "1 cup (120g)", "calories": 125, "protein_g": 9.2, "carbs_g": 21.0, "fat_g": 0.8, "fiber_g": 5.4},
    {"name": "High-Protein Soya Chunks Curry", "portion": "1 bowl (150g)", "calories": 185, "protein_g": 22.0, "carbs_g": 14.0, "fat_g": 4.2, "fiber_g": 6.0},

    # Dairy & Vegetarian Proteins
    {"name": "Paneer Tikka / Grilled Paneer", "portion": "100g", "calories": 265, "protein_g": 18.3, "carbs_g": 4.1, "fat_g": 20.8, "fiber_g": 0.5},
    {"name": "Palak Paneer (Spinach Cottage Cheese)", "portion": "1 bowl (180g)", "calories": 220, "protein_g": 12.5, "carbs_g": 7.5, "fat_g": 15.5, "fiber_g": 3.8},
    {"name": "Paneer Bhurji with Onions & Capsicum", "portion": "1 bowl (150g)", "calories": 275, "protein_g": 16.8, "carbs_g": 6.2, "fat_g": 21.0, "fiber_g": 1.8},
    {"name": "Greek Yogurt / Thick Hung Curd", "portion": "1 cup (150g)", "calories": 95, "protein_g": 11.5, "carbs_g": 5.5, "fat_g": 3.0, "fiber_g": 0.0},
    {"name": "Plain Fresh Curd / Dahi", "portion": "1 katori (120g)", "calories": 82, "protein_g": 4.2, "carbs_g": 5.8, "fat_g": 4.5, "fiber_g": 0.0},
    {"name": "Tofu Sauté with Vegetables", "portion": "120g", "calories": 145, "protein_g": 14.0, "carbs_g": 5.2, "fat_g": 7.8, "fiber_g": 2.2},

    # Vegetables & Sabzi
    {"name": "Aloo Gobi Sabzi (Dry Cauliflower & Potato)", "portion": "1 katori (150g)", "calories": 135, "protein_g": 3.2, "carbs_g": 18.5, "fat_g": 5.5, "fiber_g": 3.8},
    {"name": "Bhindi Masala (Sautéed Okra)", "portion": "1 katori (140g)", "calories": 110, "protein_g": 2.8, "carbs_g": 12.0, "fat_g": 5.8, "fiber_g": 4.2},
    {"name": "Baingan Bharta (Roasted Eggplant)", "portion": "1 katori (150g)", "calories": 120, "protein_g": 2.5, "carbs_g": 11.0, "fat_g": 7.2, "fiber_g": 4.0},
    {"name": "Mixed Vegetable Curry (Carrots, Beans, Peas)", "portion": "1 katori (150g)", "calories": 125, "protein_g": 3.5, "carbs_g": 16.0, "fat_g": 5.2, "fiber_g": 4.5},
    {"name": "Green Garden Salad with Cucumber & Tomato", "portion": "1 large plate (150g)", "calories": 45, "protein_g": 1.8, "carbs_g": 8.5, "fat_g": 0.4, "fiber_g": 2.8},

    # Non-Veg & Eggs
    {"name": "Boiled Whole Eggs", "portion": "2 large eggs (100g)", "calories": 144, "protein_g": 12.6, "carbs_g": 0.8, "fat_g": 9.9, "fiber_g": 0.0},
    {"name": "Egg Whites (Boiled)", "portion": "3 egg whites (100g)", "calories": 52, "protein_g": 11.0, "carbs_g": 0.7, "fat_g": 0.2, "fiber_g": 0.0},
    {"name": "Indian Masala Egg Omelette", "portion": "2 eggs + onion, tomato", "calories": 185, "protein_g": 13.2, "carbs_g": 3.5, "fat_g": 13.0, "fiber_g": 0.6},
    {"name": "Grilled Chicken Breast (Herb Marinated)", "portion": "150g", "calories": 240, "protein_g": 45.0, "carbs_g": 0.5, "fat_g": 5.5, "fiber_g": 0.0},
    {"name": "Homestyle Chicken Curry (Tari)", "portion": "1 bowl with gravy (200g)", "calories": 260, "protein_g": 28.0, "carbs_g": 6.5, "fat_g": 13.8, "fiber_g": 1.5},
    {"name": "Grilled Fish / Fish Curry (Rohu / Salmon)", "portion": "150g", "calories": 210, "protein_g": 30.0, "carbs_g": 2.5, "fat_g": 8.8, "fiber_g": 0.5},
    {"name": "Whey Protein Isolate Shake in Water", "portion": "1 scoop (30g powder)", "calories": 118, "protein_g": 25.0, "carbs_g": 1.5, "fat_g": 1.0, "fiber_g": 0.5},

    # Fruits & Healthy Fats
    {"name": "Banana", "portion": "1 medium (118g)", "calories": 105, "protein_g": 1.3, "carbs_g": 27.0, "fat_g": 0.3, "fiber_g": 3.1},
    {"name": "Apple with Skin", "portion": "1 medium (150g)", "calories": 80, "protein_g": 0.5, "carbs_g": 21.0, "fat_g": 0.3, "fiber_g": 4.0},
    {"name": "Fresh Papaya Cubes", "portion": "1 bowl (150g)", "calories": 62, "protein_g": 0.9, "carbs_g": 15.0, "fat_g": 0.4, "fiber_g": 2.7},
    {"name": "Raw California Almonds", "portion": "12 almonds (15g)", "calories": 90, "protein_g": 3.2, "carbs_g": 3.1, "fat_g": 7.8, "fiber_g": 1.8},
    {"name": "Walnut Halves", "portion": "5 halves (15g)", "calories": 98, "protein_g": 2.3, "carbs_g": 2.1, "fat_g": 9.8, "fiber_g": 1.0},
    {"name": "Roasted Bengal Gram (Bhuna Chana)", "portion": "1 handful (30g)", "calories": 110, "protein_g": 6.2, "carbs_g": 18.0, "fat_g": 1.8, "fiber_g": 4.5},

    # Beverages & Snacks
    {"name": "Masala Chai with Milk & 1 tsp Sugar", "portion": "1 cup (150ml)", "calories": 75, "protein_g": 2.5, "carbs_g": 10.5, "fat_g": 2.6, "fiber_g": 0.0},
    {"name": "Masala Buttermilk (Chaas)", "portion": "1 glass (250ml)", "calories": 55, "protein_g": 3.2, "carbs_g": 5.0, "fat_g": 2.2, "fiber_g": 0.2},
    {"name": "Tender Coconut Water", "portion": "1 coconut (250ml)", "calories": 48, "protein_g": 1.8, "carbs_g": 9.0, "fat_g": 0.5, "fiber_g": 1.1},
    {"name": "Black Coffee / Green Tea (No Sugar)", "portion": "1 cup (200ml)", "calories": 4, "protein_g": 0.3, "carbs_g": 0.4, "fat_g": 0.1, "fiber_g": 0.0},
    {"name": "Vegetable Samosa (Deep Fried)", "portion": "1 piece (80g)", "calories": 250, "protein_g": 4.0, "carbs_g": 30.0, "fat_g": 13.0, "fiber_g": 2.0}
]

def search_food(query: str) -> List[Dict[str, Any]]:
    """
    Searches offline database of 50+ staple foods first, then falls back to Open Food Facts API.
    """
    clean_query = query.strip().lower()
    if not clean_query:
        return []
    
    # 1. First check local common foods by substring
    matches = [f for f in COMMON_FOODS_DB if clean_query in f["name"].lower()]
    if matches:
        return matches[:8]
        
    # Also check individual words
    words = clean_query.split()
    word_matches = []
    for f in COMMON_FOODS_DB:
        fname = f["name"].lower()
        if any(w in fname for w in words if len(w) > 2) and f not in word_matches:
            word_matches.append(f)
    if word_matches:
        return word_matches[:8]
        
    # 2. Try Open Food Facts public API (free, open source)
    try:
        url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={urllib.parse.quote(clean_query)}&search_simple=1&action=process&json=1&page_size=6"
        resp = requests.get(url, timeout=3.0)
        if resp.status_code == 200:
            data = resp.json()
            products = data.get("products", [])
            results = []
            for p in products[:6]:
                nutriments = p.get("nutriments", {})
                name = p.get("product_name", clean_query.title())
                cals = nutriments.get("energy-kcal_100g", nutriments.get("energy-kcal", 0.0))
                prot = nutriments.get("proteins_100g", nutriments.get("proteins", 0.0))
                carbs = nutriments.get("carbohydrates_100g", nutriments.get("carbohydrates", 0.0))
                fat = nutriments.get("fat_100g", nutriments.get("fat", 0.0))
                fiber = nutriments.get("fiber_100g", nutriments.get("fiber", 0.0))
                
                if name:
                    results.append({
                        "name": name,
                        "portion": "100g serving",
                        "calories": round(float(cals or 0), 1),
                        "protein_g": round(float(prot or 0), 1),
                        "carbs_g": round(float(carbs or 0), 1),
                        "fat_g": round(float(fat or 0), 1),
                        "fiber_g": round(float(fiber or 0), 1)
                    })
            if results:
                return results
    except Exception:
        pass
        
    return []
