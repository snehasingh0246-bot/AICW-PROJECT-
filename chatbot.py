
def get_chatbot_response(message):

    message = message.lower().strip()

    # Empty message
    if not message:
        return "Please enter a question so I can help you."

    # Medical concerns and professional guidance
    medical_keywords = [
        "pregnant", "pregnancy", "disease", "diabetes",
        "medication", "medicine", "eating disorder",
        "medical condition", "diagnosis", "treatment",
        "severe allergy", "allergic reaction"
    ]

    if any(word in message for word in medical_keywords):
        return (
            "I can provide only general wellness information, "
            "not medical advice or treatment. Please consult a "
            "qualified doctor or registered dietitian for "
            "guidance about your health concern."
        )

    # Greetings
    if any(word in message for word in ["hello", "hi", "hey"]):
        return (
            "Hello! Welcome to your Wellness Assistant. "
            "You can ask me about healthy eating, nutrition, "
            "hydration and simple exercises."
        )

    # Balanced nutrition
    elif any(word in message for word in [
        "balanced diet", "healthy diet", "nutrition"
    ]):
        return (
            "A balanced diet includes a variety of foods such "
            "as fruits, vegetables, whole grains, pulses and "
            "suitable protein sources. Try to include different "
            "food groups in your daily meals."
        )

    # Hydration
    elif any(word in message for word in [
        "water", "hydration", "drink"
    ]):
        return (
            "Staying hydrated is important for general wellness. "
            "Drink water regularly throughout the day and adjust "
            "your intake according to your activity and needs."
        )

    # Exercise
    elif any(word in message for word in [
        "exercise", "fitness", "workout", "physical activity"
    ]):
        return (
            "You can begin with comfortable activities such as "
            "walking, gentle stretching or beginner-friendly yoga. "
            "Choose activities suitable for your abilities and "
            "stop if you experience pain or dizziness."
        )

    # Budget-friendly food
    elif any(word in message for word in [
        "budget", "cheap", "affordable", "low cost"
    ]):
        return (
            "Affordable nutritious options include seasonal "
            "vegetables, fruits, lentils, chickpeas, rice and "
            "other locally available foods. Plan meals according "
            "to your preferences and budget."
        )

    # Default response
    else:
        return (
            "I'm here to help with general nutrition, healthy "
            "eating, hydration and simple fitness information. "
            "Please try asking a question related to these topics."
        )
