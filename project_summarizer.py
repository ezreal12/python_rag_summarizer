#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Python Project Summarizer

This script analyzes a Python project directory, extracting information about all Python files
including their functions, methods, and associated documentation.
"""

import os
import ast
import json
import argparse
from typing import Dict, List, Optional, Any, Union


def load_or_create_config(config_file: str = "project_summarizer_config.json") -> Dict[str, Any]:
    """
    Load configuration from JSON file or create default config if file doesn't exist.
    
    Args:
        config_file: Path to the configuration file.
        
    Returns:
        Dictionary containing configuration settings.
    """
    default_config = {
        "exclude_dirs": ["venv", "__pycache__", ".git", ".idea", ".vscode", "build", "dist", "node_modules"],
        "output_file": "project_summary.txt"
    }
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
            print(f"Loaded configuration from {config_file}")
            return config
    except FileNotFoundError:
        # Config file doesn't exist, create it with default settings
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=4)
            print(f"Created default configuration file: {config_file}")
            return default_config
    except json.JSONDecodeError:
        # Config file exists but is invalid JSON
        print(f"Error: {config_file} is not a valid JSON file. Using default configuration.")
        return default_config


def extract_function_info(node: Union[ast.FunctionDef, ast.AsyncFunctionDef], source_lines: List[str], is_method: bool = False) -> Dict[str, Any]:
    """
    Extract information from a function or method definition.
    
    Args:
        node: The AST node representing the function/method.
        source_lines: The source code lines.
        is_method: Whether this is a method in a class.
        
    Returns:
        Dictionary containing function/method metadata.
    """
    # Extract function name
    func_name = node.name
    
    # Extract parameters
    params = []
    
    # Skip 'self' or 'cls' parameter in string representation if it's a method
    start_idx = 1 if is_method and node.args.args and node.args.args[0].arg in ('self', 'cls') else 0
    
    # Process positional arguments
    for arg in node.args.args[start_idx:]:
        arg_str = arg.arg
        # Add type annotation if present
        if getattr(arg, 'annotation', None) and arg.annotation is not None:
            try:
                arg_str += f": {ast.unparse(arg.annotation)}"
            except (AttributeError, ValueError):
                # For Python 3.8 or earlier which might not have ast.unparse
                arg_str += ": <annotation>"
        params.append(arg_str)
    
    # Process keyword-only arguments
    for arg in node.args.kwonlyargs:
        arg_str = arg.arg
        # Add type annotation if present
        if getattr(arg, 'annotation', None) and arg.annotation is not None:
            try:
                arg_str += f": {ast.unparse(arg.annotation)}"
            except (AttributeError, ValueError):
                arg_str += ": <annotation>"
        params.append(arg_str)
    
    # Extract defaults for positional arguments
    defaults = node.args.defaults
    if defaults:
        # Apply defaults to the last len(defaults) parameters
        default_offset = len(node.args.args) - len(defaults)
        for i, default in enumerate(defaults):
            if i + default_offset >= start_idx:  # Skip defaults for 'self'/'cls'
                param_idx = i + default_offset - start_idx
                if param_idx < len(params):  # Safety check
                    try:
                        params[param_idx] += f" = {ast.unparse(default)}"
                    except (AttributeError, ValueError):
                        params[param_idx] += " = <default>"
    
    # Extract defaults for keyword-only arguments
    for i, default in enumerate(node.args.kw_defaults):
        if default is not None:  # kw_defaults can contain None for args without defaults
            param_idx = len(node.args.args) - start_idx + i
            if param_idx < len(params):  # Safety check
                try:
                    params[param_idx] += f" = {ast.unparse(default)}"
                except (AttributeError, ValueError):
                    params[param_idx] += " = <default>"
    
    # Extract *args and **kwargs if present
    if node.args.vararg:
        vararg_str = f"*{node.args.vararg.arg}"
        if getattr(node.args.vararg, 'annotation', None) and node.args.vararg.annotation is not None:
            try:
                vararg_str += f": {ast.unparse(node.args.vararg.annotation)}"
            except (AttributeError, ValueError):
                vararg_str += ": <annotation>"
        params.append(vararg_str)
    
    if node.args.kwarg:
        kwarg_str = f"**{node.args.kwarg.arg}"
        if getattr(node.args.kwarg, 'annotation', None) and node.args.kwarg.annotation is not None:
            try:
                kwarg_str += f": {ast.unparse(node.args.kwarg.annotation)}"
            except (AttributeError, ValueError):
                kwarg_str += ": <annotation>"
        params.append(kwarg_str)
    
    # Extract return annotation if present
    returns = None
    if node.returns:
        try:
            returns = ast.unparse(node.returns)
        except (AttributeError, ValueError):
            returns = "<return annotation>"
    
    # Extract docstring
    docstring = ast.get_docstring(node)
    
    # Extract comments from function body and preceding lines
    comments = []
    # Get function line span
    func_start_line = node.lineno - 1  # AST lines are 1-indexed, list indices are 0-indexed
    func_end_line = func_start_line
    for item in node.body:
        if hasattr(item, 'lineno'):
            func_end_line = max(func_end_line, item.lineno)
    
    # Check for comments preceding the function
    for i in range(max(0, func_start_line - 3), func_start_line):
        if i < len(source_lines):
            line = source_lines[i].strip()
            if line.startswith('#'):
                comments.append(line)
    
    # Check for comments in the function body
    for i in range(func_start_line, min(func_end_line + 1, len(source_lines))):
        line = source_lines[i].strip()
        if '#' in line:
            comment_part = line[line.index('#'):].strip()
            comments.append(comment_part)
    
    # Add function info to the list
    return {
        "name": func_name,
        "parameters": params,
        "returns": returns,
        "docstring": docstring,
        "comments": comments,
        "is_async": isinstance(node, ast.AsyncFunctionDef)
    }


def extract_class_info(node: ast.ClassDef, source_lines: List[str]) -> Dict[str, Any]:
    """
    Extract information from a class definition.
    
    Args:
        node: The AST node representing the class.
        source_lines: The source code lines.
        
    Returns:
        Dictionary containing class metadata.
    """
    # Extract class name
    class_name = node.name
    
    # Extract base classes
    bases = []
    for base in node.bases:
        try:
            bases.append(ast.unparse(base))
        except (AttributeError, ValueError):
            bases.append("<base class>")
    
    # Extract docstring
    docstring = ast.get_docstring(node)
    
    # Extract comments for the class
    comments = []
    # Get class line span
    class_start_line = node.lineno - 1  # AST lines are 1-indexed, list indices are 0-indexed
    
    # Check for comments preceding the class
    for i in range(max(0, class_start_line - 3), class_start_line):
        if i < len(source_lines):
            line = source_lines[i].strip()
            if line.startswith('#'):
                comments.append(line)
    
    # Extract methods
    methods = []
    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods.append(extract_function_info(item, source_lines, is_method=True))
    
    # Add class info
    return {
        "name": class_name,
        "bases": bases,
        "docstring": docstring,
        "comments": comments,
        "methods": methods
    }


def extract_file_info(file_path: str) -> Dict[str, Any]:
    """
    Extract information from a Python file.
    
    Args:
        file_path: Path to the Python file.
        
    Returns:
        Dictionary containing file metadata.
    """
    info = {
        "functions": [],
        "classes": []
    }
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            file_content = f.read()
            source_lines = file_content.splitlines()
        
        # Parse the file content into an AST
        tree = ast.parse(file_content)
        
        # Extract module docstring
        module_docstring = ast.get_docstring(tree)
        if module_docstring:
            info["module_docstring"] = module_docstring
        
        # Extract module comments (non-docstring comments at the top of the file)
        module_comments = []
        for line in source_lines:
            line = line.strip()
            if not line or line.startswith('"""') or line.startswith("'''"):
                continue
            if line.startswith('#'):
                module_comments.append(line)
            elif line:  # Stop at the first non-comment, non-empty line
                break
        
        if module_comments:
            info["module_comments"] = module_comments
        
        # Extract top-level items
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                info["functions"].append(extract_function_info(node, source_lines))
            elif isinstance(node, ast.ClassDef):
                info["classes"].append(extract_class_info(node, source_lines))
        
        return info
    
    except Exception as e:
        print(f"Error processing file {file_path}: {e}")
        return info


def process_project(root_dir: str, config: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """
    Process all Python files in a project directory.
    
    Args:
        root_dir: Root directory of the project.
        config: Configuration dictionary.
        
    Returns:
        Dictionary mapping file paths to file information.
    """
    exclude_dirs = set(config.get("exclude_dirs", []))
    project_info = {}
    
    for root, dirs, files in os.walk(root_dir):
        # Modify dirs in-place to exclude directories in the exclude list
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, root_dir)
                print(f"처리 중: {rel_path}")
                project_info[rel_path] = extract_file_info(file_path)
    
    return project_info


def generate_summary(project_info: Dict[str, Dict[str, Any]], output_file: str) -> None:
    """
    Generate a summary text file from the project information.
    
    Args:
        project_info: Dictionary mapping file paths to file information.
        output_file: Path to the output summary file.
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# PROJECT SUMMARY\n\n")
        
        # Sort files for a more organized output
        sorted_files = sorted(project_info.keys())
        
        for file_path in sorted_files:
            file_info = project_info[file_path]
            
            f.write(f"## {file_path}\n\n")
            
            # Write module docstring if available
            if "module_docstring" in file_info:
                f.write("### Module Description\n")
                f.write(f"{file_info['module_docstring']}\n\n")
            
            # Write module comments if available
            if "module_comments" in file_info and file_info["module_comments"]:
                f.write("### Module Comments\n")
                for comment in file_info["module_comments"]:
                    f.write(f"{comment}\n")
                f.write("\n")
            
            # Write functions
            if file_info["functions"]:
                f.write("### Functions\n\n")
                for func in file_info["functions"]:
                    # Format function signature
                    async_prefix = "async " if func["is_async"] else ""
                    param_str = ", ".join(func["parameters"])
                    return_annotation = f" -> {func['returns']}" if func["returns"] else ""
                    
                    f.write(f"#### {async_prefix}def {func['name']}({param_str}){return_annotation}\n\n")
                    
                    # Write docstring
                    if func["docstring"]:
                        f.write(f"**Docstring:**\n```\n{func['docstring']}\n```\n\n")
                    
                    # Write comments
                    if func["comments"]:
                        f.write("**Comments:**\n")
                        for comment in func["comments"]:
                            f.write(f"- {comment}\n")
                        f.write("\n")
            
            # Write classes
            if file_info["classes"]:
                f.write("### Classes\n\n")
                for cls in file_info["classes"]:
                    # Format class definition
                    base_str = f"({', '.join(cls['bases'])})" if cls["bases"] else ""
                    f.write(f"#### class {cls['name']}{base_str}\n\n")
                    
                    # Write docstring
                    if cls["docstring"]:
                        f.write(f"**Docstring:**\n```\n{cls['docstring']}\n```\n\n")
                    
                    # Write comments
                    if cls["comments"]:
                        f.write("**Comments:**\n")
                        for comment in cls["comments"]:
                            f.write(f"- {comment}\n")
                        f.write("\n")
                    
                    # Write methods
                    if cls["methods"]:
                        f.write("**Methods:**\n\n")
                        for method in cls["methods"]:
                            # Format method signature
                            async_prefix = "async " if method["is_async"] else ""
                            param_str = ", ".join(method["parameters"])
                            return_annotation = f" -> {method['returns']}" if method["returns"] else ""
                            
                            f.write(f"##### {async_prefix}def {method['name']}({param_str}){return_annotation}\n\n")
                            
                            # Write docstring
                            if method["docstring"]:
                                f.write(f"**Docstring:**\n```\n{method['docstring']}\n```\n\n")
                            
                            # Write comments
                            if method["comments"]:
                                f.write("**Comments:**\n")
                                for comment in method["comments"]:
                                    f.write(f"- {comment}\n")
                                f.write("\n")
            
            f.write("\n---\n\n")  # Separator between files
        
        f.write("\nEnd of Project Summary\n")


def main():
    """Main entry point of the program."""
    parser = argparse.ArgumentParser(description='파이썬 프로젝트 요약 도구')
    parser.add_argument('--project', '-p', default='.', help='요약할 프로젝트의 루트 디렉토리 (기본값: 현재 디렉토리)')
    parser.add_argument('--config', '-c', default='project_summarizer_config.json', help='설정 파일 경로')
    parser.add_argument('--output', '-o', help='출력 요약 파일 경로 (설정 파일의 값을 덮어씁니다)')
    
    args = parser.parse_args()
    
    print(f"프로젝트 요약 도구 시작...")
    print(f"프로젝트 디렉토리: {os.path.abspath(args.project)}")
    
    # 설정 파일 로드 또는 생성
    config = load_or_create_config(args.config)
    
    # 명령줄에서 출력 파일이 지정된 경우 설정 덮어쓰기
    if args.output:
        config['output_file'] = args.output
    
    # 프로젝트 처리
    project_info = process_project(args.project, config)
    
    # 요약 파일 생성
    output_file = config['output_file']
    generate_summary(project_info, output_file)
    
    print(f"요약이 다음 위치에 생성되었습니다: {os.path.abspath(output_file)}")

# python project_summarizer.py --project /home/ubuntu/Celine --output /home/ubuntu/Celine_test.txt
if __name__ == "__main__":
    main()