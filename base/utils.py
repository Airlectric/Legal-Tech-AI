# my_app/utils.py

from openai import OpenAI
import os
from dotenv import load_dotenv, find_dotenv

%env OPENAI_API_KEY=REDACTED_KEY

# Load environment variables from .env file
load_dotenv(find_dotenv())

# Retrieve the API key from the environment variable
api_key = os.getenv('OPENAI_API_KEY')

if api_key is None:
    raise ValueError("OPENAI_API_KEY environment variable is not set")

# Create an instance of the OpenAI class
client = OpenAI(api_key=api_key)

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
