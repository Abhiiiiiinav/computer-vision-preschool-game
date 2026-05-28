"""
Test to verify GrabSortGame has GameAPIIntegration as parent class
"""

def test_grab_sort_has_api_integration():
    """Verify GrabSortGame inherits from GameAPIIntegration"""
    # Import using AST to avoid dependency issues
    import ast
    
    with open('modules/grab_sort/grab_sort_game.py', 'r') as f:
        tree = ast.parse(f.read())
    
    # Find GrabSortGame class
    grab_sort_class = None
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == 'GrabSortGame':
            grab_sort_class = node
            break
    
    assert grab_sort_class is not None, "GrabSortGame class not found"
    
    # Check base classes
    base_names = []
    for base in grab_sort_class.bases:
        if hasattr(base, 'id'):
            base_names.append(base.id)
        elif hasattr(base, 'attr'):
            base_names.append(base.attr)
    
    assert 'GameAPIIntegration' in base_names, f"GameAPIIntegration not in base classes: {base_names}"
    
    print("[OK] GrabSortGame has GameAPIIntegration as parent class")
    
    # Check import statement
    imports = [node for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    api_import = None
    for imp in imports:
        if imp.module == 'core.game_api_integration':
            for alias in imp.names:
                if alias.name == 'GameAPIIntegration':
                    api_import = alias
                    break
    
    assert api_import is not None, "GameAPIIntegration import not found"
    print("[OK] GameAPIIntegration is properly imported")
    
    # Check __init__ calls super().__init__
    init_method = None
    for node in grab_sort_class.body:
        if isinstance(node, ast.FunctionDef) and node.name == '__init__':
            init_method = node
            break
    
    assert init_method is not None, "__init__ method not found"
    
    # Check for super().__init__ call
    has_super_call = False
    for node in ast.walk(init_method):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Call):
                    if isinstance(node.func.value.func, ast.Name):
                        if node.func.value.func.id == 'super' and node.func.attr == '__init__':
                            has_super_call = True
                            break
    
    assert has_super_call, "super().__init__() call not found in __init__"
    print("[OK] __init__ method calls super().__init__()")
    
    print("\n[PASS] All checks passed! GrabSortGame is properly integrated with GameAPIIntegration")

if __name__ == "__main__":
    test_grab_sort_has_api_integration()
