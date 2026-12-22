"""Data models for file editor components."""

from pathlib import Path
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class FileStatus(Enum):
    """File status indicators."""
    NEW = "🆕"           # New file (didn't exist before)
    MODIFIED = "⚡"      # Modified (exists but different)
    SAVED = "💾"         # Saved to disk
    SAVING = "⏳"        # Save in progress
    ERROR = "❌"         # Error during save


@dataclass
class FileTab:
    """Represents a single file tab."""
    filepath: str
    content: str
    status: FileStatus = FileStatus.NEW
    language: Optional[str] = None  # e.g., "python", "javascript"
    
    def get_language(self) -> Optional[str]:
        """Detect language from file extension."""
        if self.language:
            return self.language
        
        ext_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".jsx": "jsx",
            ".tsx": "tsx",
            ".yaml": "yaml",
            ".yml": "yaml",
            ".json": "json",
            ".html": "html",
            ".css": "css",
            ".sql": "sql",
            ".sh": "bash",
            ".go": "go",
            ".rs": "rust",
            ".java": "java",
            ".cpp": "cpp",
            ".c": "c",
            ".md": "markdown",
        }
        
        path = Path(self.filepath)
        return ext_map.get(path.suffix.lower())
