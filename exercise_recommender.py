
def generate_exercise_plan(profile):

    # Retrieve saved profile information
    activity = profile["activity"].lower()
    schedule = profile["schedule"].lower()
    exercise_time = profile["exercise_time"]
    goal = profile["goal"].lower()

    # Exercise recommendations
    exercises = {
        "walking": {
            "name": "Walking",
            "description": "A comfortable walk to support daily movement."
        },
        "yoga": {
            "name": "Yoga and Stretching",
            "description": "Gentle yoga poses and stretching for flexibility."
        },
        "strength": {
            "name": "Strength Exercises",
            "description": "Basic bodyweight exercises such as wall push-ups and chair squats."
        },
        "cardio": {
            "name": "Light Cardio",
            "description": "Gentle marching, step-touch movements and low-impact activity."
        }
    }

    # Select exercises according to activity level
    if activity == "sedentary":
        selected_exercises = ["walking", "yoga"]

    elif activity == "light":
        selected_exercises = ["walking", "yoga", "cardio"]

    elif activity == "moderate":
        selected_exercises = ["walking", "yoga", "strength"]

    else:
        selected_exercises = ["walking", "strength", "cardio", "yoga"]

    # Adjust recommendations according to wellness goal
    if goal == "strength" and "strength" not in selected_exercises:
        selected_exercises.append("strength")

    elif goal == "fitness" and "cardio" not in selected_exercises:
        selected_exercises.append("cardio")

    # Set suggested duration based on available time
    duration_options = {
        "5-15": "5–15 minutes",
        "15-30": "15–30 minutes",
        "30-45": "30–45 minutes",
        "45+": "45+ minutes"
    }

    suggested_duration = duration_options.get(
        exercise_time, "5–15 minutes"
    )

    # Adapt activity suggestions to daily schedule
    schedule_tips = {
        "student": "Try short activity breaks between study sessions.",
        "working": "Consider a short walk or stretching break during the day.",
        "homemaker": "Fit gentle activities into convenient breaks in your routine.",
        "shift": "Choose a comfortable time around your shift and rest periods.",
        "other": "Choose a convenient time that fits your daily routine."
    }

    schedule_tip = schedule_tips.get(
        schedule, "Choose a convenient time for daily movement."
    )

    # Prepare final exercise plan
    exercise_plan = {
        "exercises": [exercises[key] for key in selected_exercises],
        "duration": suggested_duration,
        "schedule_tip": schedule_tip
    }

    return exercise_plan
