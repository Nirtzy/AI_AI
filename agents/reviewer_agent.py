"""
ReviewerAgent - Provides comprehensive code review and architecture recommendations
"""

import os
import json
from typing import Dict, List, Any, Tuple
from openai import OpenAI


class ReviewerAgent:
    """Agent responsible for comprehensive code review and project assessment"""

    def __init__(self):
        """Initialize the ReviewerAgent with OpenAI client"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        # Initialize OpenAI client with minimal configuration
        try:
            self.client = OpenAI(api_key=api_key)
        except Exception as e:
            raise Exception(f"Failed to initialize OpenAI client: {str(e)}")

        self.model = "gpt-4o"  # Using GPT-4o for better code review

    def review(self, code: str, filename: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Perform comprehensive code review for a single file

        Args:
            code (str): The Python code to review
            filename (str): Filename for context
            context (Dict): Optional context information

        Returns:
            Dict containing:
                - code_style: Style and formatting assessment
                - architecture: Architecture and design patterns review
                - best_practices: Adherence to Python best practices
                - documentation: Documentation quality assessment
                - maintainability: Code maintainability score
                - recommendations: List of improvement suggestions
                - score: Overall code quality score (1-10)
        """

        # Build context information
        context_info = ""
        if context:
            context_info = f"""

Context:
- Project type: {context.get('project_type', 'Python project')}
- Framework: {context.get('framework', 'Not specified')}
- Dependencies: {context.get('dependencies', [])}
- Debug issues found: {context.get('debug_summary', 'None')}
"""

        system_prompt = f"""You are a senior software architect and code reviewer with extensive experience 
        in Python development, software design patterns, and best practices. Your job is to provide 
        comprehensive, constructive code reviews that help developers improve their code quality.

        Analyze the code for:
        1. Code style and formatting (PEP 8, readability)
        2. Architecture and design patterns
        3. Python best practices and idioms
        4. Documentation quality (docstrings, comments)
        5. Maintainability and extensibility
        6. Test coverage and quality
        7. Performance considerations
        8. Security practices

        Provide constructive feedback focusing on:
        - What's done well (positive reinforcement)
        - Areas for improvement (specific suggestions)
        - Best practices recommendations
        - Architecture improvements

        Provide your response as a JSON object with these fields:
        {{
            "code_style": {{
                "score": 8,
                "strengths": ["Good variable naming", "Proper indentation"],
                "improvements": ["Add more whitespace", "Follow PEP 8 line length"]
            }},
            "architecture": {{
                "score": 7,
                "strengths": ["Good separation of concerns"],
                "improvements": ["Consider using dependency injection", "Add abstraction layer"],
                "patterns_used": ["MVC", "Repository pattern"]
            }},
            "best_practices": {{
                "score": 8,
                "strengths": ["Proper error handling", "Good use of context managers"],
                "improvements": ["Add type hints", "Use dataclasses for structured data"]
            }},
            "documentation": {{
                "score": 6,
                "strengths": ["Good function names"],
                "improvements": ["Add comprehensive docstrings", "Include usage examples"]
            }},
            "maintainability": {{
                "score": 7,
                "strengths": ["Modular design", "Clear function boundaries"],
                "improvements": ["Reduce function complexity", "Add configuration management"]
            }},
            "recommendations": [
                "Add comprehensive docstrings to all public methods",
                "Consider using type hints for better code clarity",
                "Implement proper logging instead of print statements"
            ],
            "score": 7,
            "summary": "Overall assessment and key takeaways"
        }}
        
        Score from 1-10 where:
        - 1-3: Poor code quality, needs major refactoring
        - 4-5: Below average, several improvements needed
        - 6-7: Good code with room for improvement
        - 8-9: Excellent code following best practices
        - 10: Outstanding, production-ready code

        {context_info}
        """

        user_prompt = f"""Review this Python code comprehensively:

        Filename: {filename}
        
        Code:
        ```python
        {code}
        ```
        
        Please provide a thorough review focusing on code quality, architecture, and best practices.
        Be constructive and specific in your feedback.
        
        Return your response as a JSON object as specified in the system prompt."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2,  # Low temperature for consistent reviews
                max_tokens=2500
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

                # Validate and provide defaults
                defaults = {
                    "code_style": {"score": 7, "strengths": [], "improvements": []},
                    "architecture": {"score": 7, "strengths": [], "improvements": [], "patterns_used": []},
                    "best_practices": {"score": 7, "strengths": [], "improvements": []},
                    "documentation": {"score": 6, "strengths": [], "improvements": []},
                    "maintainability": {"score": 7, "strengths": [], "improvements": []},
                    "recommendations": [],
                    "score": 7,
                    "summary": "Code review completed"
                }

                for key, default in defaults.items():
                    if key not in result:
                        result[key] = default
                    elif isinstance(default, dict):
                        for subkey, subdefault in default.items():
                            if subkey not in result[key]:
                                result[key][subkey] = subdefault

                return result

            except (json.JSONDecodeError, ValueError) as e:
                print(f"Warning: Review JSON parsing failed ({e}), using fallback")
                return {
                    "code_style": {"score": 7, "strengths": ["Code is readable"], "improvements": ["JSON parsing failed"]},
                    "architecture": {"score": 7, "strengths": [], "improvements": [], "patterns_used": []},
                    "best_practices": {"score": 7, "strengths": [], "improvements": []},
                    "documentation": {"score": 6, "strengths": [], "improvements": []},
                    "maintainability": {"score": 7, "strengths": [], "improvements": []},
                    "recommendations": ["Review parsing failed - manual review recommended"],
                    "score": 7,
                    "summary": f"Review completed with parsing error: {str(e)}"
                }

        except Exception as e:
            print(f"Warning: Review failed ({e}), using fallback")
            return {
                "code_style": {"score": 5, "strengths": [], "improvements": []},
                "architecture": {"score": 5, "strengths": [], "improvements": [], "patterns_used": []},
                "best_practices": {"score": 5, "strengths": [], "improvements": []},
                "documentation": {"score": 5, "strengths": [], "improvements": []},
                "maintainability": {"score": 5, "strengths": [], "improvements": []},
                "recommendations": ["Review failed - manual review required"],
                "score": 5,
                "summary": f"Review failed: {str(e)}"
            }

    def batch_review(self, code_results: Dict[str, Dict[str, Any]],
                    debug_results: Dict[str, Dict[str, Any]] = None,
                    context: Dict[str, Any] = None) -> Dict[str, Dict[str, Any]]:
        """
        Review multiple code files

        Args:
            code_results (Dict): Results from CoderAgent.batch_code()
            debug_results (Dict): Results from DebuggerAgent.batch_debug()
            context (Dict): Optional context information

        Returns:
            Dict mapping filename to review results
        """
        review_results = {}

        for i, (subtask, result) in enumerate(code_results.items(), 1):
            filename = result.get('filename', f'file_{i}.py')
            code = result.get('code', '')

            if not code or code.strip() == '# No code generated':
                review_results[filename] = {
                    "code_style": {"score": 0, "strengths": [], "improvements": []},
                    "architecture": {"score": 0, "strengths": [], "improvements": [], "patterns_used": []},
                    "best_practices": {"score": 0, "strengths": [], "improvements": []},
                    "documentation": {"score": 0, "strengths": [], "improvements": []},
                    "maintainability": {"score": 0, "strengths": [], "improvements": []},
                    "recommendations": [],
                    "score": 0,
                    "summary": "No code to review"
                }
                continue

            print(f"  📝 Reviewing {filename}...")

            # Add debug results to context if available
            review_context = context.copy() if context else {}
            if debug_results and filename in debug_results:
                debug_info = debug_results[filename]
                issues_count = (
                    len(debug_info.get('syntax_errors', [])) +
                    len(debug_info.get('logic_issues', [])) +
                    len(debug_info.get('security_issues', [])) +
                    len(debug_info.get('performance_issues', []))
                )
                review_context['debug_summary'] = f"Debug score: {debug_info.get('score', 0)}/10, Issues: {issues_count}"

            try:
                review_result = self.review(code, filename, review_context)
                review_results[filename] = review_result

                # Show quick summary
                score = review_result.get('score', 0)

                if score >= 8:
                    status = "🌟 Outstanding"
                elif score >= 7:
                    status = "✅ Excellent"
                elif score >= 6:
                    status = "⚠️  Good"
                elif score >= 4:
                    status = "❌ Needs work"
                else:
                    status = "🚨 Poor quality"

                print(f"    {status} (Score: {score}/10)")

            except Exception as e:
                print(f"    ❌ Failed to review {filename}: {str(e)}")
                review_results[filename] = {
                    "code_style": {"score": 0, "strengths": [], "improvements": []},
                    "architecture": {"score": 0, "strengths": [], "improvements": [], "patterns_used": []},
                    "best_practices": {"score": 0, "strengths": [], "improvements": []},
                    "documentation": {"score": 0, "strengths": [], "improvements": []},
                    "maintainability": {"score": 0, "strengths": [], "improvements": []},
                    "recommendations": [f"Review failed: {str(e)}"],
                    "score": 0,
                    "summary": f"Review failed: {str(e)}"
                }

        return review_results

    def generate_project_review(self, review_results: Dict[str, Dict[str, Any]],
                               debug_results: Dict[str, Dict[str, Any]] = None,
                               context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Generate overall project review and recommendations

        Args:
            review_results (Dict): Results from batch_review()
            debug_results (Dict): Results from DebuggerAgent.batch_debug()
            context (Dict): Optional context information

        Returns:
            Dict with overall project assessment
        """

        if not review_results:
            return {
                "overall_score": 0,
                "category_scores": {},
                "strengths": [],
                "improvements": [],
                "recommendations": [],
                "summary": "No files to review"
            }

        # Calculate category averages
        categories = ['code_style', 'architecture', 'best_practices', 'documentation', 'maintainability']
        category_scores = {}

        for category in categories:
            scores = []
            for result in review_results.values():
                if category in result and 'score' in result[category]:
                    scores.append(result[category]['score'])
            category_scores[category] = sum(scores) / len(scores) if scores else 0

        # Calculate overall score
        overall_score = sum(category_scores.values()) / len(category_scores) if category_scores else 0

        # Collect strengths and improvements
        all_strengths = []
        all_improvements = []
        all_recommendations = []

        for result in review_results.values():
            for category in categories:
                if category in result:
                    all_strengths.extend(result[category].get('strengths', []))
                    all_improvements.extend(result[category].get('improvements', []))
            all_recommendations.extend(result.get('recommendations', []))

        # Remove duplicates while preserving order
        unique_strengths = list(dict.fromkeys(all_strengths))
        unique_improvements = list(dict.fromkeys(all_improvements))
        unique_recommendations = list(dict.fromkeys(all_recommendations))

        # Generate summary
        if overall_score >= 8:
            summary = "Outstanding project with excellent code quality and architecture."
        elif overall_score >= 7:
            summary = "Excellent project following best practices with minor areas for improvement."
        elif overall_score >= 6:
            summary = "Good project with solid foundations, some improvements would enhance quality."
        elif overall_score >= 4:
            summary = "Decent project but needs significant improvements in code quality."
        else:
            summary = "Project needs major refactoring to meet production standards."

        return {
            "overall_score": round(overall_score, 1),
            "category_scores": {k: round(v, 1) for k, v in category_scores.items()},
            "strengths": unique_strengths[:10],  # Top 10 strengths
            "improvements": unique_improvements[:10],  # Top 10 improvements
            "recommendations": unique_recommendations[:15],  # Top 15 recommendations
            "files_reviewed": len(review_results),
            "summary": summary
        }

    def generate_review_report(self, review_results: Dict[str, Dict[str, Any]],
                              project_review: Dict[str, Any]) -> str:
        """
        Generate a comprehensive review report

        Args:
            review_results (Dict): Results from batch_review()
            project_review (Dict): Results from generate_project_review()

        Returns:
            str: Formatted review report
        """
        report = []
        report.append("📝 CODE REVIEW REPORT")
        report.append("=" * 50)

        # Project Overview
        overall_score = project_review.get('overall_score', 0)
        files_reviewed = project_review.get('files_reviewed', 0)

        report.append(f"\n🎯 PROJECT OVERVIEW")
        report.append(f"   Overall Score: {overall_score}/10")
        report.append(f"   Files Reviewed: {files_reviewed}")
        report.append(f"   Assessment: {project_review.get('summary', 'No summary available')}")

        # Category Scores
        report.append(f"\n📊 CATEGORY SCORES")
        category_scores = project_review.get('category_scores', {})
        for category, score in category_scores.items():
            category_name = category.replace('_', ' ').title()
            report.append(f"   {category_name}: {score}/10")

        # Top Strengths
        strengths = project_review.get('strengths', [])
        if strengths:
            report.append(f"\n✅ PROJECT STRENGTHS")
            for strength in strengths[:5]:  # Top 5
                report.append(f"   • {strength}")

        # Key Improvements
        improvements = project_review.get('improvements', [])
        if improvements:
            report.append(f"\n⚠️ KEY IMPROVEMENTS")
            for improvement in improvements[:5]:  # Top 5
                report.append(f"   • {improvement}")

        # Recommendations
        recommendations = project_review.get('recommendations', [])
        if recommendations:
            report.append(f"\n🚀 RECOMMENDATIONS")
            for i, rec in enumerate(recommendations[:8], 1):  # Top 8
                report.append(f"   {i}. {rec}")

        # Individual File Scores
        report.append(f"\n📁 FILE REVIEWS")
        for filename, result in review_results.items():
            score = result.get('score', 0)
            summary = result.get('summary', 'No summary')

            if score >= 8:
                status = "🌟"
            elif score >= 7:
                status = "✅"
            elif score >= 6:
                status = "⚠️"
            else:
                status = "❌"

            report.append(f"   {status} {filename}: {score}/10")
            if len(summary) < 100:  # Only show short summaries
                report.append(f"      {summary}")

        return "\n".join(report)
