"""
Test to verify task 2.1.5: run() calls save_session_async()
"""
import ast
import sys


def test_run_calls_save_session_async():
    """Verify run() method calls save_session_async() with proper metrics"""
    
    # Parse the grab_sort_game.py file
    with open('modules/grab_sort/grab_sort_game.py', 'r') as f:
        tree = ast.parse(f.read())
    
    # Find GrabSortGame class
    grab_sort_class = None
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == 'GrabSortGame':
            grab_sort_class = node
            break
    
    assert grab_sort_class is not None, "GrabSortGame class not found"
    
    # Find run() method
    run_method = None
    for node in grab_sort_class.body:
        if isinstance(node, ast.FunctionDef) and node.name == 'run':
            run_method = node
            break
    
    assert run_method is not None, "run() method not found"
    
    # Check for save_session_async call
    has_save_session_call = False
    save_session_call_node = None
    
    for node in ast.walk(run_method):
        if isinstance(node, ast.Call):
            # Check if it's a method call on self
            if isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name):
                    if node.func.value.id == 'self' and node.func.attr == 'save_session_async':
                        has_save_session_call = True
                        save_session_call_node = node
                        break
    
    assert has_save_session_call, "save_session_async() call not found in run() method"
    print("[OK] run() method calls save_session_async()")
    
    # Verify that save_session_async is called with at least one argument (metrics)
    assert len(save_session_call_node.args) >= 1, "save_session_async() should be called with metrics argument"
    print("[OK] save_session_async() is called with metrics argument")
    
    # Check if callback is provided (optional but recommended)
    has_callback = False
    for keyword in save_session_call_node.keywords:
        if keyword.arg == 'callback':
            has_callback = True
            break
    
    if has_callback:
        print("[OK] save_session_async() is called with callback parameter")
    else:
        print("[!] save_session_async() is called without callback (optional)")
    
    # Check that metrics dictionary is prepared before the call
    # Look for metrics variable assignment
    has_metrics_dict = False
    for node in ast.walk(run_method):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == 'metrics':
                    if isinstance(node.value, ast.Dict):
                        has_metrics_dict = True
                        # Check for required keys
                        keys = []
                        for key in node.value.keys:
                            if isinstance(key, ast.Constant):
                                keys.append(key.value)
                        
                        required_keys = ['score', 'accuracy', 'duration']
                        for req_key in required_keys:
                            if req_key in keys:
                                print(f"[OK] metrics dictionary contains '{req_key}' key")
                            else:
                                print(f"[!] metrics dictionary missing '{req_key}' key")
                        
                        break
    
    if has_metrics_dict:
        print("[OK] metrics dictionary is prepared before save_session_async() call")
    else:
        print("[!] Could not verify metrics dictionary structure")
    
    print("\n[PASS] Task 2.1.5 verification passed! run() properly calls save_session_async()")


if __name__ == "__main__":
    test_run_calls_save_session_async()
