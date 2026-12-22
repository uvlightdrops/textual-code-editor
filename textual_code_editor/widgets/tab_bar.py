"""Tab bar widget for editor."""

from typing import Optional, Dict
from pathlib import Path

from textual.widgets import Static
from rich.text import Text

from ..models import FileTab


class TabBar(Static):
    """Displays tab headers with file names and status icons."""
    
    DEFAULT_CSS = """
    TabBar {
        width: 1fr;
        height: 1;
        background: $surface;
        border-bottom: solid $primary;
        layout: horizontal;
        padding: 0 1;
    }
    
    TabBar .tab-button {
        margin: 0 1;
        height: 1;
        min-width: 20;
        border: none;
        background: $panel;
        color: $text;
    }
    
    TabBar .tab-button.active {
        background: $primary;
        color: $text;
        text-style: bold;
    }
    
    TabBar .tab-button:hover {
        background: $boost;
    }
    
    TabBar .add-tab-button {
        margin: 0 1;
        width: 3;
        height: 1;
        border: none;
        background: $panel;
    }
    
    TabBar .add-tab-button:hover {
        background: $boost;
    }
    """
    
    def __init__(self, tabs: Dict[str, FileTab], active_tab: Optional[str] = None):
        super().__init__()
        self.tabs = tabs
        self.active_tab = active_tab
    
    def render(self) -> Text:
        """Render tab bar with file names and status icons."""
        output = []
        
        for filepath, tab in self.tabs.items():
            is_active = filepath == self.active_tab
            filename = Path(filepath).name
            status_icon = tab.status.value
            
            # Format: [status] filename
            tab_label = f"{status_icon} {filename}"
            
            if is_active:
                # Highlight active tab
                output.append(f"[bold cyan]▶ {tab_label} ◀[/bold cyan]")
            else:
                output.append(tab_label)
            
            output.append(" │ ")
        
        # Add "+" button for new files
        output.append("[dim]+ [gray]new[/gray][/dim]")
        
        return Text("".join(output))
