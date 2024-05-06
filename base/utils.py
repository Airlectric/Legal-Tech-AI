import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()


# Create an instance of the OpenAI class
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def get_completion(prompt, temperature=0, model='gpt-3.5-turbo'):
    messages = [{"role": "user", "content": prompt}]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature  # This is the degree of randomness of the model
    )
    return response.choices[0].message.content

def get_completion_from_messages(messages, model='gpt-3.5-turbo', temperature=0):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature  # This is the degree of randomness of the model
    )
    return response.choices[0].message.content


# my_app/utils.py

def get_legal_category(prompt):
    # Implement logic to determine the category of the legal issue
    # For demonstration purposes, let's assume simple keyword matching
    if "civil rights" in prompt.lower() or "constitution" in prompt.lower():
        return "civil_rights"
    elif "criminal" in prompt.lower():
        return "criminal_law"
    elif "property" in prompt.lower():
        return "property_rights"
    else:
        return None

def get_legal_advice(prompt, category):
    # Implement logic to provide legal advice based on the Ghana 1992 constitution
    # For demonstration purposes, let's provide generic advice
    if category == "civil_rights":
        return "Based on the Ghana 1992 constitution, citizens are guaranteed certain fundamental rights and freedoms."
    elif category == "criminal_law":
        return "Under Ghanaian law, crimes are categorized and punished accordingly."
    elif category == "property_rights":
        return "The Ghanaian constitution protects property rights of individuals and entities."
    else:
        return "Sorry, I couldn't determine the category of the legal issue. Please provide more information."
