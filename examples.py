#!/usr/bin/env python3
"""
Example usage patterns for the CSV Schema Agent.
"""
import asyncio
from agent import process_csv, agent, AgentDependencies


async def example_basic():
    """Basic usage: validate and correct a CSV file."""
    print("Example 1: Basic Validation")
    print("-" * 50)
    
    result = await process_csv('sample_data.csv', schema_name='user')
    print(result)
    print("\n")


async def example_custom_prompt():
    """Custom prompt: direct agent interaction."""
    print("Example 2: Custom Prompt")
    print("-" * 50)
    
    deps = AgentDependencies(
        csv_path='sample_data.csv',
        schema_name='user'
    )
    
    prompt = """
    Please analyze this CSV file and give me:
    1. A count of how many rows have errors
    2. The most common type of error
    3. Whether it's safe to auto-correct or if human review is needed
    """
    
    result = await agent.run(prompt, deps=deps)
    print(result.data)
    print("\n")


async def example_validation_only():
    """Validation only: just check, don't fix."""
    print("Example 3: Validation Only (No Auto-Fix)")
    print("-" * 50)
    
    deps = AgentDependencies(
        csv_path='sample_data.csv',
        schema_name='user'
    )
    
    prompt = """
    Read and validate the CSV file, then provide a detailed report of all issues.
    Do NOT make any corrections - just report what's wrong.
    """
    
    result = await agent.run(prompt, deps=deps)
    print(result.data)
    print("\n")


async def example_specific_columns():
    """Focus on specific columns."""
    print("Example 4: Validate Specific Columns")
    print("-" * 50)
    
    deps = AgentDependencies(
        csv_path='sample_data.csv',
        schema_name='user'
    )
    
    prompt = """
    Please focus specifically on validating:
    1. Email addresses - check format and normalize to lowercase
    2. Dates - ensure they're in ISO format (YYYY-MM-DD)
    
    Report on just these fields and suggest fixes if needed.
    """
    
    result = await agent.run(prompt, deps=deps)
    print(result.data)
    print("\n")


async def example_batch_processing():
    """Process multiple CSV files."""
    print("Example 5: Batch Processing")
    print("-" * 50)
    
    files = ['sample_data.csv']  # Add more files here
    
    for csv_file in files:
        print(f"\nProcessing: {csv_file}")
        print("=" * 40)
        try:
            result = await process_csv(csv_file, schema_name='user')
            print(f"✓ Success: {csv_file}")
        except Exception as e:
            print(f"✗ Failed: {csv_file}")
            print(f"  Error: {e}")
    
    print("\n")


async def example_streaming():
    """Stream the agent's thinking process."""
    print("Example 6: Streaming Output")
    print("-" * 50)
    
    deps = AgentDependencies(
        csv_path='sample_data.csv',
        schema_name='user'
    )
    
    prompt = "Validate this CSV and fix any issues you find."
    
    # Stream the response
    async with agent.run_stream(prompt, deps=deps) as result:
        async for message in result.stream_text():
            print(message, end='', flush=True)
    
    print("\n\n")


async def main():
    """Run all examples."""
    examples = [
        example_basic,
        example_custom_prompt,
        example_validation_only,
        example_specific_columns,
        example_batch_processing,
        # example_streaming,  # Uncomment if you want to see streaming
    ]
    
    for example_func in examples:
        try:
            await example_func()
        except Exception as e:
            print(f"Error in {example_func.__name__}: {e}\n")
        
        input("Press Enter to continue to next example...")
        print("\n")


if __name__ == "__main__":
    asyncio.run(main())
