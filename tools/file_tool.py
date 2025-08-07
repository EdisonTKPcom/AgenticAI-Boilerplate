"""File operations tool for reading, writing, and managing files."""

import os
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import logging

from .tool_base import ToolBase

logger = logging.getLogger(__name__)


class FileTool(ToolBase):
    """Tool for file operations including read, write, list, and search."""
    
    def __init__(self, base_path: Optional[str] = None):
        """Initialize the file tool.
        
        Args:
            base_path: Base directory for file operations (optional)
        """
        super().__init__(
            name="file_tool",
            description="Read, write, list, and search files and directories"
        )
        self.base_path = Path(base_path) if base_path else Path.cwd()
    
    def _run(self, action: str, **kwargs) -> Any:
        """Execute file operations.
        
        Args:
            action: The file operation to perform
            **kwargs: Arguments specific to each action
            
        Returns:
            Result of the file operation
        """
        action_map = {
            "read": self._read_file,
            "write": self._write_file,
            "append": self._append_file,
            "list": self._list_directory,
            "exists": self._file_exists,
            "delete": self._delete_file,
            "create_dir": self._create_directory,
            "search": self._search_files,
            "get_info": self._get_file_info
        }
        
        if action not in action_map:
            raise ValueError(f"Unknown action: {action}. Available actions: {list(action_map.keys())}")
        
        return action_map[action](**kwargs)
    
    def _resolve_path(self, path: str) -> Path:
        """Resolve a path relative to the base path.
        
        Args:
            path: File or directory path
            
        Returns:
            Resolved Path object
        """
        path_obj = Path(path)
        if path_obj.is_absolute():
            return path_obj
        return self.base_path / path_obj
    
    def _read_file(self, path: str, encoding: str = "utf-8") -> str:
        """Read a file's contents.
        
        Args:
            path: Path to the file
            encoding: File encoding
            
        Returns:
            File contents as string
        """
        file_path = self._resolve_path(path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not file_path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")
        
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        
        logger.info(f"Read file: {file_path} ({len(content)} characters)")
        return content
    
    def _write_file(self, path: str, content: str, encoding: str = "utf-8", 
                   create_dirs: bool = True) -> str:
        """Write content to a file.
        
        Args:
            path: Path to the file
            content: Content to write
            encoding: File encoding
            create_dirs: Create parent directories if they don't exist
            
        Returns:
            Success message
        """
        file_path = self._resolve_path(path)
        
        if create_dirs:
            file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding=encoding) as f:
            f.write(content)
        
        logger.info(f"Wrote file: {file_path} ({len(content)} characters)")
        return f"Successfully wrote {len(content)} characters to {file_path}"
    
    def _append_file(self, path: str, content: str, encoding: str = "utf-8") -> str:
        """Append content to a file.
        
        Args:
            path: Path to the file
            content: Content to append
            encoding: File encoding
            
        Returns:
            Success message
        """
        file_path = self._resolve_path(path)
        
        with open(file_path, 'a', encoding=encoding) as f:
            f.write(content)
        
        logger.info(f"Appended to file: {file_path} ({len(content)} characters)")
        return f"Successfully appended {len(content)} characters to {file_path}"
    
    def _list_directory(self, path: str = ".", pattern: Optional[str] = None,
                       recursive: bool = False) -> List[Dict[str, Any]]:
        """List directory contents.
        
        Args:
            path: Directory path
            pattern: File pattern to match (glob pattern)
            recursive: List recursively
            
        Returns:
            List of file/directory information
        """
        dir_path = self._resolve_path(path)
        
        if not dir_path.exists():
            raise FileNotFoundError(f"Directory not found: {dir_path}")
        
        if not dir_path.is_dir():
            raise ValueError(f"Path is not a directory: {dir_path}")
        
        items = []
        
        if recursive:
            glob_pattern = f"**/{pattern}" if pattern else "**/*"
            paths = dir_path.glob(glob_pattern)
        else:
            glob_pattern = pattern if pattern else "*"
            paths = dir_path.glob(glob_pattern)
        
        for item_path in sorted(paths):
            try:
                stat = item_path.stat()
                items.append({
                    "name": item_path.name,
                    "path": str(item_path),
                    "type": "directory" if item_path.is_dir() else "file",
                    "size": stat.st_size,
                    "modified": stat.st_mtime,
                    "readable": os.access(item_path, os.R_OK),
                    "writable": os.access(item_path, os.W_OK)
                })
            except (OSError, PermissionError) as e:
                logger.warning(f"Could not access {item_path}: {e}")
        
        logger.info(f"Listed {len(items)} items in {dir_path}")
        return items
    
    def _file_exists(self, path: str) -> bool:
        """Check if a file or directory exists.
        
        Args:
            path: Path to check
            
        Returns:
            True if path exists, False otherwise
        """
        file_path = self._resolve_path(path)
        exists = file_path.exists()
        logger.debug(f"Path exists check: {file_path} -> {exists}")
        return exists
    
    def _delete_file(self, path: str, recursive: bool = False) -> str:
        """Delete a file or directory.
        
        Args:
            path: Path to delete
            recursive: Delete directories recursively
            
        Returns:
            Success message
        """
        file_path = self._resolve_path(path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Path not found: {file_path}")
        
        if file_path.is_file():
            file_path.unlink()
            message = f"Deleted file: {file_path}"
        elif file_path.is_dir():
            if recursive:
                import shutil
                shutil.rmtree(file_path)
                message = f"Deleted directory recursively: {file_path}"
            else:
                file_path.rmdir()  # Only works for empty directories
                message = f"Deleted empty directory: {file_path}"
        else:
            raise ValueError(f"Unknown file type: {file_path}")
        
        logger.info(message)
        return message
    
    def _create_directory(self, path: str, parents: bool = True) -> str:
        """Create a directory.
        
        Args:
            path: Directory path to create
            parents: Create parent directories if needed
            
        Returns:
            Success message
        """
        dir_path = self._resolve_path(path)
        dir_path.mkdir(parents=parents, exist_ok=True)
        
        message = f"Created directory: {dir_path}"
        logger.info(message)
        return message
    
    def _search_files(self, pattern: str, path: str = ".", 
                     content_search: bool = False, max_results: int = 100) -> List[Dict[str, Any]]:
        """Search for files by name or content.
        
        Args:
            pattern: Search pattern
            path: Directory to search in
            content_search: Search file contents instead of names
            max_results: Maximum number of results
            
        Returns:
            List of matching files
        """
        search_path = self._resolve_path(path)
        
        if not search_path.exists():
            raise FileNotFoundError(f"Search path not found: {search_path}")
        
        results = []
        count = 0
        
        if content_search:
            # Search file contents
            for file_path in search_path.rglob("*"):
                if count >= max_results:
                    break
                
                if file_path.is_file():
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            if pattern.lower() in content.lower():
                                results.append({
                                    "path": str(file_path),
                                    "type": "content_match",
                                    "size": file_path.stat().st_size
                                })
                                count += 1
                    except (OSError, PermissionError, UnicodeDecodeError):
                        continue
        else:
            # Search file names
            for file_path in search_path.rglob(f"*{pattern}*"):
                if count >= max_results:
                    break
                
                results.append({
                    "path": str(file_path),
                    "type": "name_match",
                    "size": file_path.stat().st_size if file_path.is_file() else 0
                })
                count += 1
        
        logger.info(f"Found {len(results)} files matching '{pattern}'")
        return results
    
    def _get_file_info(self, path: str) -> Dict[str, Any]:
        """Get detailed information about a file or directory.
        
        Args:
            path: Path to get information about
            
        Returns:
            Dictionary with file information
        """
        file_path = self._resolve_path(path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Path not found: {file_path}")
        
        stat = file_path.stat()
        
        info = {
            "path": str(file_path),
            "name": file_path.name,
            "type": "directory" if file_path.is_dir() else "file",
            "size": stat.st_size,
            "created": stat.st_ctime,
            "modified": stat.st_mtime,
            "accessed": stat.st_atime,
            "readable": os.access(file_path, os.R_OK),
            "writable": os.access(file_path, os.W_OK),
            "executable": os.access(file_path, os.X_OK)
        }
        
        if file_path.is_file():
            info["extension"] = file_path.suffix
            
        logger.debug(f"Got file info for: {file_path}")
        return info


# Convenience functions for direct use
def read_file(path: str, encoding: str = "utf-8") -> str:
    """Read a file's contents."""
    tool = FileTool()
    result = tool.run("read", path=path, encoding=encoding)
    if result["success"]:
        return result["result"]
    raise Exception(result["error"])


def write_file(path: str, content: str, encoding: str = "utf-8") -> str:
    """Write content to a file."""
    tool = FileTool()
    result = tool.run("write", path=path, content=content, encoding=encoding)
    if result["success"]:
        return result["result"]
    raise Exception(result["error"])


def list_files(path: str = ".", pattern: Optional[str] = None) -> List[Dict[str, Any]]:
    """List directory contents."""
    tool = FileTool()
    result = tool.run("list", path=path, pattern=pattern)
    if result["success"]:
        return result["result"]
    raise Exception(result["error"])
