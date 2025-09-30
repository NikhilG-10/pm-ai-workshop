import os
import json
import logging
import asyncio
from typing import Optional, Dict, Any
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Excuse Email Draft Tool",
    description="Generate professional excuse emails using Databricks Model Serving",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class ExcuseRequest(BaseModel):
    category: str = Field(..., description="Category of excuse")
    tone: str = Field(..., description="Tone of the email")
    seriousness: int = Field(..., ge=1, le=5, description="Seriousness level 1-5")
    recipient_name: str = Field(..., description="Name of the recipient")
    sender_name: str = Field(..., description="Name of the sender")
    eta_when: str = Field(..., description="ETA or when information")

class ExcuseResponse(BaseModel):
    subject: str
    body: str
    success: bool
    error: Optional[str] = None

# Environment Configuration
DATABRICKS_API_TOKEN = os.getenv("DATABRICKS_API_TOKEN")
DATABRICKS_ENDPOINT_URL = os.getenv(
    "DATABRICKS_ENDPOINT_URL", 
    "https://dbc-32cf6ae7-cf82.staging.cloud.databricks.com/serving-endpoints/databricks-gpt-oss-120b/invocations"
)
PORT = int(os.getenv("PORT", "8000"))
HOST = os.getenv("HOST", "0.0.0.0")

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response: {response.status_code}")
    return response

# Health check endpoints
@app.get("/health")
@app.get("/healthz")
@app.get("/ready")
@app.get("/ping")
async def health_check():
    """Health check endpoint for monitoring"""
    return {"status": "healthy", "service": "excuse-email-draft-tool"}

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return "# HELP excuse_tool_requests_total Total number of requests\n# TYPE excuse_tool_requests_total counter\nexcuse_tool_requests_total 0"

@app.get("/debug")
async def debug():
    """Debug endpoint to check environment configuration"""
    return {
        "databricks_token_configured": bool(DATABRICKS_API_TOKEN),
        "databricks_endpoint": DATABRICKS_ENDPOINT_URL,
        "port": PORT,
        "host": HOST,
        "environment": os.getenv("ENVIRONMENT", "development")
    }

# Main API endpoint
@app.post("/api/generate-excuse", response_model=ExcuseResponse)
async def generate_excuse(request: ExcuseRequest):
    """Generate an excuse email using Databricks Model Serving"""
    try:
        logger.info(f"Generating excuse for category: {request.category}, tone: {request.tone}")
        
        if not DATABRICKS_API_TOKEN:
            raise HTTPException(
                status_code=500, 
                detail="Databricks API token not configured"
            )
        
        # Create the prompt for the LLM
        prompt = create_excuse_prompt(request)
        
        # Call Databricks Model Serving
        response_data = await call_databricks_llm(prompt)
        
        # Parse the response
        excuse_data = parse_llm_response(response_data)
        
        return ExcuseResponse(
            subject=excuse_data["subject"],
            body=excuse_data["body"],
            success=True
        )
        
    except Exception as e:
        logger.error(f"Error generating excuse: {str(e)}")
        return ExcuseResponse(
            subject="",
            body="",
            success=False,
            error=str(e)
        )

def create_excuse_prompt(request: ExcuseRequest) -> str:
    """Create a structured prompt for the LLM"""
    
    # Map seriousness to descriptive text
    seriousness_map = {
        1: "very silly and humorous",
        2: "light and casual", 
        3: "balanced and professional",
        4: "serious and formal",
        5: "very serious and professional"
    }
    
    seriousness_desc = seriousness_map.get(request.seriousness, "balanced and professional")
    
    prompt = f"""You are an expert email writer. Generate a professional excuse email based on the following requirements:

Category: {request.category}
Tone: {request.tone}
Seriousness Level: {seriousness_desc} (scale 1-5, where 1=very silly, 5=very serious)
Recipient: {request.recipient_name}
Sender: {request.sender_name}
ETA/When: {request.eta_when}

Please generate an email that:
1. Has an appropriate subject line
2. Follows proper email format (greeting, body, sign-off)
3. Matches the specified tone and seriousness level
4. Is contextually appropriate for the category
5. Includes the ETA/when information naturally

Respond with a JSON object in this exact format:
{{
    "subject": "Your subject line here",
    "body": "Dear {request.recipient_name},\\n\\n[Email body with proper paragraphs]\\n\\nBest regards,\\n{request.sender_name}"
}}

Make sure the email is professional, appropriate, and matches the requested tone and seriousness level."""

    return prompt

async def call_databricks_llm(prompt: str) -> Dict[str, Any]:
    """Call Databricks Model Serving endpoint"""
    
    headers = {
        "Authorization": f"Bearer {DATABRICKS_API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Prepare the request payload
    payload = {
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": 1000,
        "temperature": 0.7
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                DATABRICKS_ENDPOINT_URL,
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error calling Databricks: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Databricks API error: {e.response.status_code}")
        except httpx.RequestError as e:
            logger.error(f"Request error calling Databricks: {str(e)}")
            raise Exception(f"Failed to connect to Databricks: {str(e)}")

def parse_llm_response(response_data: Dict[str, Any]) -> Dict[str, str]:
    """Parse the LLM response and extract subject and body"""
    
    try:
        # Try to extract content from different response formats
        content = None
        
        # OpenAI-style response
        if "choices" in response_data and len(response_data["choices"]) > 0:
            content = response_data["choices"][0].get("message", {}).get("content", "")
        
        # Databricks-style response
        elif "predictions" in response_data and len(response_data["predictions"]) > 0:
            content = response_data["predictions"][0]
        
        # Direct content
        elif "content" in response_data:
            content = response_data["content"]
        
        # Fallback to first string value
        else:
            for key, value in response_data.items():
                if isinstance(value, str) and len(value) > 50:
                    content = value
                    break
        
        if not content:
            raise Exception("No content found in LLM response")
        
        # Try to parse as JSON
        try:
            # Clean up the content if it has markdown formatting
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].strip()
            
            excuse_data = json.loads(content)
            
            if "subject" in excuse_data and "body" in excuse_data:
                return excuse_data
            else:
                raise Exception("Invalid JSON structure")
                
        except json.JSONDecodeError:
            # Fallback: create a simple email from the text
            lines = content.strip().split('\n')
            subject = lines[0] if lines else "Excuse Email"
            body = '\n'.join(lines[1:]) if len(lines) > 1 else content
            
            return {
                "subject": subject,
                "body": body
            }
            
    except Exception as e:
        logger.error(f"Error parsing LLM response: {str(e)}")
        # Ultimate fallback
        return {
            "subject": "Excuse Email",
            "body": "I apologize for the inconvenience. Please let me know if you have any questions.\n\nBest regards"
        }

# Static file serving for React app
def get_public_path():
    """Get the path to the public directory, handling different environments"""
    possible_paths = [
        Path(__file__).parent.parent / "public",
        Path("public"),
        Path("/app/public"),
        Path("/workspace/public")
    ]
    
    for path in possible_paths:
        if path.exists():
            logger.info(f"Serving static files from: {path}")
            return path
    
    logger.warning("Public directory not found, using current directory")
    return Path(__file__).parent.parent

public_path = get_public_path()

@app.get("/", response_class=HTMLResponse)
async def serve_react_app():
    """Serve the React application"""
    index_path = public_path / "index.html"
    
    if not index_path.exists():
        logger.error(f"index.html not found at {index_path}")
        raise HTTPException(status_code=404, detail="React app not found")
    
    return FileResponse(index_path)

# Mount static files
if public_path.exists():
    app.mount("/static", StaticFiles(directory=public_path), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT)

