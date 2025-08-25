# Simulated form generation based on prompt

def generate_form_from_prompt(prompt):
    return {
        "title": "Client Satisfaction Survey",
        "description": "Please help us improve by answering a few questions.",
        "fields": [
            {"type": "text", "label": "Your Name"},
            {"type": "rating", "label": "Rate our service (1 to 5)"},
            {"type": "textarea", "label": "Suggestions for improvement?"}
        ]
    }
