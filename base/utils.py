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

