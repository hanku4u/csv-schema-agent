"""
Example of how to integrate CSV Schema Agent into your own FastAPI app.
"""
from fastapi import FastAPI, UploadFile, File, Form
from pathlib import Path
import tempfile
import shutil

# Import the agent functions directly
from agent import process_csv, agent, AgentDependencies
from schema import SCHEMAS

# Your existing FastAPI app
app = FastAPI(title="My App with CSV Agent")


# Example 1: Simple validation endpoint
@app.post("/api/csv/validate")
async def validate_csv_simple(
    file: UploadFile = File(...),
    schema_name: str = Form("user")
):
    """Simple validation endpoint - just add to your existing app."""
    
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
    
    try:
        # Use the agent's full processing pipeline
        result = await process_csv(tmp_path, schema_name=schema_name)
        
        return {
            "success": True,
            "message": "Validation complete",
            "details": result
        }
    finally:
        Path(tmp_path).unlink()


# Example 2: Direct agent interaction with custom prompt
@app.post("/api/csv/custom-analysis")
async def custom_csv_analysis(
    file: UploadFile = File(...),
    prompt: str = Form(...)
):
    """Custom analysis using the agent directly."""
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
    
    try:
        deps = AgentDependencies(
            csv_path=tmp_path,
            schema_name='user'  # or make this configurable
        )
        
        # Run agent with your custom prompt
        result = await agent.run(prompt, deps=deps)
        
        return {
            "success": True,
            "analysis": result.data
        }
    finally:
        Path(tmp_path).unlink()


# Example 3: Sync function for integration with sync code
def validate_csv_sync(csv_path: str, schema_name: str = "user") -> dict:
    """
    Synchronous wrapper for use in non-async contexts.
    
    Usage in your sync FastAPI endpoints:
        from agent_integration import validate_csv_sync
        result = validate_csv_sync('file.csv', 'user')
    """
    import asyncio
    
    # Run the async function in a new event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        result = loop.run_until_complete(process_csv(csv_path, schema_name))
        return {"success": True, "result": result}
    finally:
        loop.close()


# Example 4: As a background task
from fastapi import BackgroundTasks

@app.post("/api/csv/validate-background")
async def validate_csv_background(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    schema_name: str = Form("user")
):
    """Validate CSV in the background and notify when done."""
    
    # Save file
    file_path = f"/tmp/{file.filename}"
    with open(file_path, 'wb') as f:
        shutil.copyfileobj(file.file, f)
    
    async def process_and_notify(path: str, schema: str):
        """Background task to process CSV."""
        result = await process_csv(path, schema_name=schema)
        # Here you could:
        # - Send a webhook
        # - Update a database
        # - Send an email/notification
        print(f"Processing complete for {path}")
        print(result)
        Path(path).unlink()  # Cleanup
    
    background_tasks.add_task(process_and_notify, file_path, schema_name)
    
    return {
        "message": "CSV validation queued",
        "file": file.filename
    }


# Example 5: Using the agent tools directly
from agent import read_csv, validate_schema, correct_csv

@app.post("/api/csv/step-by-step")
async def validate_step_by_step(
    file: UploadFile = File(...),
    schema_name: str = Form("user")
):
    """Step-by-step validation using individual tools."""
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
    
    try:
        deps = AgentDependencies(csv_path=tmp_path, schema_name=schema_name)
        
        # Step 1: Read the CSV
        csv_info = read_csv(deps)
        
        # Step 2: Validate against schema
        validation_report = validate_schema(deps)
        
        # Step 3: You decide whether to correct based on validation
        # (In real use, you might check validation_report content)
        
        return {
            "csv_info": csv_info,
            "validation": validation_report,
            "message": "Validation complete - call /correct endpoint to fix"
        }
    finally:
        Path(tmp_path).unlink()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
