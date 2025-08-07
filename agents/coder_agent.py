"""
CoderAgent - Generates Python code for specific subtasks
"""

import os
import json
from typing import Dict, Any
from openai import OpenAI


class CoderAgent:
    """Agent responsible for writing Python code based on subtasks"""

    def __init__(self):
        """Initialize the CoderAgent with OpenAI client"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        # Initialize OpenAI client with minimal configuration
        try:
            self.client = OpenAI(api_key=api_key)
        except Exception as e:
            raise Exception(f"Failed to initialize OpenAI client: {str(e)}")

        self.model = "gpt-4o"  # Using GPT-4o for better code generation

    def code(self, subtask: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Generate Python code for a specific subtask

        Args:
            subtask (str): The specific subtask to implement
            context (Dict): Optional context from previous subtasks

        Returns:
            Dict containing:
                - code: The generated Python code
                - filename: Suggested filename for the code
                - description: Description of what the code does
                - dependencies: List of required packages
        """

        # Build context information
        context_info = ""
        if context:
            context_info = f"""
            
Previous context:
- Project type: {context.get('project_type', 'Python project')}
- Framework: {context.get('framework', 'Not specified')}
- Dependencies: {context.get('dependencies', [])}
"""

        system_prompt = f"""You are an expert Python developer with deep knowledge of best practices, 
        frameworks, and modern development patterns. Your job is to write clean, well-structured, 
        and production-ready Python code for specific development subtasks.

        Guidelines:
        - Write clean, readable, and well-commented code
        - Follow PEP 8 style guidelines
        - Include proper error handling where appropriate
        - Use modern Python features and best practices
        - Add docstrings for functions and classes
        - Consider security and performance implications
        - Structure code in a modular, reusable way
        
        For each subtask, provide your response as a JSON object with these fields:
        {{
            "code": "The complete Python code",
            "filename": "suggested_filename.py",
            "description": "Brief description of what this code does",
            "dependencies": ["package1", "package2"],
            "notes": "Any important implementation notes or considerations"
        }}
        
        {context_info}
        """

        user_prompt = f"""Generate Python code for this specific subtask:

        Subtask: {subtask}
        
        Please provide complete, runnable code that implements this functionality.
        Include proper imports, error handling, and comments.
        
        Return the response as a JSON object as specified in the system prompt."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent code
                max_tokens=2000
            )

            # Extract and parse the response
            response_text = response.choices[0].message.content.strip()

            # Try to extract JSON from the response
            try:
                # Remove any markdown formatting if present
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0]
                elif "```" in response_text:
                    # Look for JSON block
                    parts = response_text.split("```")
                    for part in parts:
                        part = part.strip()
                        if part.startswith('{') and part.endswith('}'):
                            response_text = part
                            break

                result = json.loads(response_text)

                # Validate required fields
                required_fields = ['code', 'filename', 'description']
                for field in required_fields:
                    if field not in result:
                        raise ValueError(f"Missing required field: {field}")

                # Ensure dependencies is a list
                if 'dependencies' not in result:
                    result['dependencies'] = []
                elif not isinstance(result['dependencies'], list):
                    result['dependencies'] = []

                # Add notes if not present
                if 'notes' not in result:
                    result['notes'] = ""

                return result

            except (json.JSONDecodeError, ValueError) as e:
                # Fallback: create a basic structure from the response
                print(f"Warning: JSON parsing failed ({e}), creating fallback response")

                # Try to extract code blocks
                code = ""
                if "```python" in response_text:
                    code = response_text.split("```python")[1].split("```")[0].strip()
                elif "```" in response_text:
                    parts = response_text.split("```")
                    if len(parts) >= 3:
                        code = parts[1].strip()

                return {
                    "code": code or response_text,
                    "filename": "generated_code.py",
                    "description": f"Code for: {subtask}",
                    "dependencies": [],
                    "notes": "Generated with fallback parsing"
                }

        except Exception as e:
            raise Exception(f"Failed to generate code: {str(e)}")

    def batch_code(self, subtasks: list, context: Dict[str, Any] = None) -> Dict[str, Dict[str, Any]]:
        """
        Generate code for multiple subtasks

        Args:
            subtasks (list): List of subtasks to implement
            context (Dict): Optional context information

        Returns:
            Dict mapping subtask to code result
        """
        results = {}
        accumulated_context = context or {}

        for i, subtask in enumerate(subtasks):
            print(f"  📝 Coding subtask {i+1}/{len(subtasks)}: {subtask[:50]}...")

            try:
                result = self.code(subtask, accumulated_context)
                results[subtask] = result

                # Update context with new dependencies
                if result.get('dependencies'):
                    existing_deps = accumulated_context.get('dependencies', [])
                    accumulated_context['dependencies'] = list(set(existing_deps + result['dependencies']))

            except Exception as e:
                print(f"  ❌ Failed to generate code for subtask: {str(e)}")
                results[subtask] = {
                    "code": f"# ERROR: Failed to generate code\n# {str(e)}",
                    "filename": "error.py",
                    "description": f"Error generating code for: {subtask}",
                    "dependencies": [],
                    "notes": f"Error: {str(e)}"
                }

        return results

    def extract_dependencies(self, code_results: Dict[str, Dict[str, Any]]) -> list:
        """
        Extract all unique dependencies from code results

        Args:
            code_results: Results from batch_code

        Returns:
            List of unique dependencies
        """
        all_deps = []
        for result in code_results.values():
            if isinstance(result.get('dependencies'), list):
                all_deps.extend(result['dependencies'])

        return list(set(dep for dep in all_deps if dep))  # Remove duplicates and empty strings
