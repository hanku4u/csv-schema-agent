# CSV Schema Validation Agent

An AI agent built with Pydantic AI that automatically validates and corrects CSV files against defined schemas. Designed for easy integration into FastAPI applications.

## Features

- 🔍 **Schema Validation**: Validate CSV files against Pydantic schemas
- 🤖 **AI-Powered Correction**: LLM analyzes errors and infers corrections
- 🔧 **Auto-Fix**: Automatically corrects type mismatches and formatting issues
- 🎯 **Custom API Support**: Works with custom OpenAI-compatible APIs with custom headers
- 📊 **Pandas Integration**: Leverages pandas for efficient CSV operations
- 🚀 **FastAPI Ready**: REST API and Python client included
- ⚡ **Modern Tooling**: Uses `uv` for blazing-fast dependency management

## Setup

1. **Install uv** (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Setup project:**
   ```bash
   cd csv-schema-agent
   ./setup.sh
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   nano .env  # Add your API credentials
   ```

## Usage

### FastAPI Server

Start the API server:
```bash
uv run uvicorn api:app --reload
```

Visit the interactive docs:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints

**Health Check:**
```bash
curl http://localhost:8000/health
```

**List Schemas:**
```bash
curl http://localhost:8000/schemas
```

**Validate CSV:**
```bash
curl -X POST http://localhost:8000/validate \
  -F "file=@sample_data.csv" \
  -F "schema_name=user" \
  -F "auto_correct=true"
```

**Custom Analysis:**
```bash
curl -X POST http://localhost:8000/analyze \
  -F "file=@sample_data.csv" \
  -F "schema_name=user" \
  -F "custom_prompt=Summarize data quality issues"
```

### Python Client

```python
from client import CSVSchemaClient

async with CSVSchemaClient() as client:
    # Validate and auto-correct
    result = await client.validate_csv(
        'data.csv',
        schema_name='user',
        auto_correct=True
    )
    print(result)
    
    # Custom analysis
    analysis = await client.analyze_csv(
        'data.csv',
        custom_prompt='Find duplicate records'
    )
    print(analysis)
```

Run the example client:
```bash
uv run python client.py
```

### Integration into Your FastAPI App

See `integration_example.py` for complete examples. Quick start:

```python
from agent import process_csv
from fastapi import FastAPI, UploadFile, File
import tempfile
import shutil

app = FastAPI()

@app.post("/validate-csv")
async def validate(file: UploadFile = File(...)):
    # Save uploaded file
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
    
    # Process with agent
    result = await process_csv(tmp_path, schema_name='user')
    return {"result": result}
```

## Configuration

### Environment Variables (.env)

```bash
OPENAI_API_BASE=https://your-api-endpoint.com/v1
OPENAI_API_KEY=your-api-key-here
CUSTOM_HEADER_NAME=X-Custom-Header
CUSTOM_HEADER_VALUE=your-custom-value
```

### Defining Schemas

Add your schemas in `schema.py`:

```python
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date

class YourSchema(BaseModel):
    column1: str = Field(description="Description")
    column2: int = Field(description="Number field")
    column3: Optional[date] = Field(default=None)

# Register it
SCHEMAS['your_schema'] = YourSchema
```

### Dependency Management with uv

```bash
# Install dependencies
uv sync

# Add new dependency
uv add package-name

# Run scripts
uv run python script.py

# Run uvicorn
uv run uvicorn api:app --reload
```

## How It Works

1. **Read**: Agent reads the CSV using pandas
2. **Analyze**: Compares actual structure vs expected schema
3. **Validate**: Checks each row against Pydantic validators
4. **Infer**: LLM analyzes validation errors and determines corrections
5. **Correct**: Applies type conversions and data transformations
6. **Save**: Outputs corrected file as `*_corrected.csv`

## Agent Tools

The agent has three tools:

- `read_csv()`: Reads CSV and provides structure analysis
- `validate_schema()`: Validates all rows and reports errors
- `correct_csv()`: Applies corrections to create fixed version

## Example

Input CSV (`sample_data.csv`):
```csv
user_id,name,email,age,signup_date,is_active
1,John Doe,JOHN@EXAMPLE.COM,25,2024-01-15,true
2,Jane Smith,jane@test.com,thirty-two,2024/02/20,yes
```

Issues detected:
- Email should be lowercase
- Age "thirty-two" is text, not integer
- Date format inconsistent
- Boolean values mixed ("true"/"yes")

Output (`sample_data_corrected.csv`):
```csv
user_id,name,email,age,signup_date,is_active
1,John Doe,john@example.com,25,2024-01-15,True
2,Jane Smith,jane@test.com,32,2024-02-20,True
```

## Custom Headers

The agent automatically attaches your custom headers to all API requests:

```python
client = OpenAI(
    api_key=os.getenv('OPENAI_API_KEY'),
    base_url=os.getenv('OPENAI_API_BASE'),
    default_headers={
        'X-Custom-Header': 'your-value',
    }
)
```

## Extending

### Add More Tools

```python
@agent.tool
def your_tool(ctx: RunContext[AgentDependencies], param: str) -> str:
    """Tool description for the LLM."""
    # Your logic here
    return "result"
```

### Customize Prompt

Edit the `system_prompt` in `agent.py` to adjust the agent's behavior.

## Project Structure

```
csv-schema-agent/
├── api.py                    # FastAPI application
├── client.py                 # Python client for API
├── integration_example.py    # Integration examples
├── agent.py                  # Core Pydantic AI agent
├── schema.py                 # Schema definitions
├── pyproject.toml           # Project config (uv/pip)
├── setup.sh                 # Setup script
├── .env.example             # Environment template
├── sample_data.csv          # Test data
└── README.md               # This file
```

## Troubleshooting

**uv not installed:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Import Error:**
```bash
uv sync --reinstall
```

**API Connection Issues:**
- Check your `.env` file
- Verify the API endpoint is accessible
- Test with: `curl -X POST <your-api>/v1/chat/completions`

**Schema Not Found:**
Make sure you've added your schema to the `SCHEMAS` dict in `schema.py`

## License

MIT
