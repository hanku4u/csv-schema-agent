# CSV Schema Validation Agent

An AI agent built with Pydantic AI that automatically validates and corrects CSV files against defined schemas.

## Features

- 🔍 **Schema Validation**: Validate CSV files against Pydantic schemas
- 🤖 **AI-Powered Correction**: LLM analyzes errors and infers corrections
- 🔧 **Auto-Fix**: Automatically corrects type mismatches and formatting issues
- 🎯 **Custom API Support**: Works with custom OpenAI-compatible APIs with custom headers
- 📊 **Pandas Integration**: Leverages pandas for efficient CSV operations

## Setup

1. **Install dependencies:**
   ```bash
   cd csv-schema-agent
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your API credentials
   ```

3. **Define your schema:**
   Edit `schema.py` to define your expected CSV structure using Pydantic models.

## Usage

### Command Line

```bash
# Process a CSV file with the default 'user' schema
python main.py sample_data.csv

# Use a different schema
python main.py products.csv --schema product

# Make the script executable
chmod +x main.py
./main.py sample_data.csv
```

### Programmatic

```python
import asyncio
from agent import process_csv

result = asyncio.run(process_csv('data.csv', schema_name='user'))
print(result)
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

class YourSchema(BaseModel):
    column1: str = Field(description="Description")
    column2: int = Field(description="Number field")
    column3: Optional[date] = Field(default=None)

# Register it
SCHEMAS['your_schema'] = YourSchema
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

## Troubleshooting

**Import Error:**
```bash
pip install --upgrade pydantic-ai pandas openai
```

**API Connection Issues:**
Check your `.env` file and verify the API endpoint is accessible.

**Schema Not Found:**
Make sure you've added your schema to the `SCHEMAS` dict in `schema.py`.

## License

MIT
