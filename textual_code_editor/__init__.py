"""Textual Code Editor - Reusable TUI code editor components."""

from .models import FileTab, FileStatus
from .components.tabbed_editor import TabbedEditorPane
from .components.file_editor import FileEditorPane
from .widgets.content_viewer import FileContentViewer
from .widgets.tab_bar import TabBar

__version__ = "0.1.0"
__all__ = [
    "TabbedEditorPane",
    "FileEditorPane",
    "FileTab",
    "FileStatus",
    "FileContentViewer",
    "TabBar",
]
