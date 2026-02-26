"""
FastAPI application for CSV Schema Agent.
"""
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
from pathlib import Path
import tempfile
import shutil
from datetime import datetime

from agent import process_csv, agent, AgentDependencies
from schema import SCHEMAS

app = FastAPI(
    title="CSV Schema Agent API",
    description="AI-powered CSV validation and auto-correction",
    version="0.1.0"
)


# Request/Response Models
class ValidationRequest(BaseModel):
    """Request model for validation endpoint."""
    schema_name: str = "user"
    auto_correct: bool = False


class ValidationResponse(BaseModel):
    """Response model for validation results."""
    success: bool
    message: str
    errors: Optional[list[str]] = None
    warnings: Optional[list[str]] = None
    corrections_made: Optional[int] = None
    corrected_file_path: Optional[str] = None


class SchemaInfo(BaseModel):
    """Schema information model."""
    name: str
    fields: Dict[str, Any]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    version: str


# Endpoints
@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        timestamp=datetime.utcnow().isoformat(),
        version="0.1.0"
    )


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        timestamp=datetime.utcnow().isoformat(),
        version="0.1.0"
    )


@app.get("/schemas", response_model=list[SchemaInfo])
async def list_schemas():
    """List all available schemas."""
    schemas = []
    for name, schema_class in SCHEMAS.items():
        fields = {
            field_name: {
                "type": str(field_info.annotation),
                "required": field_info.is_required(),
                "description": field_info.description or ""
            }
            for field_name, field_info in schema_class.model_fields.items()
        }
        schemas.append(SchemaInfo(name=name, fields=fields))
    return schemas


@app.get("/schemas/{schema_name}", response_model=SchemaInfo)
async def get_schema(schema_name: str):
    """Get details for a specific schema."""
    schema_class = SCHEMAS.get(schema_name)
    if not schema_class:
        raise HTTPException(
            status_code=404,
            detail=f"Schema '{schema_name}' not found. Available: {list(SCHEMAS.keys())}"
        )
    
    fields = {
        field_name: {
            "type": str(field_info.annotation),
            "required": field_info.is_required(),
            "description": field_info.description or ""
        }
        for field_name, field_info in schema_class.model_fields.items()
    }
    
    return SchemaInfo(name=schema_name, fields=fields)


@app.post("/validate", response_model=ValidationResponse)
async def validate_csv(
    file: UploadFile = File(...),
    schema_name: str = Form("user"),
    auto_correct: bool = Form(False)
):
    """
    Validate a CSV file against a schema.
    
    Args:
        file: CSV file to validate
        schema_name: Name of the schema to validate against
        auto_correct: Whether to automatically correct errors
    
    Returns:
        Validation results with optional corrected file path
    """
    # Check if schema exists
    if schema_name not in SCHEMAS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown schema '{schema_name}'. Available: {list(SCHEMAS.keys())}"
        )
    
    # Save uploaded file to temp location
    with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
        shutil.copyfileobj(file.file, tmp_file)
        tmp_path = tmp_file.name
    
    try:
        if auto_correct:
            # Run full validation and correction
            result = await process_csv(tmp_path, schema_name=schema_name)
            
            # Check if corrected file was created
            corrected_path = tmp_path.replace('.csv', '_corrected.csv')
            if Path(corrected_path).exists():
                # Move to a more permanent location (or return as download)
                final_path = f"/tmp/corrected_{Path(file.filename).stem}_{datetime.utcnow().timestamp()}.csv"
                shutil.move(corrected_path, final_path)
                
                return ValidationResponse(
                    success=True,
                    message="Validation complete with auto-correction",
                    corrections_made=result.count("→"),  # Count corrections in result
                    corrected_file_path=final_path
                )
            else:
                return ValidationResponse(
                    success=True,
                    message="Validation complete - no corrections needed",
                    corrections_made=0
                )
        else:
            # Validation only
            deps = AgentDependencies(csv_path=tmp_path, schema_name=schema_name)
            prompt = """
            Read and validate the CSV file. Provide:
            1. List of all validation errors
            2. List of warnings (optional fields, extra columns)
            3. Summary of what would need to be corrected
            
            Format as:
            ERRORS: [list]
            WARNINGS: [list]
            SUMMARY: [text]
            """
            
            result = await agent.run(prompt, deps=deps)
            result_text = result.data
            
            # Parse result
            errors = []
            warnings = []
            if "ERRORS:" in result_text:
                errors_section = result_text.split("ERRORS:")[1].split("WARNINGS:")[0]
                errors = [e.strip() for e in errors_section.split("\n") if e.strip() and e.strip() != "[]"]
            
            if "WARNINGS:" in result_text:
                warnings_section = result_text.split("WARNINGS:")[1].split("SUMMARY:")[0]
                warnings = [w.strip() for w in warnings_section.split("\n") if w.strip() and w.strip() != "[]"]
            
            success = len(errors) == 0
            
            return ValidationResponse(
                success=success,
                message="Validation complete" if success else "Validation failed",
                errors=errors if errors else None,
                warnings=warnings if warnings else None
            )
    
    finally:
        # Cleanup temp file
        if Path(tmp_path).exists():
            Path(tmp_path).unlink()


@app.get("/download/{file_path:path}")
async def download_corrected(file_path: str):
    """
    Download a corrected CSV file.
    
    Args:
        file_path: Path to the corrected file
    
    Returns:
        File download response
    """
    if not Path(file_path).exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=Path(file_path).name,
        media_type="text/csv"
    )


@app.post("/analyze")
async def analyze_csv(
    file: UploadFile = File(...),
    schema_name: str = Form("user"),
    custom_prompt: Optional[str] = Form(None)
):
    """
    Run custom analysis on a CSV file using the agent.
    
    Args:
        file: CSV file to analyze
        schema_name: Schema to use for context
        custom_prompt: Custom prompt for the agent
    
    Returns:
        Agent's analysis results
    """
    if schema_name not in SCHEMAS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown schema '{schema_name}'"
        )
    
    # Save uploaded file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
        shutil.copyfileobj(file.file, tmp_file)
        tmp_path = tmp_file.name
    
    try:
        deps = AgentDependencies(csv_path=tmp_path, schema_name=schema_name)
        
        if custom_prompt:
            prompt = custom_prompt
        else:
            prompt = "Analyze this CSV file and provide insights about data quality and schema compliance."
        
        result = await agent.run(prompt, deps=deps)
        
        return JSONResponse(content={
            "success": True,
            "analysis": result.data
        })
    
    finally:
        if Path(tmp_path).exists():
            Path(tmp_path).unlink()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
