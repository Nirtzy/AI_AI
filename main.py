#!/usr/bin/env python3
"""
AgentMesh-inspired AI Coding System
Main entry point for the multi-agent pipeline
"""

import sys
import os
from dotenv import load_dotenv
from colorama import init, Fore, Style

from agents.planner_agent import PlannerAgent
from agents.coder_agent import CoderAgent
from agents.debugger_agent import DebuggerAgent
from agents.reviewer_agent import ReviewerAgent

# Initialize colorama for cross-platform colored output
init()

def main():
    """Main entry point for the AI agent system"""
    # Load environment variables
    load_dotenv()
    
    # Check if API key is set
    if not os.getenv('OPENAI_API_KEY'):
        print(f"{Fore.RED}Error: OPENAI_API_KEY not found in .env file{Style.RESET_ALL}")
        print("Please add your OpenAI API key to the .env file")
        return
    
    # Get task from command line or prompt user
    if len(sys.argv) > 1:
        task = ' '.join(sys.argv[1:])
    else:
        task = input(f"{Fore.CYAN}Enter your coding task: {Style.RESET_ALL}")
    
    if not task.strip():
        print(f"{Fore.RED}Error: No task provided{Style.RESET_ALL}")
        return
    
    print(f"\n{Fore.GREEN}🚀 Starting AgentMesh Pipeline{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Task: {task}{Style.RESET_ALL}\n")
    
    try:
        # Phase 1: Planning
        print(f"{Fore.BLUE}📋 Phase 1: Planning{Style.RESET_ALL}")
        planner = PlannerAgent()
        subtasks = planner.plan(task)
        
        print(f"\n{Fore.GREEN}✅ Planning completed!{Style.RESET_ALL}")
        print(f"Generated {len(subtasks)} subtasks:")
        for i, subtask in enumerate(subtasks, 1):
            print(f"  {i}. {subtask}")
        
        # Phase 2: Coding
        print(f"\n{Fore.BLUE}💻 Phase 2: Coding{Style.RESET_ALL}")
        coder = CoderAgent()
        
        # Set up project context
        context = {
            'project_type': 'Python Web Application',
            'framework': 'Flask',
            'dependencies': ['flask']
        }
        
        code_results = coder.batch_code(subtasks, context)
        
        print(f"\n{Fore.GREEN}✅ Coding completed!{Style.RESET_ALL}")
        print(f"Generated code for {len(code_results)} subtasks")
        
        # Show summary of generated files
        print(f"\n{Fore.CYAN}📁 Generated Files:{Style.RESET_ALL}")
        for i, (subtask, result) in enumerate(code_results.items(), 1):
            filename = result.get('filename', 'unknown.py')
            description = result.get('description', 'No description')
            print(f"  {i}. {filename} - {description}")
        
        # Show all dependencies
        all_deps = coder.extract_dependencies(code_results)
        if all_deps:
            print(f"\n{Fore.MAGENTA}📦 Required Dependencies:{Style.RESET_ALL}")
            for dep in sorted(all_deps):
                print(f"  - {dep}")
        
        # Phase 3: Debugging
        print(f"\n{Fore.BLUE}🔍 Phase 3: Debugging{Style.RESET_ALL}")
        debugger = DebuggerAgent()
        debug_results = debugger.batch_debug(code_results, context)

        print(f"\n{Fore.GREEN}✅ Debugging completed!{Style.RESET_ALL}")

        # Show debugging summary
        total_files = len(debug_results)
        total_issues = 0
        avg_score = 0

        for filename, result in debug_results.items():
            score = result.get('score', 0)
            avg_score += score

            syntax_errors = len(result.get('syntax_errors', []))
            logic_issues = len(result.get('logic_issues', []))
            security_issues = len(result.get('security_issues', []))
            performance_issues = len(result.get('performance_issues', []))

            file_issues = syntax_errors + logic_issues + security_issues + performance_issues
            total_issues += file_issues

        avg_score = avg_score / total_files if total_files > 0 else 0

        print(f"\n{Fore.CYAN}🔍 Debug Summary:{Style.RESET_ALL}")
        print(f"  Files analyzed: {total_files}")
        print(f"  Total issues found: {total_issues}")
        print(f"  Average code quality: {avg_score:.1f}/10")

        if avg_score >= 8:
            print(f"  Overall assessment: {Fore.GREEN}✅ Excellent code quality{Style.RESET_ALL}")
        elif avg_score >= 6:
            print(f"  Overall assessment: {Fore.YELLOW}⚠️  Good code with minor issues{Style.RESET_ALL}")
        elif avg_score >= 4:
            print(f"  Overall assessment: {Fore.RED}❌ Code needs improvement{Style.RESET_ALL}")
        else:
            print(f"  Overall assessment: {Fore.RED}🚨 Major issues found{Style.RESET_ALL}")

        # Phase 4: Review
        print(f"\n{Fore.BLUE}📝 Phase 4: Code Review{Style.RESET_ALL}")
        reviewer = ReviewerAgent()
        review_results = reviewer.batch_review(code_results, debug_results, context)

        print(f"\n{Fore.GREEN}✅ Code review completed!{Style.RESET_ALL}")

        # Generate project-wide review
        project_review = reviewer.generate_project_review(review_results, debug_results, context)

        # Show review summary
        overall_score = project_review.get('overall_score', 0)
        files_reviewed = project_review.get('files_reviewed', 0)

        print(f"\n{Fore.CYAN}📝 Review Summary:{Style.RESET_ALL}")
        print(f"  Files reviewed: {files_reviewed}")
        print(f"  Overall code quality: {overall_score:.1f}/10")

        # Show category scores
        category_scores = project_review.get('category_scores', {})
        print(f"\n{Fore.CYAN}📊 Category Breakdown:{Style.RESET_ALL}")
        for category, score in category_scores.items():
            category_name = category.replace('_', ' ').title()
            print(f"  {category_name}: {score:.1f}/10")

        if overall_score >= 8:
            print(f"  Project assessment: {Fore.GREEN}🌟 Outstanding code quality{Style.RESET_ALL}")
        elif overall_score >= 7:
            print(f"  Project assessment: {Fore.GREEN}✅ Excellent code quality{Style.RESET_ALL}")
        elif overall_score >= 6:
            print(f"  Project assessment: {Fore.YELLOW}⚠️  Good code with improvements possible{Style.RESET_ALL}")
        elif overall_score >= 4:
            print(f"  Project assessment: {Fore.RED}❌ Code needs significant improvement{Style.RESET_ALL}")
        else:
            print(f"  Project assessment: {Fore.RED}🚨 Poor code quality - major refactoring needed{Style.RESET_ALL}")

        # Show top recommendations
        recommendations = project_review.get('recommendations', [])
        if recommendations:
            print(f"\n{Fore.MAGENTA}🚀 Top Recommendations:{Style.RESET_ALL}")
            for i, rec in enumerate(recommendations[:3], 1):  # Show top 3
                print(f"  {i}. {rec}")

        print(f"\n{Fore.GREEN}🎉 AgentMesh Pipeline Complete!{Style.RESET_ALL}")

        # Option to save all results
        save_code = input(f"\n{Fore.CYAN}Save all results (code, debug report, review report)? (y/N): {Style.RESET_ALL}").lower().strip()
        if save_code == 'y':
            save_generated_code(code_results)
            save_debug_report(debug_results)
            save_review_report(review_results, project_review)

    except Exception as e:
        print(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}")
        return

def save_generated_code(code_results):
    """Save generated code to files"""
    output_dir = "generated_code"

    try:
        os.makedirs(output_dir, exist_ok=True)
        print(f"\n{Fore.BLUE}💾 Saving code to {output_dir}/ directory...{Style.RESET_ALL}")

        # Keep track of used filenames to avoid duplicates
        used_filenames = {}

        for i, (subtask, result) in enumerate(code_results.items(), 1):
            base_filename = result.get('filename', f'subtask_{i}.py')
            code = result.get('code', '# No code generated')
            description = result.get('description', '')
            notes = result.get('notes', '')

            # Handle duplicate filenames by adding a counter
            filename = base_filename
            if filename in used_filenames:
                used_filenames[filename] += 1
                name, ext = os.path.splitext(filename)
                filename = f"{name}_{used_filenames[filename]}{ext}"
            else:
                used_filenames[base_filename] = 0

            # Create file with header comment
            file_content = f'''"""
Generated by AgentMesh AI Coding System
Subtask: {subtask}
Description: {description}
{f"Notes: {notes}" if notes else ""}
"""

{code}
'''

            filepath = os.path.join(output_dir, filename)
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(file_content)
                print(f"  ✅ Saved: {filename}")
            except Exception as e:
                print(f"  ❌ Failed to save {filename}: {str(e)}")

        print(f"\n{Fore.GREEN}📁 Code saved to {output_dir}/ directory{Style.RESET_ALL}")

        # Also create a requirements.txt file with all dependencies
        try:
            all_deps = []
            for result in code_results.values():
                if isinstance(result.get('dependencies'), list):
                    all_deps.extend(result['dependencies'])

            unique_deps = sorted(set(dep for dep in all_deps if dep and dep != 'subprocess' and dep != 'sys'))

            if unique_deps:
                req_filepath = os.path.join(output_dir, 'requirements_generated.txt')
                with open(req_filepath, 'w', encoding='utf-8') as f:
                    f.write("# Generated dependencies for the Flask API project\n")
                    for dep in unique_deps:
                        f.write(f"{dep}\n")
                print(f"  ✅ Saved: requirements_generated.txt")

        except Exception as e:
            print(f"  ⚠️  Could not create requirements file: {str(e)}")

    except Exception as e:
        print(f"{Fore.RED}❌ Error creating output directory: {str(e)}{Style.RESET_ALL}")

def save_debug_report(debug_results):
    """Save debug report to a file"""
    output_dir = "generated_code"

    try:
        from agents.debugger_agent import DebuggerAgent
        debugger = DebuggerAgent()
        report = debugger.generate_debug_report(debug_results)

        report_file = os.path.join(output_dir, "debug_report.txt")
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)

        print(f"  ✅ Saved: debug_report.txt")

    except Exception as e:
        print(f"  ❌ Failed to save debug report: {str(e)}")

def save_review_report(review_results, project_review):
    """Save code review report to a file"""
    output_dir = "generated_code"

    try:
        from agents.reviewer_agent import ReviewerAgent
        reviewer = ReviewerAgent()
        report = reviewer.generate_review_report(review_results, project_review)

        report_file = os.path.join(output_dir, "review_report.txt")
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)

        print(f"  ✅ Saved: review_report.txt")

    except Exception as e:
        print(f"  ❌ Failed to save review report: {str(e)}")

if __name__ == "__main__":
    main()
