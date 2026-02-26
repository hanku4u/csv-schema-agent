"""
Python client for CSV Schema Agent API.
Use this to integrate the agent into your own FastAPI app or Python code.
"""
import httpx
from pathlib import Path
from typing import Optional, Dict, Any


class CSVSchemaClient:
    """Client for interacting with CSV Schema Agent API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the client.
        
        Args:
            base_url: Base URL of the API server
        """
        self.base_url = base_url.rstrip('/')
        self.client = httpx.AsyncClient(timeout=300.0)
    
    async def health_check(self) -> Dict[str, Any]:
        """Check if the API is healthy."""
        response = await self.client.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    async def list_schemas(self) -> list[Dict[str, Any]]:
        """List all available schemas."""
        response = await self.client.get(f"{self.base_url}/schemas")
        response.raise_for_status()
        return response.json()
    
    async def get_schema(self, schema_name: str) -> Dict[str, Any]:
        """Get details for a specific schema."""
        response = await self.client.get(f"{self.base_url}/schemas/{schema_name}")
        response.raise_for_status()
        return response.json()
    
    async def validate_csv(
        self,
        csv_path: str,
        schema_name: str = "user",
        auto_correct: bool = False
    ) -> Dict[str, Any]:
        """
        Validate a CSV file.
        
        Args:
            csv_path: Path to CSV file
            schema_name: Schema to validate against
            auto_correct: Whether to auto-correct errors
        
        Returns:
            Validation results
        """
        with open(csv_path, 'rb') as f:
            files = {'file': (Path(csv_path).name, f, 'text/csv')}
            data = {
                'schema_name': schema_name,
                'auto_correct': str(auto_correct).lower()
            }
            response = await self.client.post(
                f"{self.base_url}/validate",
                files=files,
                data=data
            )
        response.raise_for_status()
        return response.json()
    
    async def download_corrected(self, file_path: str, output_path: str):
        """
        Download a corrected CSV file.
        
        Args:
            file_path: Remote file path
            output_path: Local path to save file
        """
        response = await self.client.get(f"{self.base_url}/download/{file_path}")
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            f.write(response.content)
    
    async def analyze_csv(
        self,
        csv_path: str,
        schema_name: str = "user",
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run custom analysis on a CSV.
        
        Args:
            csv_path: Path to CSV file
            schema_name: Schema to use for context
            custom_prompt: Custom prompt for the agent
        
        Returns:
            Analysis results
        """
        with open(csv_path, 'rb') as f:
            files = {'file': (Path(csv_path).name, f, 'text/csv')}
            data = {'schema_name': schema_name}
            if custom_prompt:
                data['custom_prompt'] = custom_prompt
            
            response = await self.client.post(
                f"{self.base_url}/analyze",
                files=files,
                data=data
            )
        response.raise_for_status()
        return response.json()
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


# Example usage
async def main():
    """Example usage of the client."""
    async with CSVSchemaClient() as client:
        # Health check
        health = await client.health_check()
        print(f"API Status: {health['status']}")
        
        # List schemas
        schemas = await client.list_schemas()
        print(f"\nAvailable schemas: {[s['name'] for s in schemas]}")
        
        # Validate a CSV
        result = await client.validate_csv(
            'sample_data.csv',
            schema_name='user',
            auto_correct=True
        )
        print(f"\nValidation result: {result}")
        
        # Download corrected file if available
        if result.get('corrected_file_path'):
            await client.download_corrected(
                result['corrected_file_path'],
                'downloaded_corrected.csv'
            )
            print("Downloaded corrected file")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
