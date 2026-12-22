# textual-code-editor

Reusable TUI code editor components for Textual. Includes multi-file editor with tabs, single-file editor with Vi/Vim, syntax highlighting, and auto-save.

## Features

- **TabbedEditorPane**: Multi-file editor with tab interface and status indicators (read-only preview mode)
- **FileEditorPane**: Single-file editor with Vi/Vim support, auto-save, and optional AI suggestions
- **Syntax highlighting**: Code highlighting for 15+ languages
- **Status tracking**: Visual indicators for file state (new, modified, saved, error)

## Installation

```bash
pip install git+https://github.com/uvlightdrops/textual-code-editor.git
```

Or locally:
```bash
pip install -e /path/to/textual-code-editor
```

## Quick Start

### Read-Only Multi-File Viewer (TabbedEditorPane)

```python
from textual.app import ComposeResult, Screen
from textual_code_editor import TabbedEditorPane, FileTab

class MyApp(Screen):
    def compose(self) -> ComposeResult:
        yield TabbedEditorPane()
    
    def on_mount(self):
        editor = self.query_one(TabbedEditorPane)
        editor.add_file_tab("src/main.py", "print('Hello')")
```

### Editable Single-File Editor (FileEditorPane)

```python
from textual.app import ComposeResult, Screen
from textual_code_editor import FileEditorPane

class MyApp(Screen):
    def compose(self) -> ComposeResult:
        editor = FileEditorPane(
            file_path="src/app.py",
            content="print('Edit me!')",
            show_ai_checkbox=False  # Optional AI checkbox
        )
        yield editor
```

### With AI Suggestions Callback

```python
def on_ai_request(filepath: str, content: str):
    # Your AI processing here
    result = llm.analyze_code(content)
    editor.apply_changes(result)

editor = FileEditorPane(
    file_path="src/main.py",
    content="...",
    show_ai_checkbox=True,
    on_ai_suggestions_requested=on_ai_request,
    on_chat_message=lambda msg: print(f"[Chat] {msg}")
)
```

## Components

- `TabbedEditorPane`: Tab-based multi-file editor (read-only)
- `FileEditorPane`: Single file with Vi/Vim editing, auto-save, optional AI
- `FileTab`: File model with metadata
- `FileStatus`: Enum for file states
- `FileContentViewer`: Content display widget with syntax highlighting
- `TabBar`: Tab navigation widget

## Keyboard Shortcuts (FileEditorPane)

- `Ctrl+S`: Save file
- `Ctrl+Z`: Vim undo/redo
- Vi/Vim keybindings in editor

## Keyboard Shortcuts (TabbedEditorPane)

- `Ctrl+Tab` / `Ctrl+Left/Right` / `Tab`: Next tab
- `Shift+Tab`: Previous tab
- `Ctrl+W`: Close tab
- `Up/Down`: Navigate
- `Page Up/Down`: Scroll

