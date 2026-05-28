"""Test script to verify Grab & Sort layout with new sorting questions."""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Test loading sorting questions
import json

def test_sorting_files():
    """Test that sorting question files exist and have correct format."""
    categories = ["animals", "colors", "fruits", "vegetables"]
    
    for category in categories:
        filepath = f"assets/data/sorting_{category}.json"
        print(f"\nTesting {filepath}...")
        
        try:
            with open(filepath, 'r') as f:
                questions = json.load(f)
            
            print(f"  ✓ Loaded {len(questions)} questions")
            
            # Check format
            if questions:
                q = questions[0]
                print(f"  Sample question: {q['question_text']}")
                print(f"  Options: {[opt['text'] for opt in q['options']]}")
                print(f"  Correct: {q['options'][q['correct_option']]['text']}")
                
                # Extract bins and objects
                bins_set = set()
                objects_list = []
                
                for question in questions:
                    correct_idx = question["correct_option"]
                    correct_option = question["options"][correct_idx]
                    bin_name = correct_option.get("text", "")
                    bins_set.add(bin_name)
                    
                    # Extract object name
                    question_text = question.get("question_text", "")
                    if "Sort " in question_text:
                        object_name = question_text.replace("Sort ", "").strip()
                    else:
                        object_name = bin_name
                    
                    color = correct_option.get("color", [128, 128, 128])
                    objects_list.append((object_name, bin_name, tuple(color)))
                
                print(f"  Bins: {sorted(list(bins_set))}")
                print(f"  Objects (first 3): {objects_list[:3]}")
                
        except Exception as e:
            print(f"  ✗ Error: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("GRAB & SORT LAYOUT TEST")
    print("=" * 60)
    
    test_sorting_files()
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)
    print("\nTo test the game visually:")
    print("  python main.py")
    print("  Select 'Grab & Sort' from the menu")
    print("\nExpected layout:")
    print("  TOP ROW: Draggable items (e.g., APPLE, CARROT, MANGO)")
    print("  BOTTOM ROW: Category bins (e.g., Fruits, Vegetables)")
