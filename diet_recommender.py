

def generate_diet_plan(profile):

    diet = (profile["diet"] or "").lower()
    allergies = (profile["allergies"] or "").lower()
    goal = (profile["goal"] or "general").lower()

    weekly_budget = float(profile["budget"] or 0)
    daily_budget = weekly_budget / 7 if weekly_budget > 0 else 0

    # Meal database with ingredients and wellness tags
    meals = {
        "breakfast": [
            {
                "name": "Vegetable Poha",
                "type": "vegetarian",
                "foods": ["rice", "vegetables", "peanuts"],
                "goal_tags": ["balanced-diet", "energy", "general"],
                "cost": 25
            },
            {
                "name": "Oats with Banana",
                "type": "vegan",
                "foods": ["oats", "banana"],
                "goal_tags": ["balanced-diet", "energy", "fitness", "general"],
                "cost": 30
            },
            {
                "name": "Boiled Eggs with Toast",
                "type": "non-vegetarian",
                "foods": ["eggs", "wheat"],
                "goal_tags": ["fitness", "strength", "general"],
                "cost": 35
            },
            {
                "name": "Besan Chilla",
                "type": "vegan",
                "foods": ["gram flour"],
                "goal_tags": ["fitness", "strength", "balanced-diet"],
                "cost": 25
            },
        ],

        "lunch": [
            {
                "name": "Dal, Rice and Salad",
                "type": "vegan",
                "foods": ["lentils", "rice", "vegetables"],
                "goal_tags": ["balanced-diet", "energy", "fitness", "general"],
                "cost": 45
            },
            {
                "name": "Vegetable Pulao with Raita",
                "type": "vegetarian",
                "foods": ["rice", "milk"],
                "goal_tags": ["balanced-diet", "energy", "general"],
                "cost": 45
            },
            {
                "name": "Chicken Curry with Rice",
                "type": "non-vegetarian",
                "foods": ["chicken", "rice"],
                "goal_tags": ["fitness", "strength", "energy"],
                "cost": 80
            },
            {
                "name": "Chickpea Salad",
                "type": "vegan",
                "foods": ["chickpeas", "vegetables"],
                "goal_tags": ["balanced-diet", "fitness", "strength", "general"],
                "cost": 35
            },
        ],

        "snacks": [
            {
                "name": "Roasted Makhana",
                "type": "vegan",
                "foods": ["makhana"],
                "goal_tags": ["balanced-diet", "fitness", "general"],
                "cost": 25
            },
            {
                "name": "Fruit Bowl",
                "type": "vegan",
                "foods": ["fruits"],
                "goal_tags": ["balanced-diet", "energy", "general"],
                "cost": 35
            },
            {
                "name": "Boiled Eggs",
                "type": "non-vegetarian",
                "foods": ["eggs"],
                "goal_tags": ["fitness", "strength"],
                "cost": 20
            },
        ],

        "dinner": [
            {
                "name": "Vegetable Khichdi",
                "type": "vegan",
                "foods": ["rice", "lentils"],
                "goal_tags": ["balanced-diet", "energy", "general"],
                "cost": 35
            },
            {
                "name": "Paneer Bhurji with Roti",
                "type": "vegetarian",
                "foods": ["milk", "wheat"],
                "goal_tags": ["fitness", "strength", "balanced-diet"],
                "cost": 55
            },
            {
                "name": "Grilled Chicken with Vegetables",
                "type": "non-vegetarian",
                "foods": ["chicken", "vegetables"],
                "goal_tags": ["fitness", "strength", "general"],
                "cost": 90
            },
            {
                "name": "Tofu with Roti",
                "type": "vegan",
                "foods": ["soy", "wheat"],
                "goal_tags": ["fitness", "strength", "balanced-diet"],
                "cost": 60
            },
        ]
    }

    # Dietary preference rules
    diet_rules = {
        "vegetarian": ["vegetarian", "vegan"],
        "non-vegetarian": ["vegetarian", "vegan", "non-vegetarian"],
        "vegan": ["vegan"],
        "eggetarian": ["vegetarian", "vegan", "non-vegetarian"]
    }

    allowed_types = diet_rules.get(diet, ["vegan"])

    # Wellness goal rules
    goal_rules = {
        "balanced-diet": ["balanced-diet"],
        "fitness": ["fitness"],
        "energy": ["energy"],
        "strength": ["strength"],
        "general": ["general"]
    }

    preferred_tags = goal_rules.get(goal, ["general"])

    # Allergy aliases
    allergy_aliases = {
        "dairy": ["milk"],
        "milk": ["milk"],
        "gluten": ["wheat"],
        "wheat": ["wheat"],
        "peanut": ["peanuts"],
        "peanuts": ["peanuts"],
        "soy": ["soy"],
        "soya": ["soy"],
        "egg": ["eggs"],
        "eggs": ["eggs"]
    }

    # Read allergies entered by the user
    blocked_foods = [
        word.strip()
        for word in allergies.replace(" and ", ",").split(",")
        if word.strip() and word.strip() != "none"
    ]

    # Convert allergy names into ingredient names
    normalized_allergies = set()

    for allergy in blocked_foods:
        normalized_allergies.update(
            allergy_aliases.get(allergy, [allergy])
        )

    
    
    # Store suitable meal options for each meal category
    suitable_options = {}

    # Store the final seven-day meal plan
    weekly_plan = {}

    # Filter meals based on dietary preference and allergies
    for meal_type, options in meals.items():

        suitable_meals = []

        for meal in options:

            if meal["type"] not in allowed_types:
                continue

            # Exclude meals containing listed allergens
            if any(
                allergy in food or food in allergy
                for allergy in normalized_allergies
                for food in meal["foods"]
            ):
                continue

            suitable_meals.append(meal)

        # Prioritise meals matching the wellness goal
        goal_meals = [
            meal for meal in suitable_meals
            if any(tag in meal["goal_tags"] for tag in preferred_tags)
        ]

        suitable_options[meal_type] = (
            goal_meals if goal_meals else suitable_meals
        )

    # Days of the week
    days = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]

    # Generate meals for all seven days
    for day_index, day in enumerate(days):

        daily_plan = {}

        for meal_type, options in suitable_options.items():

            if options:
                selected_meal = options[day_index % len(options)]
            else:
                selected_meal = {
                    "name": "No suitable option found",
                    "cost": 0
                }

            daily_plan[meal_type] = selected_meal

        daily_plan["daily_total"] = sum(
            meal["cost"] for meal in daily_plan.values()
        )

        weekly_plan[day] = daily_plan

    # Calculate estimated weekly cost
    weekly_total = sum(
        day_plan["daily_total"]
        for day_plan in weekly_plan.values()
    )

    # Keep the first day's information for the existing website
    diet_plan = dict(weekly_plan["Monday"])

    # Add weekly budget information
    diet_plan["weekly_plan"] = weekly_plan
    diet_plan["weekly_total"] = weekly_total
    diet_plan["weekly_budget"] = weekly_budget
    diet_plan["within_weekly_budget"] = (
        weekly_total <= weekly_budget if weekly_budget > 0 else None
    )

    # Preserve daily budget information
    diet_plan["daily_budget"] = round(daily_budget, 2)
    diet_plan["within_budget"] = (
        diet_plan["daily_total"] <= daily_budget
        if daily_budget > 0 else None
    )

    return diet_plan

