# textual-code-editor

Reusable TUI code editor components for Textual. Includes multi-file editor with tabs, syntax highlighting, and Vi/Vim support.

## Features

- **TabbedEditorPane**: Multi-file editor with tab interface and status indicators
- **FileEditorPane**: Single-file editor with Vi/Vim support and auto-save
- **Syntax highlighting**: Code highlighting for 15+ languages
- **Status tracking**: Visual indicators for file state (new, modified, saved)

## Installation

```bash
pip install textual-code-editor
```

## Quick Start

```python
from textual.app import ComposeResult, Screen
from textual_code_editor import TabbedEditorPane, FileTab

class MyApp(Screen):
    def compose(self) -> ComposeResult:
        yield TabbedEditorPane()
    
    def on_mount(self):
        editor = self.query_one(TabbedEditorPane)
        editor.add_file(FileTab(
            filepath="main.py",
            content="print('Hello')"
        ))
```

## Components

- `TabbedEditorPane`: Tab-based multi-file editor
- `FileEditorPane`: Single file with Vi/Vim editing (requires callbacks)
- `FileTab`: File model with metadata
- `FileStatus`: Enum for file states
