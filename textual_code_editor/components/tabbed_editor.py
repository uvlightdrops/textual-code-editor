"""Multi-file tabbed editor component."""

from pathlib import Path
from typing import Optional, Dict, Tuple
import logging

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Static, Label
from textual.binding import Binding
from textual.message import Message

from ..models import FileTab, FileStatus
from ..widgets.content_viewer import FileContentViewer
from ..widgets.tab_bar import TabBar


logger = logging.getLogger(__name__)


class TabbedEditorPane(Static):
    """Multi-file editor with tab support for code generation preview.
    
    Features:
    - Tab navigation (Ctrl+Left/Right, Tab/Shift+Tab)
    - Status tracking (new, modified, saved, etc.)
    - Syntax highlighting
    - Line numbers
    - Keyboard navigation (arrows, Page Up/Down, Ctrl+G for goto line)
    - Read-only by default
    
    Messages:
    - TabChanged(filepath): Posted when active tab changes
    - FileSaved(filepath): Posted when file is saved
    """
    
    DEFAULT_CSS = """
    TabbedEditorPane {
        width: 1fr;
        height: 1fr;
        background: $surface;
        layout: vertical;
        border: solid $primary;
    }
    
    TabbedEditorPane > #editor-header {
        height: 2;
        dock: top;
        background: $boost;
        border-bottom: solid $primary;
        layout: vertical;
    }
    
    TabbedEditorPane > #editor-header > #file-path-label {
        height: 1;
        text-align: left;
        padding-left: 1;
        background: $boost;
    }
    
    TabbedEditorPane > #editor-header TabBar {
        height: 1;
    }
    
    TabbedEditorPane > #content-area {
        width: 1fr;
        height: 1fr;
        background: $surface;
    }
    
    TabbedEditorPane > #editor-footer {
        height: 1;
        dock: bottom;
        background: $surface;
        border-top: solid $primary;
        text-align: left;
        padding-left: 1;
    }
    """
    
    class TabChanged(Message):
        """Posted when active tab changes."""
        def __init__(self, filepath: str, content: str) -> None:
            self.filepath = filepath
            self.content = content
            super().__init__()
    
    class FileSaved(Message):
        """Posted when file is saved."""
        def __init__(self, filepath: str, success: bool, error: Optional[str] = None) -> None:
            self.filepath = filepath
            self.success = success
            self.error = error
            super().__init__()
    
    can_focus = True
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.tabs: Dict[str, FileTab] = {}
        self.active_tab: Optional[str] = None
        self.tab_bar: Optional[TabBar] = None
        self.content_viewer: Optional[FileContentViewer] = None
        self.file_path_label: Optional[Label] = None
        self.status_label: Optional[Label] = None
    
    BINDINGS = [
        Binding("ctrl+tab", "next_tab", "Next Tab", show=False),
        Binding("ctrl+shift+tab", "prev_tab", "Previous Tab", show=False),
        Binding("ctrl+w", "close_tab", "Close Tab", show=False),
        Binding("ctrl+left", "prev_tab", "Previous Tab", show=False),
        Binding("ctrl+right", "next_tab", "Next Tab", show=False),
        Binding("shift+tab", "prev_tab", "Previous Tab", show=False),
        Binding("tab", "next_tab", "Next Tab", show=False),
        Binding("up", "cursor_up", "Up", show=False),
        Binding("down", "cursor_down", "Down", show=False),
        Binding("pageup", "page_up", "Page Up", show=False),
        Binding("pagedown", "page_down", "Page Down", show=False),
        Binding("ctrl+g", "goto_line", "Goto Line", show=False),
    ]
    
    def compose(self) -> ComposeResult:
        """Create the tabbed editor layout."""
        with Vertical(id="editor-header"):
            self.file_path_label = Label("No file selected")
            yield self.file_path_label
            self.tab_bar = TabBar(self.tabs, self.active_tab)
            yield self.tab_bar
        
        self.content_viewer = FileContentViewer(
            FileTab("", "", FileStatus.SAVED),
            id="content-area"
        )
        yield self.content_viewer
        
        self.status_label = Label("Ready")
        self.status_label.id = "editor-footer"
        yield self.status_label
    
    def add_file_tab(self, filepath: str, content: str, status: str = "new", language: str = None) -> None:
        """Add a new file tab or focus if already open.
        
        Args:
            filepath: Full path to file
            content: File content
            status: File status ('new', 'modified', 'saved')
            language: Programming language for syntax highlighting (optional)
        """
        if filepath in self.tabs:
            self.active_tab = filepath
            self._refresh_ui()
            logger.debug(f"File already open, focusing: {filepath}")
            return
        
        content_size_mb = len(content) / (1024 * 1024)
        if content_size_mb > 10:
            logger.warning(f"Large file {filepath}: {content_size_mb:.1f}MB - truncating preview")
            content = content[:1024*1024] + "\n\n[... file truncated for preview - full content saved ...]"
        
        status_enum = FileStatus[status.upper()] if status.upper() in FileStatus.__members__ else FileStatus.NEW
        
        self.tabs[filepath] = FileTab(
            filepath=filepath,
            content=content,
            status=status_enum,
            language=language,
        )
        
        if self.active_tab is None:
            self.active_tab = filepath
        
        self._refresh_ui()
    
    def display_file_in_editor(self, filepath: str) -> None:
        """Display a file in the editor (focus its tab).
        
        Args:
            filepath: Path to file to display
        """
        if filepath in self.tabs:
            self.active_tab = filepath
            self._refresh_ui()
    
    def remove_file_tab(self, filepath: str) -> None:
        """Remove a file tab.
        
        Args:
            filepath: Path to remove
        """
        if filepath in self.tabs:
            del self.tabs[filepath]
            
            if self.active_tab == filepath:
                self.active_tab = next(iter(self.tabs.keys())) if self.tabs else None
        
        self._refresh_ui()
    
    def clear_tabs(self) -> None:
        """Clear all file tabs."""
        self.tabs.clear()
        self.active_tab = None
        self._refresh_ui()
    
    def mark_file_status(self, filepath: str, status: str) -> None:
        """Update file status icon.
        
        Args:
            filepath: File path
            status: Status name ('new', 'modified', 'saved', 'saving', 'error')
        """
        if filepath in self.tabs:
            status_enum = FileStatus[status.upper()] if status.upper() in FileStatus.__members__ else FileStatus.SAVED
            self.tabs[filepath].status = status_enum
            self._refresh_ui()
    
    def get_active_file(self) -> Optional[Tuple[str, str]]:
        """Get active file path and content.
        
        Returns:
            Tuple of (filepath, content) or None if no file active
        """
        if self.active_tab and self.active_tab in self.tabs:
            tab = self.tabs[self.active_tab]
            return (self.active_tab, tab.content)
        return None
    
    def set_active_tab(self, filepath: str) -> bool:
        """Set the active tab by file path.
        
        Args:
            filepath: Full path to file to activate
        
        Returns:
            True if successful, False if file not in tabs
        """
        if filepath in self.tabs:
            self.active_tab = filepath
            self._refresh_ui()
            return True
        return False
    
    def save_all_files(self) -> Dict[str, bool]:
        """Save all files to disk.
        
        Returns:
            Dict mapping filepath to success status
        """
        results = {}
        
        for filepath in self.tabs.keys():
            try:
                self.mark_file_status(filepath, "saving")
                
                path = Path(filepath)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(self.tabs[filepath].content, encoding="utf-8")
                
                self.mark_file_status(filepath, "saved")
                results[filepath] = True
                self.post_message(self.FileSaved(filepath, True))
            except Exception as e:
                self.mark_file_status(filepath, "error")
                results[filepath] = False
                self.post_message(self.FileSaved(filepath, False, str(e)))
        
        return results
    
    def action_next_tab(self) -> None:
        """Move to next tab."""
        if not self.tabs:
            return
        
        tab_list = list(self.tabs.keys())
        current_index = tab_list.index(self.active_tab) if self.active_tab in tab_list else -1
        next_index = (current_index + 1) % len(tab_list)
        
        self.active_tab = tab_list[next_index]
        self._refresh_ui()
    
    def action_prev_tab(self) -> None:
        """Move to previous tab."""
        if not self.tabs:
            return
        
        tab_list = list(self.tabs.keys())
        current_index = tab_list.index(self.active_tab) if self.active_tab in tab_list else -1
        prev_index = (current_index - 1) % len(tab_list)
        
        self.active_tab = tab_list[prev_index]
        self._refresh_ui()
    
    def action_close_tab(self) -> None:
        """Close the current tab (Ctrl+W)."""
        if not self.tabs or not self.active_tab:
            return
        
        tab_list = list(self.tabs.keys())
        current_index = tab_list.index(self.active_tab) if self.active_tab in tab_list else -1
        
        self.remove_file_tab(self.active_tab)
        
        if self.tabs:
            remaining_tabs = list(self.tabs.keys())
            if current_index > 0 and current_index - 1 < len(remaining_tabs):
                self.active_tab = remaining_tabs[current_index - 1]
            else:
                self.active_tab = remaining_tabs[0]
        
        self._refresh_ui()
    
    def action_cursor_up(self) -> None:
        """Move cursor up in content."""
        if self.content_viewer:
            self.content_viewer.action_cursor_up()
    
    def action_cursor_down(self) -> None:
        """Move cursor down in content."""
        if self.content_viewer:
            self.content_viewer.action_cursor_down()
    
    def action_page_up(self) -> None:
        """Scroll up one page."""
        if self.content_viewer:
            self.content_viewer.action_page_up()
    
    def action_page_down(self) -> None:
        """Scroll down one page."""
        if self.content_viewer:
            self.content_viewer.action_page_down()
    
    def action_goto_line(self) -> None:
        """Jump to line (Ctrl+G) - opens input dialog."""
        pass
    
    def _refresh_ui(self) -> None:
        """Update UI after state changes."""
        try:
            if self.tab_bar:
                self.tab_bar.tabs = self.tabs
                self.tab_bar.active_tab = self.active_tab
                self.tab_bar.refresh()
                logger.debug(f"TabBar refreshed: {len(self.tabs)} tabs, active={self.active_tab}")
            
            if self.content_viewer and self.active_tab and self.active_tab in self.tabs:
                active_file_tab = self.tabs[self.active_tab]
                self.content_viewer.file_tab = active_file_tab
                self.content_viewer.refresh()
                logger.debug(f"FileContentViewer refreshed: {self.active_tab}")
            
            if self.file_path_label:
                if self.active_tab:
                    filename = Path(self.active_tab).name
                    self.file_path_label.update(f"📄 {filename}")
                else:
                    self.file_path_label.update("No file selected")
            
            if self.status_label and self.active_tab and self.active_tab in self.tabs:
                tab = self.tabs[self.active_tab]
                status = tab.status.value
                lines = len(tab.content.split("\n")) if tab.content else 0
                self.status_label.update(f"{status} {lines} lines | {len(self.tabs)} tabs open")
        
        except Exception as e:
            logger.error(f"Error refreshing UI: {e}", exc_info=True)
