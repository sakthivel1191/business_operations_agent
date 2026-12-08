
import os
from dotenv import load_dotenv

load_dotenv()

MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", 8))
TOKEN_BUDGET = int(os.getenv("TOKEN_BUDGET", 10000))

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL")
