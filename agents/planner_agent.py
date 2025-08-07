"""
PlannerAgent - Breaks down high-level tasks into actionable subtasks
"""

import os
import json
from typing import List
from openai import OpenAI


class PlannerAgent:
    """Agent responsible for breaking down high-level tasks into subtasks"""

    def __init__(self):
        """Initialize the PlannerAgent with OpenAI client"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        # Initialize OpenAI client with basic configuration
        try:
            self.client = OpenAI(
                api_key=api_key,
                timeout=30.0,  # 30 second timeout
            )
        except Exception as e:
            raise Exception(f"Failed to initialize OpenAI client: {str(e)}")

        self.model = "gpt-4o"  # Using GPT-4o for better reasoning

    def plan(self, task: str) -> List[str]:
        """
        Break down a high-level task into actionable subtasks

        Args:
            task (str): High-level task description

        Returns:
            List[str]: List of subtasks
        """

        system_prompt = """You are a senior software architect and project planner. 
        Your job is to break down high-level software development tasks into clear, 
        actionable subtasks that can be implemented step-by-step.

        Guidelines:
        - Break tasks into logical, sequential steps
        - Each subtask should be specific and implementable
        - Focus on Python development best practices
        - Include setup, core functionality, and testing considerations
        - Keep subtasks focused and not overly complex
        - Aim for 3-8 subtasks maximum

        Return your response as a JSON array of strings, where each string is a subtask.
        Example: ["Set up project structure", "Create main Flask app", "Add user authentication"]
        """

        user_prompt = f"""Break down this software development task into clear subtasks:

        Task: {task}

        Please provide the subtasks as a JSON array of strings."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )

            # Extract and parse the response
            response_text = response.choices[0].message.content.strip()

            # Try to extract JSON from the response
            try:
                # Remove any markdown formatting if present
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0]
                elif "```" in response_text:
                    response_text = response_text.split("```")[1]

                subtasks = json.loads(response_text)

                # Validate that it's a list of strings
                if not isinstance(subtasks, list):
                    raise ValueError("Response is not a list")

                # Ensure all items are strings
                subtasks = [str(task) for task in subtasks]

                return subtasks

            except (json.JSONDecodeError, ValueError) as e:
                # Fallback: split by lines if JSON parsing fails
                print(f"Warning: JSON parsing failed ({e}), using fallback parsing")
                lines = response_text.strip().split('\n')
                subtasks = []
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # Clean up common prefixes
                        for prefix in ['- ', '* ', '1. ', '2. ', '3. ', '4. ', '5. ', '6. ', '7. ', '8. ']:
                            if line.startswith(prefix):
                                line = line[len(prefix):]
                                break
                        subtasks.append(line)

                return subtasks[:8]  # Limit to 8 subtasks max

        except Exception as e:
            raise Exception(f"Failed to generate plan: {str(e)}")

    def validate_subtasks(self, subtasks: List[str]) -> bool:
        """
        Validate that subtasks are reasonable

        Args:
            subtasks (List[str]): List of subtasks to validate

        Returns:
            bool: True if valid, False otherwise
        """
        if not subtasks:
            return False

        if len(subtasks) > 10:
            return False

        # Check that each subtask has reasonable length
        for subtask in subtasks:
            if len(subtask.strip()) < 5 or len(subtask.strip()) > 200:
                return False

        return True
