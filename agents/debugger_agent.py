"""
DebuggerAgent - Analyzes generated code for errors and issues
"""

import os
import ast
import json
import subprocess
import tempfile
from typing import Dict, List, Any
from openai import OpenAI


class DebuggerAgent:
    """Agent responsible for finding and fixing issues in generated code"""

    def __init__(self):
        """Initialize the DebuggerAgent with OpenAI client"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        # Initialize OpenAI client with minimal configuration
        try:
            self.client = OpenAI(api_key=api_key)
        except Exception as e:
            raise Exception(f"Failed to initialize OpenAI client: {str(e)}")

        self.model = "gpt-4o"  # Using GPT-4o for better debugging

    def debug(self, code: str, filename: str = "code.py", context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze code for errors and issues

        Args:
            code (str): The Python code to analyze
            filename (str): Filename for context
            context (Dict): Optional context information

        Returns:
            Dict containing:
                - syntax_errors: List of syntax issues
                - logic_issues: List of potential logic problems
                - missing_imports: List of missing import statements
                - security_issues: List of security concerns
                - performance_issues: List of performance problems
                - fixes: Suggested fixes for issues found
                - score: Overall code quality score (1-10)
        """

        # Step 1: Static analysis using Python AST
        static_analysis = self._static_analysis(code, filename)

        # Step 2: AI-powered analysis for logic and best practices
        ai_analysis = self._ai_analysis(code, filename, context)

        # Combine results
        result = {
            "syntax_errors": static_analysis.get("syntax_errors", []),
            "logic_issues": ai_analysis.get("logic_issues", []),
            "missing_imports": static_analysis.get("missing_imports", []),
            "security_issues": ai_analysis.get("security_issues", []),
            "performance_issues": ai_analysis.get("performance_issues", []),
            "fixes": ai_analysis.get("fixes", []),
            "score": ai_analysis.get("score", 7),
            "summary": ai_analysis.get("summary", "Code analysis completed")
        }

        return result

    def _static_analysis(self, code: str, filename: str) -> Dict[str, List]:
        """
        Perform static analysis using Python's AST

        Args:
            code (str): Python code to analyze
            filename (str): Filename for context

        Returns:
            Dict with syntax errors and missing imports
        """
        result = {
            "syntax_errors": [],
            "missing_imports": []
        }

        try:
            # Parse the code into an AST
            tree = ast.parse(code, filename=filename)

            # Check for potential issues
            analyzer = StaticAnalyzer()
            analyzer.visit(tree)

            result["missing_imports"] = analyzer.missing_imports

        except SyntaxError as e:
            result["syntax_errors"].append({
                "line": e.lineno,
                "message": str(e),
                "type": "syntax_error"
            })
        except Exception as e:
            result["syntax_errors"].append({
                "line": 0,
                "message": f"Analysis error: {str(e)}",
                "type": "analysis_error"
            })

        return result

    def _ai_analysis(self, code: str, filename: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Use AI to analyze code for logic issues, security, and performance

        Args:
            code (str): Python code to analyze
            filename (str): Filename for context
            context (Dict): Optional context information

        Returns:
            Dict with AI analysis results
        """

        # Build context information
        context_info = ""
        if context:
            context_info = f"""
            
Context:
- Project type: {context.get('project_type', 'Python project')}
- Framework: {context.get('framework', 'Not specified')}
- Dependencies: {context.get('dependencies', [])}
"""

        system_prompt = f"""You are an expert Python code reviewer and security analyst. 
        Your job is to analyze Python code for various issues and provide actionable feedback.

        Analyze the code for:
        1. Logic issues and potential bugs
        2. Security vulnerabilities
        3. Performance problems
        4. Best practices violations
        5. Code quality issues

        Provide your response as a JSON object with these fields:
        {{
            "logic_issues": [
                {{"line": 0, "message": "Description of issue", "severity": "high|medium|low"}}
            ],
            "security_issues": [
                {{"line": 0, "message": "Security concern", "severity": "high|medium|low"}}
            ],
            "performance_issues": [
                {{"line": 0, "message": "Performance issue", "severity": "high|medium|low"}}
            ],
            "fixes": [
                {{"issue": "Description", "fix": "How to fix it", "line": 0}}
            ],
            "score": 8,
            "summary": "Overall assessment of the code quality"
        }}
        
        Score from 1-10 where:
        - 1-3: Major issues, needs significant work
        - 4-6: Several issues, needs improvement
        - 7-8: Good code with minor issues
        - 9-10: Excellent code, production ready
        
        {context_info}
        """

        user_prompt = f"""Analyze this Python code for issues:

        Filename: {filename}
        
        Code:
        ```python
        {code}
        ```
        
        Please provide a thorough analysis focusing on practical issues that would affect production use.
        Return your response as a JSON object as specified."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,  # Low temperature for consistent analysis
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

                # Validate and provide defaults
                defaults = {
                    "logic_issues": [],
                    "security_issues": [],
                    "performance_issues": [],
                    "fixes": [],
                    "score": 7,
                    "summary": "Analysis completed"
                }

                for key, default in defaults.items():
                    if key not in result:
                        result[key] = default

                return result

            except (json.JSONDecodeError, ValueError) as e:
                print(f"Warning: AI analysis JSON parsing failed ({e}), using fallback")
                return {
                    "logic_issues": [],
                    "security_issues": [],
                    "performance_issues": [],
                    "fixes": [],
                    "score": 7,
                    "summary": f"Analysis completed with parsing error: {str(e)}"
                }

        except Exception as e:
            print(f"Warning: AI analysis failed ({e}), using fallback")
            return {
                "logic_issues": [],
                "security_issues": [],
                "performance_issues": [],
                "fixes": [],
                "score": 5,
                "summary": f"Analysis failed: {str(e)}"
            }

    def batch_debug(self, code_results: Dict[str, Dict[str, Any]], context: Dict[str, Any] = None) -> Dict[str, Dict[str, Any]]:
        """
        Debug multiple code files

        Args:
            code_results (Dict): Results from CoderAgent.batch_code()
            context (Dict): Optional context information

        Returns:
            Dict mapping filename to debug results
        """
        debug_results = {}

        for i, (subtask, result) in enumerate(code_results.items(), 1):
            filename = result.get('filename', f'file_{i}.py')
            code = result.get('code', '')

            if not code or code.strip() == '# No code generated':
                debug_results[filename] = {
                    "syntax_errors": [],
                    "logic_issues": [],
                    "missing_imports": [],
                    "security_issues": [],
                    "performance_issues": [],
                    "fixes": [],
                    "score": 0,
                    "summary": "No code to analyze"
                }
                continue

            print(f"  🔍 Debugging {filename}...")

            try:
                debug_result = self.debug(code, filename, context)
                debug_results[filename] = debug_result

                # Show quick summary
                score = debug_result.get('score', 0)
                total_issues = (
                    len(debug_result.get('syntax_errors', [])) +
                    len(debug_result.get('logic_issues', [])) +
                    len(debug_result.get('security_issues', [])) +
                    len(debug_result.get('performance_issues', []))
                )

                if score >= 8:
                    status = "✅ Excellent"
                elif score >= 6:
                    status = "⚠️  Good"
                elif score >= 4:
                    status = "❌ Needs work"
                else:
                    status = "🚨 Major issues"

                print(f"    {status} (Score: {score}/10, Issues: {total_issues})")

            except Exception as e:
                print(f"    ❌ Failed to debug {filename}: {str(e)}")
                debug_results[filename] = {
                    "syntax_errors": [{"line": 0, "message": str(e), "type": "debug_error"}],
                    "logic_issues": [],
                    "missing_imports": [],
                    "security_issues": [],
                    "performance_issues": [],
                    "fixes": [],
                    "score": 0,
                    "summary": f"Debug failed: {str(e)}"
                }

        return debug_results

    def generate_debug_report(self, debug_results: Dict[str, Dict[str, Any]]) -> str:
        """
        Generate a comprehensive debug report

        Args:
            debug_results (Dict): Results from batch_debug()

        Returns:
            str: Formatted debug report
        """
        report = []
        report.append("🔍 DEBUG REPORT")
        report.append("=" * 50)

        total_files = len(debug_results)
        total_issues = 0
        avg_score = 0

        for filename, result in debug_results.items():
            score = result.get('score', 0)
            avg_score += score

            syntax_errors = result.get('syntax_errors', [])
            logic_issues = result.get('logic_issues', [])
            security_issues = result.get('security_issues', [])
            performance_issues = result.get('performance_issues', [])

            file_issues = len(syntax_errors) + len(logic_issues) + len(security_issues) + len(performance_issues)
            total_issues += file_issues

            report.append(f"\n📁 {filename}")
            report.append(f"   Score: {score}/10")
            report.append(f"   Issues: {file_issues}")

            if syntax_errors:
                report.append("   🔴 Syntax Errors:")
                for error in syntax_errors:
                    report.append(f"      Line {error.get('line', 0)}: {error.get('message', 'Unknown error')}")

            if security_issues:
                report.append("   🔒 Security Issues:")
                for issue in security_issues:
                    report.append(f"      Line {issue.get('line', 0)}: {issue.get('message', 'Unknown issue')} ({issue.get('severity', 'unknown')})")

            if logic_issues:
                report.append("   🧠 Logic Issues:")
                for issue in logic_issues:
                    report.append(f"      Line {issue.get('line', 0)}: {issue.get('message', 'Unknown issue')} ({issue.get('severity', 'unknown')})")

        avg_score = avg_score / total_files if total_files > 0 else 0

        report.append(f"\n📊 SUMMARY")
        report.append(f"   Files analyzed: {total_files}")
        report.append(f"   Total issues: {total_issues}")
        report.append(f"   Average score: {avg_score:.1f}/10")

        if avg_score >= 8:
            report.append("   Overall: ✅ Excellent code quality")
        elif avg_score >= 6:
            report.append("   Overall: ⚠️  Good code with minor issues")
        elif avg_score >= 4:
            report.append("   Overall: ❌ Code needs improvement")
        else:
            report.append("   Overall: 🚨 Major issues found")

        return "\n".join(report)


class StaticAnalyzer(ast.NodeVisitor):
    """AST visitor for static code analysis"""

    def __init__(self):
        self.missing_imports = []
        self.used_names = set()
        self.imported_names = set()

    def visit_Name(self, node):
        """Track name usage"""
        if isinstance(node.ctx, ast.Load):
            self.used_names.add(node.id)
        self.generic_visit(node)

    def visit_Import(self, node):
        """Track imports"""
        for alias in node.names:
            self.imported_names.add(alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        """Track from imports"""
        if node.module:
            self.imported_names.add(node.module)
        for alias in node.names:
            self.imported_names.add(alias.name)
        self.generic_visit(node)
