import requests
import re

# Define the API URL and API key
api_url = "https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
api_key = ""

# Input text (example from your conversation)
input_text = """
Alright, so here’s what we’re looking for in the bus ticketing app:

First off, we need to make sure users can easily check bus schedules and availability. This is key, as people want to know which buses are running on their preferred routes and at what times.

Next, we definitely want to include online seat selection. Users should be able to choose their seats from an interactive layout, so they know exactly where they’re sitting before booking.

Obviously, the core feature is the ticket booking process itself. This has to be smooth and user-friendly. Also, integrating a payment gateway is crucial — users should be able to pay via different methods, whether it’s credit cards, UPI, or mobile wallets.

We also need a user account system where passengers can log in, track their booking history, and manage any cancellations or changes they need to make.

On the admin side, we’ll need a panel that allows the bus operators to manage routes, bus schedules, and prices dynamically. They should be able to adjust these in real-time based on demand or other factors.

Lastly, notifications are important. The system should automatically send out SMS or email alerts for ticket bookings, cancellations, or any important updates like delays or changes in bus schedules.

We’re aiming for something user-friendly and efficient, and that’s the general scope of what we need.
"""

# Define the extract_requirements function
def extract_requirements(api_response, desired_requirements=7):
    # Check if the response is a list of dictionaries
    if isinstance(api_response, list):
        # Extract and join text if list items are dictionaries
        summary_text = ' '.join([item.get('summary_text', '') for item in api_response if isinstance(item, dict)])
    else:
        summary_text = api_response

    # Split the summary into sentences based on punctuation
    sentences = re.split(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s', summary_text)

    # Filter and format requirements to ensure conciseness
    formatted_requirements = ""
    requirement_number = 1
    for sentence in sentences:
        trimmed_sentence = sentence.strip()
        if trimmed_sentence:
            # Ensure each requirement is concise
            if len(trimmed_sentence) > 100:
                sub_requirements = re.split(r'(?:[\.\!]\s)', trimmed_sentence)
                for sub_req in sub_requirements:
                    if sub_req.strip():
                        formatted_requirements += f"Requirement {requirement_number}\n-> {sub_req.strip()}\n"
                        requirement_number += 1
                        if requirement_number > desired_requirements:
                            return formatted_requirements
            else:
                formatted_requirements += f"Requirement {requirement_number}\n-> {trimmed_sentence}\n"
                requirement_number += 1
                if requirement_number > desired_requirements:
                    return formatted_requirements

    return formatted_requirements

# Create the request payload with increased max_length and min_length
payload = {
    "inputs": input_text[:2048],  # Truncate to 2048 characters if needed
    "parameters": {
        "max_length": 500,  # Increase the maximum length of the summary
        "min_length": 200,  # Ensure the summary has a minimum length
        "do_sample": False  # Use greedy decoding for accuracy
    }
}

# Set the headers with the API key
headers = {
    'Authorization': f'Bearer {api_key}',
    'Content-Type': 'application/json'
}

# Make the API request
try:
    response = requests.post(api_url, headers=headers, json=payload)
    response.raise_for_status()  # Raise an error for HTTP error responses

    # Get the response from the API
    preprocessed_text = response.json()

    # Extract and format the requirements (target 7-10 outputs)
    structured_output = extract_requirements(preprocessed_text, desired_requirements=10)
    print(structured_output)
except requests.exceptions.RequestException as e:
    print(f"An error occurred: {e}")