"""
Test Teacher Edit Panel Fix
============================
Verifies that the form generates all required field IDs for all categories,
preventing the "nonexistent object" Dash callback error.
"""

import sys
sys.path.insert(0, '.')

from dashboard.crud_page import _form_body, CATEGORY_INFO


def extract_input_ids(form_rows):
    """Extract all input IDs from form rows."""
    ids = set()
    
    def extract_from_component(comp):
        if hasattr(comp, 'id') and comp.id:
            if isinstance(comp.id, str):
                ids.add(comp.id)
        if hasattr(comp, 'children'):
            if isinstance(comp.children, list):
                for child in comp.children:
                    extract_from_component(child)
            elif comp.children:
                extract_from_component(comp.children)
    
    for row in form_rows:
        extract_from_component(row)
    
    return ids


def test_all_categories_have_required_fields():
    """Test that all categories generate forms with all required field IDs."""
    
    # All field IDs that the save callback expects
    required_ids = {
        "form-question_text", "form-story", "form-word", "form-emoji",
        "form-name", "form-answer", "form-hint", "form-category",
        "form-correct_emotion", "form-explanation", "form-color",
        "form-difficulty", "form-correct_option",
        "form-opt-0", "form-opt-1", "form-opt-2", "form-opt-3",
        "form-clues", "form-question_image", "img-preview", "img-data-store"
    }
    
    print("Testing all categories for required field IDs...\n")
    
    for category_name in CATEGORY_INFO.keys():
        print(f"Category: {category_name}")
        form_rows = _form_body(category_name)
        generated_ids = extract_input_ids(form_rows)
        
        print(f"  Generated IDs: {sorted(generated_ids)}")
        
        # Check which required IDs are missing
        missing_ids = required_ids - generated_ids
        if missing_ids:
            print(f"  ❌ MISSING IDs: {sorted(missing_ids)}")
        else:
            print(f"  ✅ All required IDs present")
        
        print()
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    all_pass = True
    for category_name in CATEGORY_INFO.keys():
        form_rows = _form_body(category_name)
        generated_ids = extract_input_ids(form_rows)
        missing_ids = required_ids - generated_ids
        
        if missing_ids:
            print(f"❌ {category_name}: Missing {len(missing_ids)} IDs")
            all_pass = False
        else:
            print(f"✅ {category_name}: All IDs present")
    
    if all_pass:
        print("\n✅ ALL CATEGORIES PASS - Fix successful!")
    else:
        print("\n❌ SOME CATEGORIES FAIL - Fix incomplete")
    
    return all_pass


if __name__ == "__main__":
    success = test_all_categories_have_required_fields()
    sys.exit(0 if success else 1)
