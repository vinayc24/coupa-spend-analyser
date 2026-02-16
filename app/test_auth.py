import vertexai
from vertexai.generative_models import GenerativeModel
import google.api_core.exceptions

# Initialize
PROJECT_ID = "coupa-spend-ai"
LOCATION = "us-central1"

vertexai.init(project=PROJECT_ID, location=LOCATION)

# In 2026, gemini-1.5-flash is likely legacy. Use the current stable:
MODEL_NAME = "gemini-2.5-flash" 

model = GenerativeModel(MODEL_NAME)

try:
    print(f"Testing {MODEL_NAME} in {LOCATION}...")
    response = model.generate_content("Is the API active?")
    print("-" * 30)
    print(f"SUCCESS: {response.text}")
    print("-" * 30)
except google.api_core.exceptions.NotFound:
    print(f"ERROR: Model '{MODEL_NAME}' not found. Try 'gemini-1.5-flash-002' or check Model Garden.")
except google.api_core.exceptions.PermissionDenied:
    print("ERROR: Permission Denied. You may need to click 'Enable' in the Vertex AI Cloud Console UI.")
except Exception as e:
    print(f"AN UNKNOWN ERROR OCCURRED: {e}")