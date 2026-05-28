"""
Activity Data CRUD Page  –  Teacher Tool
==========================================
Run standalone:  python dashboard/crud_page.py   →  http://localhost:8055
Linked from dash_app.py sidebar via "📝 Activity Manager" button.

Fixes vs previous version
--------------------------
- Removed duplicate save callbacks (was causing Dash duplicate-output errors).
- Form state is stored in a dcc.Store so callbacks can always read it,
  even when the form div is re-rendered.
- 'form-feedback' lives outside the dynamic form div so its Output is stable.
- Edit-mode managed entirely through dcc.Store, not layout regeneration.
"""

import os, sys, json, time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import dash
from dash import html, dcc, Input, Output, State, callback, no_update, ctx, ALL
import dash_bootstrap_components as dbc

from core.question_manager import QuestionManager, CATEGORY_INFO

qm = QuestionManager()

# ── Styles ──────────────────────────────────────────────────────────────────
PAGE_BG  = {"minHeight": "100vh",
             "background": "linear-gradient(180deg,#14162D,#1E2341,#282D50)",
             "padding": "24px"}
CARD_S   = {"background": "rgba(50,55,90,0.85)", "border": "1px solid #3a3f6e",
             "borderRadius": "12px", "padding": "20px", "marginBottom": "16px"}
HDR_S    = {"color": "#64B4FF", "fontWeight": 700,
             "borderBottom": "2px solid rgba(100,180,255,0.3)",
             "paddingBottom": "6px", "marginBottom": "14px"}
INP_S    = {"background": "#1E2341", "color": "#E8ECF4",
             "border": "1px solid #3a3f6e", "borderRadius": "6px"}
TBL_HDR  = {"background": "#252850", "color": "#64B4FF", "padding": "8px 12px",
             "fontWeight": 700, "fontSize": "0.82rem"}
TBL_ROW  = {"padding": "8px 12px", "color": "#B4BEE0", "fontSize": "0.82rem",
             "borderBottom": "1px solid #2a2f55"}
BADGE    = {"borderRadius": "8px", "padding": "2px 8px",
             "fontSize": "0.75rem", "fontWeight": 700}

GROUP_COLORS = {
    "Ball Tracking":    "#64B4FF",
    "Empathy Training": "#FF9BB3",
    "Reading":          "#7ED8A6",
    "Memory Game":      "#FFD966",
    "Who's That?":      "#FFB87A",
}

# ── App ─────────────────────────────────────────────────────────────────────
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.DARKLY,
        "https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap",
    ],
    suppress_callback_exceptions=True,
    title="Activity Manager — Smart Learning",
)
server = app.server


# ── Small helpers ────────────────────────────────────────────────────────────

def _badge(text, color):
    return html.Span(text, style={**BADGE, "background": color + "33",
                                   "color": color, "border": f"1px solid {color}55"})

def _diff_badge(d):
    cols = {"easy": "#64DC96", "medium": "#FFD750", "hard": "#FF6478"}
    c = cols.get(str(d).lower(), "#B4BEE0")
    return html.Span(str(d).capitalize(),
                     style={**BADGE, "background": c + "22",
                            "color": c, "border": f"1px solid {c}44"})

def _field(label, component):
    return html.Div([
        html.Label(label, style={"color": "#78809C", "fontSize": "0.8rem",
                                  "fontWeight": 700, "marginBottom": "4px"}),
        component,
    ], style={"marginBottom": "14px"})


# ── Sidebar ──────────────────────────────────────────────────────────────────

def _cat_card(cat, active=False):
    bg     = "rgba(100,180,255,0.12)" if active else "rgba(50,55,90,0.5)"
    border = "1px solid #64B4FF"     if active else "1px solid #2a2f55"
    color  = GROUP_COLORS.get(cat["group"], "#B4BEE0")
    return html.Div([
        html.Div([
            html.Span(cat["icon"], style={"fontSize": "1.3rem", "marginRight": "8px"}),
            html.Span(cat["label"], style={"color": "#E8ECF4", "fontWeight": 600}),
        ], style={"display": "flex", "alignItems": "center"}),
        html.Div([
            _badge(cat["group"], color),
            html.Span(f'{cat["count"]} items',
                      style={"color": "#78809C", "fontSize": "0.75rem", "marginLeft": "8px"}),
        ], style={"marginTop": "4px"}),
    ], id={"type": "cat-btn", "index": cat["name"]},
       style={"background": bg, "border": border, "borderRadius": "8px",
              "padding": "10px 12px", "marginBottom": "8px",
              "cursor": "pointer", "transition": "all 0.2s"})


def sidebar():
    cats = qm.get_categories()
    return html.Div([
        html.Div([
            html.Span("📚", style={"fontSize": "1.5rem"}),
            html.Span(" Activity Manager",
                      style={"color": "#64B4FF", "fontWeight": 700, "fontSize": "1.1rem"}),
        ], style={"marginBottom": "6px"}),
        html.P("Teacher CRUD Tool",
               style={"color": "#78809C", "fontSize": "0.8rem", "marginBottom": "16px"}),
        html.Hr(style={"borderColor": "#3a3f6e"}),
        html.Div("CATEGORIES",
                 style={"color": "#78809C", "fontSize": "0.72rem", "fontWeight": 700,
                        "letterSpacing": "1px", "marginBottom": "10px"}),
        *[_cat_card(c) for c in cats],
        html.Hr(style={"borderColor": "#3a3f6e"}),
        html.A(
            dbc.Button("← Back to Dashboard", color="outline-secondary", size="sm",
                       className="w-100"),
            href="http://localhost:8052",
        ),
    ], style={"position": "fixed", "top": 0, "left": 0, "bottom": 0, "width": "260px",
              "background": "linear-gradient(180deg,#1a1d3a,#252850)",
              "borderRight": "1px solid #3a3f6e", "padding": "20px", "overflowY": "auto"})


# ── Items table ───────────────────────────────────────────────────────────────

def _items_table(items, fields):
    if not items:
        return html.Div("No items yet — click ➕ Add New to get started.",
                        style={"color": "#78809C", "textAlign": "center", "padding": "30px"})

    show = fields[:4]

    header = html.Div([
        html.Div("ID",      style={**TBL_HDR, "width": "100px", "flexShrink": 0}),
        *[html.Div(f.replace("_", " ").title(),
                   style={**TBL_HDR, "flex": "1"}) for f in show],
        html.Div("Actions", style={**TBL_HDR, "width": "130px",
                                    "flexShrink": 0, "textAlign": "center"}),
    ], style={"display": "flex", "alignItems": "center",
               "borderRadius": "8px 8px 0 0", "gap": "4px"})

    rows = []
    for item in items:
        cells = []
        for f in show:
            val = item.get(f, "")
            if f == "difficulty":
                cell_child = _diff_badge(val)
            elif f == "options" and isinstance(val, list):
                text = ", ".join(
                    str(o.get("text", o)) if isinstance(o, dict) else str(o)
                    for o in val[:2]
                ) + ("…" if len(val) > 2 else "")
                cell_child = html.Span(text)
            elif f == "question_image" and val:
                cell_child = html.Span("📷 Image", style={"color": "#64DC96"})
            elif isinstance(val, list):
                cell_child = html.Span(str(val)[:50] + "…")
            else:
                s = str(val)
                cell_child = html.Span(s[:55] + ("…" if len(s) > 55 else ""))

            cells.append(html.Div(cell_child, style={**TBL_ROW, "flex": "1",
                                                       "overflow": "hidden"}))

        rows.append(html.Div([
            html.Div(item.get("id", "?"),
                     style={**TBL_ROW, "width": "100px", "flexShrink": 0,
                            "color": "#64B4FF", "fontFamily": "monospace"}),
            *cells,
            html.Div([
                dbc.Button("✏️", id={"type": "edit-btn", "index": item.get("id", "")},
                           size="sm", color="outline-info",
                           style={"marginRight": "4px", "padding": "2px 8px"}),
                dbc.Button("🗑️", id={"type": "delete-btn", "index": item.get("id", "")},
                           size="sm", color="outline-danger",
                           style={"padding": "2px 8px"}),
            ], style={**TBL_ROW, "width": "130px", "flexShrink": 0,
                       "textAlign": "center"}),
        ], style={"display": "flex", "alignItems": "center", "gap": "4px",
                   "background": "rgba(30,35,65,0.5)", "borderRadius": "4px",
                   "marginBottom": "2px"}))

    return html.Div(
        [header, html.Div(rows, style={"maxHeight": "420px", "overflowY": "auto"})],
        style={"border": "1px solid #2a2f55", "borderRadius": "8px"}
    )


# ── Add / Edit form ───────────────────────────────────────────────────────────
# The form always renders the same IDs.  We toggle its visibility instead of
# destroying / recreating it, so callback Output IDs remain stable.

def _form_body(category_name, item=None):
    """Return the inner form rows for a given category.
    
    IMPORTANT: To support the save callback which references ALL possible field IDs,
    we create ALL form inputs but hide the ones not needed for this category.
    """
    info   = CATEGORY_INFO.get(category_name, {})
    fields = info.get("fields", [])
    rows   = []
    
    # Track which fields are used by this category
    used_fields = set(fields)

    for f in fields:
        val = (item or {}).get(f, "")
        if f == "options":
            # Extract existing option texts for pre-fill when editing
            opt_texts = ["", "", "", ""]
            if isinstance(val, list):
                for i, o in enumerate(val[:4]):
                    opt_texts[i] = o.get("text", "") if isinstance(o, dict) else str(o)
            rows.append(html.Div([
                html.Label("Answer Options",
                           style={"color": "#78809C", "fontSize": "0.8rem",
                                  "fontWeight": 700, "marginBottom": "8px"}),
                dbc.Row([
                    dbc.Col(_field("Option 1",
                        dbc.Input(id="form-opt-0", type="text", value=opt_texts[0],
                                  placeholder="Enter Option 1…", style=INP_S)), width=6),
                    dbc.Col(_field("Option 2",
                        dbc.Input(id="form-opt-1", type="text", value=opt_texts[1],
                                  placeholder="Enter Option 2…", style=INP_S)), width=6),
                ], className="g-2 mb-1"),
                dbc.Row([
                    dbc.Col(_field("Option 3",
                        dbc.Input(id="form-opt-2", type="text", value=opt_texts[2],
                                  placeholder="Enter Option 3…", style=INP_S)), width=6),
                    dbc.Col(_field("Option 4",
                        dbc.Input(id="form-opt-3", type="text", value=opt_texts[3],
                                  placeholder="Enter Option 4…", style=INP_S)), width=6),
                ], className="g-2"),
            ], style={"marginBottom": "14px"}))
        elif f == "clues":
            rows.append(_field("Clues (JSON list)",
                dcc.Textarea(id="form-clues",
                    value=json.dumps(val, ensure_ascii=False)
                            if isinstance(val, list) else "",
                    style={**INP_S, "width": "100%", "height": "80px",
                           "padding": "8px", "fontFamily": "monospace"})))
        elif f == "difficulty":
            rows.append(_field("Difficulty",
                dbc.Select(id="form-difficulty", value=val or "easy",
                    options=[{"label": "Easy",   "value": "easy"},
                             {"label": "Medium", "value": "medium"},
                             {"label": "Hard",   "value": "hard"}],
                    style=INP_S)))
        elif f == "correct_option":
            rows.append(_field("Correct Answer",
                dbc.Select(id="form-correct_option",
                    value=str(val) if val != "" else "0",
                    options=[
                        {"label": "Option 1", "value": "0"},
                        {"label": "Option 2", "value": "1"},
                        {"label": "Option 3", "value": "2"},
                        {"label": "Option 4", "value": "3"},
                    ],
                    style=INP_S)))
        elif f == "question_image":
            rows.append(html.Div([
                html.Label("Question Image",
                           style={"color": "#78809C", "fontSize": "0.8rem",
                                  "fontWeight": 700, "marginBottom": "4px"}),
                dcc.Upload(id="form-question_image",
                    children=html.Div([
                        html.Span("📁 Drag & Drop or ", style={"color": "#78809C"}),
                        html.A("Click to Upload", style={"color": "#64B4FF"}),
                    ]),
                    style={"border": "2px dashed #3a3f6e", "borderRadius": "8px",
                           "padding": "20px", "textAlign": "center",
                           "cursor": "pointer", "background": "rgba(30,35,65,0.5)"},
                    accept="image/*"),
                html.Div(id="img-preview",
                         children=(html.Img(src=val,
                             style={"maxHeight": "120px", "marginTop": "8px",
                                    "borderRadius": "8px"}) if val else "")),
                dcc.Store(id="img-data-store", data=val or ""),
            ], style={"marginBottom": "14px"}))
        else:
            rows.append(_field(f.replace("_", " ").title(),
                dbc.Input(id=f"form-{f}", type="text", value=str(val),
                          placeholder=f"Enter {f.replace('_', ' ')}…",
                          style=INP_S)))
    
    # Add hidden inputs for ALL possible fields not used by this category
    # This ensures the save callback can always reference them without errors
    all_possible_fields = {
        "question_text", "story", "word", "emoji", "name", "answer",
        "hint", "category", "correct_emotion", "explanation", "color"
    }
    
    hidden_inputs = []
    
    # Add hidden text inputs
    for f in all_possible_fields:
        if f not in used_fields:
            hidden_inputs.append(
                dbc.Input(id=f"form-{f}", type="hidden", value="", style={"display": "none"})
            )
    
    # Add hidden option inputs if not used
    if "options" not in used_fields:
        for i in range(4):
            hidden_inputs.append(
                dbc.Input(id=f"form-opt-{i}", type="hidden", value="", style={"display": "none"})
            )
    
    # Add hidden difficulty select if not used
    if "difficulty" not in used_fields:
        hidden_inputs.append(
            dbc.Select(id="form-difficulty", value="easy", 
                      options=[{"label": "Easy", "value": "easy"}],
                      style={"display": "none"})
        )
    
    # Add hidden correct_option select if not used
    if "correct_option" not in used_fields:
        hidden_inputs.append(
            dbc.Select(id="form-correct_option", value="0",
                      options=[{"label": "Option 1", "value": "0"}],
                      style={"display": "none"})
        )
    
    # Add hidden clues textarea if not used
    if "clues" not in used_fields:
        hidden_inputs.append(
            dcc.Textarea(id="form-clues", value="", style={"display": "none"})
        )
    
    # Add hidden question_image upload if not used
    if "question_image" not in used_fields:
        hidden_inputs.append(
            html.Div([
                dcc.Upload(id="form-question_image", children=html.Div(), 
                          style={"display": "none"}),
                html.Div(id="img-preview", style={"display": "none"}),
                dcc.Store(id="img-data-store", data=""),
            ], style={"display": "none"})
        )
    
    if hidden_inputs:
        rows.append(html.Div(hidden_inputs, style={"display": "none"}))
    
    return rows


# ── Main layout ───────────────────────────────────────────────────────────────

app.layout = html.Div([
    # ── Stores ──────────────────────────────────────────────────
    dcc.Store(id="active-category", data="colors"),
    dcc.Store(id="edit-item-id",    data=""),       # "" = add mode, else edit id
    dcc.Store(id="refresh-trigger", data=0),
    dcc.Store(id="img-data-store",  data=""),       # top-level so always available

    sidebar(),

    # ── Main content ────────────────────────────────────────────
    html.Div([
        html.Div(id="page-title-bar", style={"marginBottom": "20px"}),

        dbc.Row([
            # Left – table + form
            dbc.Col([
                html.Div(id="items-table-container"),
                html.Hr(style={"borderColor": "#3a3f6e"}),
                # Static form header (visibility toggled by callback)
                html.Div(id="form-panel", children=[
                    html.Div(id="form-title", style=HDR_S),
                    html.Div(id="form-fields"),
                    dbc.Row([
                        dbc.Col(dbc.Button("💾 Save Item", id="save-item-btn",
                                           color="success", className="w-100")),
                        dbc.Col(dbc.Button("✖ Cancel",    id="cancel-edit-btn",
                                           color="outline-secondary", className="w-100")),
                    ], className="g-2 mt-1"),
                ], style={"display": "none"}),
                html.Div(id="form-feedback", style={"marginTop": "10px"}),
                dbc.Button("➕ Add New Item", id="show-add-form-btn",
                           color="primary", className="mt-3"),
            ], width=8),

            # Right – info panel
            dbc.Col(html.Div(id="info-panel"), width=4),
        ], className="g-3"),
    ], style={"marginLeft": "278px"}),
], style=PAGE_BG)


# ════════════════════════════════════════════════════════════════════════════
# CALLBACKS
# ════════════════════════════════════════════════════════════════════════════

# ── 1. Switch category ───────────────────────────────────────────────────────
@callback(
    Output("active-category", "data"),
    Input({"type": "cat-btn", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def switch_category(clicks):
    triggered = ctx.triggered_id
    if not triggered or not any(c for c in clicks if c):
        return no_update
    return triggered["index"]


# ── 2. Render table + info panel ─────────────────────────────────────────────
@callback(
    Output("page-title-bar",        "children"),
    Output("items-table-container", "children"),
    Output("info-panel",            "children"),
    Input("active-category",  "data"),
    Input("refresh-trigger",  "data"),
)
def render_table(category, _refresh):
    if not category:
        return no_update, no_update, no_update

    info   = CATEGORY_INFO.get(category, {})
    items  = qm.get_questions(category)
    fields = info.get("fields", [])
    group  = info.get("group", "")
    color  = GROUP_COLORS.get(group, "#64B4FF")

    # Title bar
    title = html.Div([
        html.Span(info.get("icon", "📦"), style={"fontSize": "2rem", "marginRight": "10px"}),
        html.Div([
            html.H4(info.get("label", category),
                    style={"color": "#E8ECF4", "margin": 0}),
            html.Span(group, style={"color": "#78809C", "fontSize": "0.85rem"}),
        ]),
        _badge(f"{len(items)} items", "#64B4FF"),
    ], style={"display": "flex", "alignItems": "center", "gap": "12px"})

    # Table card
    table = html.Div([
        html.Div("📋 Items", style=HDR_S),
        _items_table(items, fields),
    ], style=CARD_S)

    # Info panel
    info_panel = html.Div([
        html.Div("ℹ️ Category Info", style=HDR_S),
        html.P([html.Strong("Module: ", style={"color": "#64B4FF"}), group],
               style={"color": "#B4BEE0", "marginBottom": "8px"}),
        html.P([html.Strong("File: ", style={"color": "#64B4FF"}),
                html.Code(info.get("file", ""), style={"color": "#FFD750"})],
               style={"color": "#B4BEE0", "fontSize": "0.85rem", "marginBottom": "8px"}),
        html.P([html.Strong("Fields: ", style={"color": "#64B4FF"}),
                html.Div([
                    html.Span(f, style={**BADGE, "background": "#78809C22", "color": "#B4BEE0",
                                        "border": "1px solid #78809C44",
                                        "marginRight": "4px", "marginBottom": "4px"})
                    for f in fields
                ], style={"display": "flex", "flexWrap": "wrap", "marginTop": "4px"})]),
        html.Hr(style={"borderColor": "#3a3f6e"}),
        html.Div("📋 JSON Preview (first 2)", style={**HDR_S, "fontSize": "0.85rem"}),
        html.Pre(
            json.dumps(items[:2], indent=2, ensure_ascii=False) if items else "Empty",
            style={"background": "#1E2341", "padding": "10px", "borderRadius": "6px",
                   "color": "#64DC96", "fontSize": "0.72rem",
                   "maxHeight": "200px", "overflowY": "auto",
                   "border": "1px solid #3a3f6e"}
        ),
    ], style=CARD_S)

    return title, table, info_panel


# ── 3. Show add form ─────────────────────────────────────────────────────────
@callback(
    Output("form-panel",      "style"),
    Output("form-title",      "children"),
    Output("form-fields",     "children"),
    Output("edit-item-id",    "data"),
    Output("show-add-form-btn", "style"),

    Input("show-add-form-btn", "n_clicks"),
    Input("cancel-edit-btn",   "n_clicks"),
    Input({"type": "edit-btn", "index": ALL}, "n_clicks"),
    Input("active-category", "data"),  # Added: hide form when category changes

    State("active-category", "data"),
    prevent_initial_call=True,
)
def toggle_form(add_n, cancel_n, edit_clicks, category_input, category):
    triggered = ctx.triggered_id

    hidden   = {"display": "none"}
    visible  = {**CARD_S}
    hide_btn = {"display": "none"}
    show_btn = {}

    # Category changed - hide form and reset
    if triggered == "active-category":
        return hidden, no_update, no_update, "", show_btn

    # Cancel
    if triggered == "cancel-edit-btn":
        return hidden, no_update, no_update, "", show_btn

    # Edit button
    if isinstance(triggered, dict) and triggered.get("type") == "edit-btn":
        if not any(c for c in edit_clicks if c):
            return no_update, no_update, no_update, no_update, no_update
        item_id = triggered["index"]
        items   = qm.get_questions(category)
        item    = next((i for i in items if i.get("id") == item_id), None)
        if not item:
            return no_update, no_update, no_update, no_update, no_update
        form_rows = _form_body(category, item)
        return visible, "✏️ Edit Item", form_rows, item_id, hide_btn

    # Add new
    if triggered == "show-add-form-btn":
        form_rows = _form_body(category)
        return visible, "➕ Add New Item", form_rows, "", hide_btn

    return no_update, no_update, no_update, no_update, no_update


# ── 4. Image preview ─────────────────────────────────────────────────────────
@callback(
    Output("img-preview",   "children"),
    Output("img-data-store", "data"),
    Input("form-question_image", "contents"),
    State("form-question_image", "filename"),
    prevent_initial_call=True,
)
def preview_image(contents, filename):
    if not contents:
        return no_update, no_update
    return (
        html.Div([
            html.Img(src=contents,
                     style={"maxHeight": "120px", "borderRadius": "8px", "marginTop": "8px"}),
            html.P(filename,
                   style={"color": "#78809C", "fontSize": "0.75rem", "marginTop": "4px"}),
        ]),
        contents,
    )


# ── 5. Save item ─────────────────────────────────────────────────────────────
#  We collect ALL possible form field states so we work for every category.
#  Fields that don't exist for the current category will just be None.
@callback(
    Output("form-feedback",   "children"),
    Output("refresh-trigger", "data"),
    Output("form-panel",      "style",    allow_duplicate=True),
    Output("show-add-form-btn", "style",  allow_duplicate=True),

    Input("save-item-btn", "n_clicks"),

    State("active-category",   "data"),
    State("edit-item-id",      "data"),
    State("img-data-store",    "data"),

    # Text fields
    State("form-question_text", "value"),
    State("form-story",         "value"),
    State("form-word",          "value"),
    State("form-emoji",         "value"),
    State("form-name",          "value"),
    State("form-answer",        "value"),
    State("form-hint",          "value"),
    State("form-category",      "value"),
    State("form-correct_emotion","value"),
    State("form-explanation",   "value"),
    State("form-color",         "value"),

    # Select / number
    State("form-difficulty",     "value"),
    State("form-correct_option", "value"),

    # 4 individual option inputs
    State("form-opt-0", "value"),
    State("form-opt-1", "value"),
    State("form-opt-2", "value"),
    State("form-opt-3", "value"),

    # JSON textarea fields (clues only now)
    State("form-clues", "value"),

    prevent_initial_call=True,
)
def save_item(n, category, edit_id, img_data,
              question_text, story, word, emoji, name, answer,
              hint, cat_field, correct_emotion, explanation, color_field,
              difficulty, correct_option,
              opt0, opt1, opt2, opt3,
              clues_json):

    if not n or not category:
        return no_update, no_update, no_update, no_update

    info   = CATEGORY_INFO.get(category, {})
    fields = info.get("fields", [])

    # Build options list from the 4 individual inputs
    option_texts = [opt0, opt1, opt2, opt3]
    options_list = [{"text": t.strip()} for t in option_texts if t and t.strip()]

    # Map field name → collected value
    raw = {
        "question_text":   question_text,
        "story":           story,
        "word":            word,
        "emoji":           emoji,
        "name":            name,
        "answer":          answer,
        "hint":            hint,
        "category":        cat_field,
        "correct_emotion": correct_emotion,
        "explanation":     explanation,
        "color":           color_field,
        "difficulty":      difficulty,
        "correct_option":  correct_option,
        "options":         options_list,   # already a list
        "clues":           clues_json,
        "question_image":  img_data,
    }

    item_data = {}
    for f in fields:
        val = raw.get(f)
        if f == "options":
            # Validate at least 2 options when options field is required
            if len(options_list) < 2:
                return (dbc.Alert("⚠️ Please fill in at least Option 1 and Option 2.", color="warning"),
                        no_update, no_update, no_update)
            item_data[f] = options_list
        elif f == "clues":
            if val:
                try:
                    item_data[f] = json.loads(val)
                except Exception:
                    return (dbc.Alert("❌ 'clues' must be valid JSON.", color="danger"),
                            no_update, no_update, no_update)
            else:
                item_data[f] = []
        elif f == "correct_option":
            try:
                item_data[f] = int(val) if val is not None else 0
            except Exception:
                item_data[f] = 0
        elif f == "question_image":
            item_data[f] = val or ""
        else:
            item_data[f] = val or ""

    # Validate at least one meaningful field
    if not any(item_data.values()):
        return (dbc.Alert("⚠️ Please fill in at least one field.", color="warning"),
                no_update, no_update, no_update)

    try:
        if edit_id:
            ok = qm.update_question(category, edit_id, item_data)
            msg = dbc.Alert(f"✅ Updated {edit_id} successfully!", color="success", duration=4000)
        else:
            new_id = qm.add_item(category, item_data)
            msg = dbc.Alert(f"✅ Added new item ({new_id})", color="success", duration=4000)

        return msg, int(time.time()), {"display": "none"}, {}
    except Exception as e:
        return dbc.Alert(f"❌ Error: {e}", color="danger"), no_update, no_update, no_update


# ── 6. Delete item ───────────────────────────────────────────────────────────
@callback(
    Output("refresh-trigger", "data",     allow_duplicate=True),
    Output("form-feedback",   "children", allow_duplicate=True),
    Input({"type": "delete-btn", "index": ALL}, "n_clicks"),
    State("active-category", "data"),
    prevent_initial_call=True,
)
def delete_item(clicks, category):
    triggered = ctx.triggered_id
    if not triggered or not any(c for c in clicks if c):
        return no_update, no_update
    item_id = triggered["index"]
    try:
        ok = qm.delete_question(category, item_id)
        if ok:
            return int(time.time()), dbc.Alert(f"🗑️ Deleted {item_id}", color="warning", duration=3000)
        return no_update, dbc.Alert("Item not found.", color="danger")
    except Exception as e:
        return no_update, dbc.Alert(f"Error: {e}", color="danger")


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n  Activity Manager — http://localhost:8055\n")
    app.run(debug=True, host="0.0.0.0", port=8055)
