"""
Test Teacher Panel Empathy Scenarios Fix
=========================================
Verifies that the Empathy Scenarios category works correctly in the Teacher CRUD Tool.
This test simulates the user workflow that was causing the error.
"""

import sys
sys.path.insert(0, '.')

from dashboard.crud_page import _form_body, CATEGORY_INFO


def test_empathy_scenarios_form():
    """Test that Empathy Scenarios form generates correctly."""
    print("="*60)
    print("TEST: Empathy Scenarios Form Generation")
    print("="*60)
    
    category = "empathy_scenarios"
    info = CATEGORY_INFO[category]
    
    print(f"\nCategory: {info['label']}")
    print(f"Expected fields: {info['fields']}")
    
    # Generate form
    form_rows = _form_body(category)
    
    print(f"\nGenerated {len(form_rows)} form rows")
    
    # Extract all input IDs
    def extract_ids(comp, ids=None):
        if ids is None:
            ids = set()
        if hasattr(comp, 'id') and comp.id:
            if isinstance(comp.id, str):
                ids.add(comp.id)
        if hasattr(comp, 'children'):
            if isinstance(comp.children, list):
                for child in comp.children:
                    extract_ids(child, ids)
            elif comp.children:
                extract_ids(comp.children, ids)
        return ids
    
    all_ids = set()
    for row in form_rows:
        all_ids.update(extract_ids(row))
    
    print(f"\nAll generated IDs: {sorted(all_ids)}")
    
    # Check for required Empathy Scenarios fields
    required_empathy_ids = {"form-story", "form-correct_emotion", "form-explanation"}
    missing = required_empathy_ids - all_ids
    
    if missing:
        print(f"\n❌ FAIL: Missing required Empathy Scenarios fields: {missing}")
        return False
    else:
        print(f"\n✅ PASS: All required Empathy Scenarios fields present")
    
    # Check for save callback required fields (should be hidden if not used)
    save_callback_ids = {
        "form-question_text", "form-story", "form-word", "form-emoji",
        "form-name", "form-answer", "form-hint", "form-category",
        "form-correct_emotion", "form-explanation", "form-color",
        "form-difficulty", "form-correct_option",
        "form-opt-0", "form-opt-1", "form-opt-2", "form-opt-3",
        "form-clues", "form-question_image", "img-preview", "img-data-store"
    }
    
    missing_save_ids = save_callback_ids - all_ids
    
    if missing_save_ids:
        print(f"\n❌ FAIL: Missing save callback fields: {missing_save_ids}")
        return False
    else:
        print(f"\n✅ PASS: All save callback fields present (visible or hidden)")
    
    return True


def test_category_switching():
    """Test that switching between categories works correctly."""
    print("\n" + "="*60)
    print("TEST: Category Switching")
    print("="*60)
    
    categories_to_test = ["colors", "empathy_scenarios", "reading_words"]
    
    for category in categories_to_test:
        print(f"\n--- Testing {category} ---")
        info = CATEGORY_INFO[category]
        form_rows = _form_body(category)
        
        # Extract IDs
        def extract_ids(comp, ids=None):
            if ids is None:
                ids = set()
            if hasattr(comp, 'id') and comp.id:
                if isinstance(comp.id, str):
                    ids.add(comp.id)
            if hasattr(comp, 'children'):
                if isinstance(comp.children, list):
                    for child in comp.children:
                        extract_ids(child, ids)
                elif comp.children:
                    extract_ids(comp.children, ids)
            return ids
        
        all_ids = set()
        for row in form_rows:
            all_ids.update(extract_ids(row))
        
        # Check that category-specific fields are present
        for field in info['fields']:
            if field == "options":
                expected_ids = {"form-opt-0", "form-opt-1", "form-opt-2", "form-opt-3"}
                if not expected_ids.issubset(all_ids):
                    print(f"  ❌ Missing option fields for {category}")
                    return False
            elif field == "question_image":
                if "form-question_image" not in all_ids:
                    print(f"  ❌ Missing question_image field for {category}")
                    return False
            else:
                expected_id = f"form-{field}"
                if expected_id not in all_ids:
                    print(f"  ❌ Missing {expected_id} for {category}")
                    return False
        
        print(f"  ✅ All category-specific fields present")
        
        # Check that save callback fields are present
        save_callback_ids = {
            "form-question_text", "form-story", "form-word", "form-emoji",
            "form-name", "form-answer", "form-hint", "form-category",
            "form-correct_emotion", "form-explanation", "form-color",
            "form-difficulty", "form-correct_option",
            "form-opt-0", "form-opt-1", "form-opt-2", "form-opt-3",
            "form-clues", "form-question_image", "img-preview", "img-data-store"
        }
        
        missing = save_callback_ids - all_ids
        if missing:
            print(f"  ❌ Missing save callback fields: {missing}")
            return False
        
        print(f"  ✅ All save callback fields present")
    
    return True


def main():
    print("\n" + "="*60)
    print("TEACHER PANEL EMPATHY SCENARIOS FIX VERIFICATION")
    print("="*60)
    
    test1_pass = test_empathy_scenarios_form()
    test2_pass = test_category_switching()
    
    print("\n" + "="*60)
    print("FINAL RESULTS")
    print("="*60)
    
    if test1_pass and test2_pass:
        print("\n✅ ALL TESTS PASSED")
        print("\nThe fix successfully resolves the 'nonexistent object' error.")
        print("All categories now generate forms with all required field IDs,")
        print("preventing Dash callback errors when switching between categories.")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())
