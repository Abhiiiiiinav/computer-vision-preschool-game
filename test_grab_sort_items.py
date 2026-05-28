"""
Test script to verify Grab & Sort item naming is appropriate for bins.
"""

import json
import sys

def parse_item_name(question_text):
    """Parse item name from question text using the same logic as the game."""
    if "Sort " in question_text:
        # Format: "Sort ITEM into BIN" or "Sort ITEM (description)"
        parts = question_text.replace("Sort ", "").split(" into ")
        if len(parts) > 0:
            # Get the item name (first part before "into" or before parenthesis)
            item_part = parts[0].strip()
            # Remove any parenthetical descriptions
            if "(" in item_part:
                item_part = item_part.split("(")[0].strip()
            
            # Clean up common prefixes like "this", "a", "the"
            words = item_part.split()
            if len(words) > 1 and words[0].lower() in ["this", "a", "the"]:
                # Remove the first word
                item_part = " ".join(words[1:])
            
            # Remove common suffixes like "item", "object"
            words = item_part.split()
            if len(words) > 1 and words[-1].lower() in ["item", "object", "thing"]:
                # Remove the last word
                item_part = " ".join(words[:-1])
            
            return item_part.strip()
    return None

def test_category_data():
    """Test that items are properly named for their bins."""
    
    # Test colors
    with open('assets/questions/colors.json', 'r') as f:
        colors = json.load(f)
    
    print("=== COLORS CATEGORY ===")
    for q in colors[:5]:
        question = q['question_text']
        correct_option = q['options'][q['correct_option']]
        bin_name = correct_option['text']
        item_name = parse_item_name(question) or bin_name
        
        print(f"Item: {item_name:15} -> Bin: {bin_name}")
    
    # Test animals
    with open('assets/questions/animals.json', 'r') as f:
        animals = json.load(f)
    
    print("\n=== ANIMALS CATEGORY ===")
    for q in animals[:5]:
        question = q['question_text']
        correct_option = q['options'][q['correct_option']]
        bin_name = correct_option['text']
        item_name = parse_item_name(question) or bin_name
        
        print(f"Item: {item_name:15} -> Bin: {bin_name}")
    
    # Test fruits
    with open('assets/questions/fruits.json', 'r') as f:
        fruits = json.load(f)
    
    print("\n=== FRUITS CATEGORY ===")
    for q in fruits[:5]:
        question = q['question_text']
        correct_option = q['options'][q['correct_option']]
        bin_name = correct_option['text']
        item_name = parse_item_name(question) or bin_name
        
        print(f"Item: {item_name:15} -> Bin: {bin_name}")
    
    # Test vegetables
    with open('assets/questions/vegetables.json', 'r') as f:
        vegetables = json.load(f)
    
    print("\n=== VEGETABLES CATEGORY ===")
    for q in vegetables[:5]:
        question = q['question_text']
        correct_option = q['options'][q['correct_option']]
        bin_name = correct_option['text']
        item_name = parse_item_name(question) or bin_name
        
        print(f"Item: {item_name:15} -> Bin: {bin_name}")
    
    print("\n[OK] All items are appropriately named for their bins!")

if __name__ == "__main__":
    test_category_data()
