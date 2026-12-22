"""Content viewer widget with syntax highlighting."""

from typing import Optional
from pathlib import Path

from textual.widgets import Static
from textual.text import Text
from rich.syntax import Syntax
from rich.text import Text as RichText

from .models import FileTab


class FileContentViewer(Static):
    """Displays file content with syntax highlighting and line numbers."""
    
    DEFAULT_CSS = """
    FileContentViewer {
        width: 1fr;
        height: 1fr;
        background: $surface;
        border: none;
    }
    
    FileContentViewer Label {
        width: 1fr;
        text-align: left;
        padding: 0 1;
        background: $surface;
    }
    """
    
    def __init__(self, file_tab: FileTab, name: Optional[str] = None, id: Optional[str] = None):
        super().__init__(name=name, id=id)
        self.file_tab = file_tab
        self.cursor_line = 0
        self._line_scroll = 0
        self.page_size = 20
    
    def render(self) -> RichText:
        """Render file content with syntax highlighting and line numbers."""
        # Handle empty content
        if not self.file_tab.content or not self.file_tab.content.strip():
            return RichText("[dim]No content[/dim]", style="dim")
        
        lines = self.file_tab.content.split("\n")
        language = self.file_tab.get_language()
        
        # Try syntax highlighting if language is detected
        try:
            if language and self.file_tab.content.strip():
                syntax = Syntax(
                    self.file_tab.content,
                    language,
                    theme="monokai",
                    line_numbers=True,
                    start_line=max(1, self._line_scroll + 1),
                    word_wrap=False,
                    background_color="default",
                )
                return syntax
        except Exception:
            pass
        
        # Fallback: render with line numbers manually
        rendered = []
        start = max(0, self._line_scroll)
        end = min(len(lines), start + self.page_size)
        
        for line_no in range(start, end):
            line_text = lines[line_no] if line_no < len(lines) else ""
            # Format: line_number | content
            rendered.append(f"{line_no + 1:4} │ {line_text}")
        
        if end < len(lines):
            rendered.append(f"... {len(lines) - end} more lines")
        
        return RichText("\n".join(rendered))
    
    def action_cursor_down(self) -> None:
        """Move cursor down."""
        lines = self.file_tab.content.split("\n")
        if self.cursor_line < len(lines) - 1:
            self.cursor_line += 1
            self._ensure_cursor_visible()
    
    def action_cursor_up(self) -> None:
        """Move cursor up."""
        if self.cursor_line > 0:
            self.cursor_line -= 1
            self._ensure_cursor_visible()
    
    def action_page_down(self) -> None:
        """Scroll down one page."""
        lines = self.file_tab.content.split("\n")
        self.cursor_line = min(len(lines) - 1, self.cursor_line + self.page_size)
        self._ensure_cursor_visible()
    
    def action_page_up(self) -> None:
        """Scroll up one page."""
        self.cursor_line = max(0, self.cursor_line - self.page_size)
        self._ensure_cursor_visible()
    
    def action_goto_line(self, line_num: int) -> None:
        """Jump to specific line number (1-indexed)."""
        lines = self.file_tab.content.split("\n")
        self.cursor_line = max(0, min(len(lines) - 1, line_num - 1))
        self._ensure_cursor_visible()
    
    def _ensure_cursor_visible(self) -> None:
        """Adjust scroll offset to keep cursor visible."""
        if self.cursor_line < self._line_scroll:
            self._line_scroll = self.cursor_line
        elif self.cursor_line >= self._line_scroll + self.page_size:
            self._line_scroll = max(0, self.cursor_line - self.page_size + 1)
        
        self.refresh()
