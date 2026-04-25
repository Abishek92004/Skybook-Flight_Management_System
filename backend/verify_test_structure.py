# -*- coding: utf-8 -*-
"""
Simple verification script to check test structure without running Hypothesis.
This validates that the test file is properly structured.
"""

import ast
import sys

def verify_test_file(filename):
    """Verify the test file has the correct structure."""
    with open(filename, 'r') as f:
        content = f.read()
    
    # Parse the AST
    try:
        tree = ast.parse(content)
    except SyntaxError as e:
        print("ERROR: Syntax error in {}: {}".format(filename, e))
        return False
    
    # Check for required imports
    required_imports = ['hypothesis', 'fastapi', 'sqlalchemy']
    imports_found = []
    
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports_found.append(alias.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports_found.append(node.module.split('.')[0])
    
    missing_imports = [imp for imp in required_imports if imp not in imports_found]
    if missing_imports:
        print("WARNING: Missing imports: {}".format(missing_imports))
    
    # Check for test functions
    test_functions = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            if node.name.startswith('test_'):
                test_functions.append(node.name)
                
                # Check for @given decorator
                has_given = any(
                    isinstance(dec, ast.Call) and 
                    (getattr(dec.func, 'id', None) == 'given' or 
                     getattr(dec.func, 'attr', None) == 'given')
                    for dec in node.decorator_list
                )
                
                if has_given:
                    print("OK: Found property test: {}".format(node.name))
                else:
                    print("OK: Found test function: {}".format(node.name))
    
    if not test_functions:
        print("ERROR: No test functions found in {}".format(filename))
        return False
    
    print("\nOK: Test file structure is valid")
    print("OK: Found {} test function(s)".format(len(test_functions)))
    return True

if __name__ == "__main__":
    filename = "test_property_booking_list_response_completeness.py"
    success = verify_test_file(filename)
    sys.exit(0 if success else 1)
