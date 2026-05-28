# Teacher Content Management Guide

## How Teachers Can Add Words/Questions for Each Game

Teachers have **three ways** to add content to the games:

---

## Method 1: Edit Local JSON Files (Easiest - No Backend Needed)

### Location
All question files are in: `assets/questions/`

### Available Files
- `colors.json` - For grab_sort color sorting
- `animals.json` - For grab_sort animal sorting
- `shapes.json` - For grab_sort shape sorting
- `food_groups.json` - For grab_sort food sorting
- `fruits.json` - For reading game
- `vegetables.json` - For reading game
- `words.json` - For reading game (general words)
- `emotions.json` - For empathy training
- `poses.json` - For pose matching
- `characters.json` - For who's that game

### JSON Format Example

```json
[
  {
    "question": "Apple",
    "options": [
      {"text": "Red", "color": [255, 0, 0]},
      {"text": "Blue", "color": [0, 0, 255]},
      {"text": "Green", "color": [0, 255, 0]}
    ],
    "correct_option": 0,
    "category": "colors",
    "difficulty": "easy",
    "hint": "Apples are usually this color"
  },
  {
    "question": "Banana",
    "options": [
      {"text": "Yellow", "color": [255, 255, 0]},
      {"text": "Purple", "color": [128, 0, 128]},
      {"text": "Orange", "color": [255, 165, 0]}
    ],
    "correct_option": 0,
    "category": "colors",
    "difficulty": "easy",
    "hint": "Bananas are this bright color"
  }
]
```

### Steps to Add Content
1. Open the appropriate JSON file in `assets/questions/`
2. Add new entries following the format above
3. Save the file
4. Restart the game - new content loads automatically!

---

## Method 2: Use the Backend API (Recommended for Multiple Teachers)

### Prerequisites
- Backend server must be running: `python backend/main.py`
- Server runs on: `http://localhost:8000`

### API Endpoints for Teachers

#### 1. Add Questions via API
```bash
POST http://localhost:8000/api/questions
Content-Type: application/json

{
  "question": "Elephant",
  "options": [
    {"text": "Animals", "color": [100, 100, 100]},
    {"text": "Colors", "color": [255, 0, 0]},
    {"text": "Shapes", "color": [0, 255, 0]}
  ],
  "correct_option": 0,
  "category": "animals",
  "difficulty": "medium",
  "hint": "This is a large mammal"
}
```

#### 2. View All Questions
```bash
GET http://localhost:8000/api/questions?category=colors&difficulty=easy
```

#### 3. Update a Question
```bash
PUT http://localhost:8000/api/questions/{question_id}
Content-Type: application/json

{
  "question": "Updated question text",
  "difficulty": "hard"
}
```

#### 4. Delete a Question
```bash
DELETE http://localhost:8000/api/questions/{question_id}
```

### Using the API Web Interface
1. Start backend: `python backend/main.py`
2. Open browser: `http://localhost:8000/docs`
3. Use the interactive API documentation to add/edit questions

---

## Method 3: Teacher Admin Panel (Future Feature)

A web-based admin panel is planned where teachers can:
- Upload questions via forms
- Bulk import from CSV/Excel
- Preview questions before adding
- Manage difficulty levels
- Track which questions children struggle with

---

## Question Format Guidelines

### Required Fields
- `question`: The main text/word to display
- `options`: Array of possible answers (2-4 options)
- `correct_option`: Index of the correct answer (0-based)
- `category`: Game category (colors, animals, shapes, etc.)
- `difficulty`: "easy", "medium", or "hard"

### Optional Fields
- `hint`: Helpful hint for children
- `image_path`: Path to an image file
- `audio_path`: Path to audio pronunciation

### Difficulty Guidelines
- **Easy**: Simple, common words (3-5 year olds)
- **Medium**: More complex concepts (6-8 year olds)
- **Hard**: Advanced vocabulary (9+ year olds)

---

## Best Practices

1. **Test New Content**: Play the game after adding questions to verify they work
2. **Age-Appropriate**: Match difficulty to target age group
3. **Clear Options**: Make sure answer choices are distinct
4. **Balanced Categories**: Add similar numbers of questions per category
5. **Backup Files**: Keep copies of JSON files before major edits

---

## Troubleshooting

### Questions Not Appearing?
- Check JSON syntax (use a JSON validator)
- Verify file is saved in `assets/questions/`
- Restart the game
- Check console for error messages

### API Not Working?
- Ensure backend is running: `python backend/main.py`
- Check backend logs for errors
- Verify network connection to localhost:8000

### Game Crashes After Adding Questions?
- Validate JSON format (missing commas, brackets)
- Check that `correct_option` index is valid
- Ensure all required fields are present

---

## Quick Reference: File Locations

```
project/
├── assets/
│   └── questions/          ← Edit these JSON files
│       ├── colors.json
│       ├── animals.json
│       ├── shapes.json
│       ├── food_groups.json
│       ├── words.json
│       ├── emotions.json
│       ├── poses.json
│       └── characters.json
├── backend/
│   └── main.py            ← Start backend server
└── main.py                ← Start game
```

---

## Example: Adding 5 New Color Questions

```json
[
  {
    "question": "Sky",
    "options": [
      {"text": "Blue", "color": [0, 0, 255]},
      {"text": "Red", "color": [255, 0, 0]},
      {"text": "Green", "color": [0, 255, 0]}
    ],
    "correct_option": 0,
    "category": "colors",
    "difficulty": "easy"
  },
  {
    "question": "Grass",
    "options": [
      {"text": "Green", "color": [0, 255, 0]},
      {"text": "Yellow", "color": [255, 255, 0]},
      {"text": "Purple", "color": [128, 0, 128]}
    ],
    "correct_option": 0,
    "category": "colors",
    "difficulty": "easy"
  }
]
```

Save this to `assets/questions/colors.json` and restart the game!
