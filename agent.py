"""
CSV Schema Validation Agent using Pydantic AI.
"""
import os
import pandas as pd
from pathlib import Path
from typing import Optional
from pydantic import BaseModel
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIModel
from openai import OpenAI
from dotenv import load_dotenv
from schema import SCHEMAS

# Load environment variables
load_dotenv()


class AgentDependencies(BaseModel):
    """Dependencies passed to agent tools."""
    csv_path: Optional[str] = None
    schema_name: str = 'user'


def create_custom_openai_client() -> OpenAI:
    """
    Create an OpenAI client with custom headers.
    """
    custom_header_name = os.getenv('CUSTOM_HEADER_NAME', 'X-Custom-Header')
    custom_header_value = os.getenv('CUSTOM_HEADER_VALUE', '')
    
    client = OpenAI(
        api_key=os.getenv('OPENAI_API_KEY'),
        base_url=os.getenv('OPENAI_API_BASE'),
        default_headers={
            custom_header_name: custom_header_value,
        }
    )
    return client


# Create custom model with our client
custom_client = create_custom_openai_client()
model = OpenAIModel('gpt-4o-mini', openai_client=custom_client)

# Create the agent
agent = Agent(
    model=model,
    deps_type=AgentDependencies,
    system_prompt="""You are a CSV schema validation and correction expert.

Your job is to:
1. Read CSV files and analyze their structure
2. Compare them against expected Pydantic schemas
3. Identify type mismatches, missing columns, or invalid data
4. Infer what changes should be made to match the schema
5. Make those corrections automatically

When correcting data:
- Convert data types appropriately (e.g., "123" to 123 for integers)
- Parse dates in various formats to ISO format (YYYY-MM-DD)
- Normalize boolean values ("yes"/"no", "true"/"false", "1"/"0")
- Clean string data (strip whitespace, fix casing if needed)
- Fill missing required fields with reasonable defaults when possible
- Report any corrections made clearly

Be thorough and precise in your analysis."""
)


@agent.tool
def read_csv(ctx: RunContext[AgentDependencies]) -> str:
    """
    Read a CSV file and return its contents as a string with schema info.
    
    Returns:
        A formatted string with the CSV data and current schema info.
    """
    csv_path = ctx.deps.csv_path
    schema_name = ctx.deps.schema_name
    
    if not csv_path:
        return "Error: No CSV path provided"
    
    if not Path(csv_path).exists():
        return f"Error: File not found at {csv_path}"
    
    try:
        df = pd.read_csv(csv_path)
        
        # Get schema info
        schema_class = SCHEMAS.get(schema_name)
        if not schema_class:
            return f"Error: Unknown schema '{schema_name}'. Available schemas: {list(SCHEMAS.keys())}"
        
        schema_fields = schema_class.model_fields
        expected_columns = list(schema_fields.keys())
        expected_types = {
            field: info.annotation.__name__ if hasattr(info.annotation, '__name__') else str(info.annotation)
            for field, info in schema_fields.items()
        }
        
        # Format output
        output = [
            f"CSV File: {csv_path}",
            f"Schema: {schema_name}",
            f"Rows: {len(df)}",
            f"Columns: {list(df.columns)}",
            "",
            "Expected Schema:",
        ]
        
        for col, typ in expected_types.items():
            required = "" if schema_fields[col].is_required() else " (optional)"
            output.append(f"  - {col}: {typ}{required}")
        
        output.append("\nActual Data Types:")
        for col, dtype in df.dtypes.items():
            output.append(f"  - {col}: {dtype}")
        
        output.append("\nFirst 5 rows:")
        output.append(df.head().to_string())
        
        output.append("\nData Summary:")
        output.append(df.describe(include='all').to_string())
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error reading CSV: {str(e)}"


@agent.tool
def validate_schema(ctx: RunContext[AgentDependencies]) -> str:
    """
    Validate CSV data against the expected schema.
    
    Returns:
        A detailed validation report with all errors and warnings.
    """
    csv_path = ctx.deps.csv_path
    schema_name = ctx.deps.schema_name
    
    if not csv_path or not Path(csv_path).exists():
        return "Error: CSV file not accessible"
    
    schema_class = SCHEMAS.get(schema_name)
    if not schema_class:
        return f"Error: Unknown schema '{schema_name}'"
    
    try:
        df = pd.read_csv(csv_path)
        errors = []
        warnings = []
        
        # Check for missing columns
        expected_cols = set(schema_class.model_fields.keys())
        actual_cols = set(df.columns)
        missing_cols = expected_cols - actual_cols
        extra_cols = actual_cols - expected_cols
        
        if missing_cols:
            errors.append(f"Missing columns: {list(missing_cols)}")
        if extra_cols:
            warnings.append(f"Extra columns (will be ignored): {list(extra_cols)}")
        
        # Validate each row
        validation_errors = []
        for idx, row in df.iterrows():
            try:
                # Convert row to dict and validate
                row_dict = row.to_dict()
                schema_class(**row_dict)
            except Exception as e:
                validation_errors.append(f"Row {idx}: {str(e)}")
        
        if validation_errors:
            errors.extend(validation_errors[:10])  # Limit to first 10
            if len(validation_errors) > 10:
                errors.append(f"... and {len(validation_errors) - 10} more errors")
        
        # Build report
        report = [f"Validation Report for: {csv_path}"]
        report.append(f"Schema: {schema_name}")
        report.append(f"Total rows: {len(df)}")
        
        if not errors and not warnings:
            report.append("\n✓ All validation passed!")
        else:
            if errors:
                report.append(f"\n✗ Errors ({len(errors)}):")
                report.extend(f"  - {e}" for e in errors)
            if warnings:
                report.append(f"\n⚠ Warnings ({len(warnings)}):")
                report.extend(f"  - {w}" for w in warnings)
        
        return "\n".join(report)
        
    except Exception as e:
        return f"Error during validation: {str(e)}"


@agent.tool
def correct_csv(ctx: RunContext[AgentDependencies], corrections_json: str) -> str:
    """
    Apply corrections to the CSV file based on validation errors.
    
    Args:
        corrections_json: JSON string with correction instructions.
                         Format: {"column_name": {"row_index": "new_value", ...}, ...}
    
    Returns:
        Status message about corrections applied.
    """
    csv_path = ctx.deps.csv_path
    
    if not csv_path or not Path(csv_path).exists():
        return "Error: CSV file not accessible"
    
    try:
        import json
        df = pd.read_csv(csv_path)
        corrections = json.loads(corrections_json)
        
        changes_made = []
        
        for col, changes in corrections.items():
            if col not in df.columns:
                # Add missing column
                df[col] = None
                changes_made.append(f"Added missing column: {col}")
            
            for idx, new_value in changes.items():
                idx = int(idx)
                old_value = df.at[idx, col] if idx < len(df) else None
                df.at[idx, col] = new_value
                changes_made.append(f"Row {idx}, {col}: '{old_value}' → '{new_value}'")
        
        # Save corrected file
        output_path = csv_path.replace('.csv', '_corrected.csv')
        df.to_csv(output_path, index=False)
        
        report = [
            f"Corrections applied successfully!",
            f"Output saved to: {output_path}",
            f"\nChanges made ({len(changes_made)}):"
        ]
        report.extend(f"  - {c}" for c in changes_made[:20])
        
        if len(changes_made) > 20:
            report.append(f"  ... and {len(changes_made) - 20} more changes")
        
        return "\n".join(report)
        
    except Exception as e:
        return f"Error applying corrections: {str(e)}"


async def process_csv(csv_file: str, schema_name: str = 'user') -> str:
    """
    Main function to process a CSV file: validate and auto-correct.
    
    Args:
        csv_file: Path to the CSV file
        schema_name: Name of the schema to validate against
    
    Returns:
        Final status report
    """
    deps = AgentDependencies(csv_path=csv_file, schema_name=schema_name)
    
    prompt = f"""
    Please analyze the CSV file and perform the following steps:
    
    1. Read the CSV file using read_csv tool
    2. Validate it against the '{schema_name}' schema using validate_schema tool
    3. If there are any errors:
       - Analyze what corrections are needed
       - Generate correction instructions in JSON format
       - Apply corrections using correct_csv tool
    4. Validate the corrected file to confirm all issues are resolved
    5. Provide a final summary of what was done
    
    Be thorough and explain each issue found and how you fixed it.
    """
    
    result = await agent.run(prompt, deps=deps)
    return result.data


if __name__ == "__main__":
    import asyncio
    
    # Example usage
    csv_file = "sample_data.csv"
    result = asyncio.run(process_csv(csv_file, schema_name='user'))
    print(result)
