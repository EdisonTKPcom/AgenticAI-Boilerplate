"""Shell command execution tool for running system commands."""

import subprocess
import logging
import shlex
from typing import Any, Dict, List, Optional, Union
import os
import signal
import threading
import time

from .tool_base import ToolBase

logger = logging.getLogger(__name__)


class ShellTool(ToolBase):
    """Tool for executing shell commands safely."""
    
    def __init__(self, allowed_commands: Optional[List[str]] = None, 
                 working_directory: Optional[str] = None):
        """Initialize the shell tool.
        
        Args:
            allowed_commands: List of allowed command prefixes for security
            working_directory: Default working directory for commands
        """
        super().__init__(
            name="shell_tool",
            description="Execute shell commands and system operations"
        )
        self.allowed_commands = allowed_commands or []
        self.working_directory = working_directory or os.getcwd()
        
        # Default safe commands if none specified
        if not self.allowed_commands:
            self.allowed_commands = [
                "ls", "dir", "pwd", "cd", "cat", "echo", "grep", "find",
                "python", "pip", "npm", "node", "git", "curl", "wget",
                "mkdir", "rmdir", "cp", "mv", "touch", "head", "tail",
                "wc", "sort", "uniq", "awk", "sed"
            ]
    
    def _run(self, action: str, **kwargs) -> Any:
        """Execute shell operations.
        
        Args:
            action: The shell operation to perform
            **kwargs: Arguments specific to each action
            
        Returns:
            Result of the shell operation
        """
        action_map = {
            "execute": self._execute_command,
            "execute_async": self._execute_command_async,
            "get_env": self._get_environment,
            "set_env": self._set_environment,
            "change_dir": self._change_directory,
            "get_processes": self._get_processes,
            "kill_process": self._kill_process
        }
        
        if action not in action_map:
            raise ValueError(f"Unknown action: {action}. Available actions: {list(action_map.keys())}")
        
        return action_map[action](**kwargs)
    
    def _is_command_allowed(self, command: str) -> bool:
        """Check if a command is allowed to execute.
        
        Args:
            command: Command to check
            
        Returns:
            True if command is allowed, False otherwise
        """
        if not self.allowed_commands:
            return True
        
        # Parse the command to get the first part
        try:
            parts = shlex.split(command)
            if not parts:
                return False
            
            cmd_name = parts[0].split('/')[-1]  # Get basename for path commands
            
            return any(cmd_name.startswith(allowed) for allowed in self.allowed_commands)
        except ValueError:
            # If command can't be parsed, it's probably unsafe
            return False
    
    def _execute_command(self, command: str, timeout: int = 30, 
                        cwd: Optional[str] = None, env: Optional[Dict[str, str]] = None,
                        capture_output: bool = True) -> Dict[str, Any]:
        """Execute a shell command synchronously.
        
        Args:
            command: Command to execute
            timeout: Maximum execution time in seconds
            cwd: Working directory for the command
            env: Environment variables
            capture_output: Whether to capture stdout/stderr
            
        Returns:
            Dictionary with command execution results
        """
        if not self._is_command_allowed(command):
            raise PermissionError(f"Command not allowed: {command}")
        
        # Prepare environment
        cmd_env = os.environ.copy()
        if env:
            cmd_env.update(env)
        
        # Determine working directory
        work_dir = cwd or self.working_directory
        
        try:
            logger.info(f"Executing command: {command}")
            
            # Execute command
            result = subprocess.run(
                command,
                shell=True,
                cwd=work_dir,
                env=cmd_env,
                capture_output=capture_output,
                text=True,
                timeout=timeout
            )
            
            execution_result = {
                "command": command,
                "return_code": result.returncode,
                "stdout": result.stdout if capture_output else "",
                "stderr": result.stderr if capture_output else "",
                "success": result.returncode == 0,
                "execution_time": None,  # Could be measured if needed
                "working_directory": work_dir
            }
            
            if result.returncode == 0:
                logger.info(f"Command executed successfully: {command}")
            else:
                logger.warning(f"Command failed with code {result.returncode}: {command}")
            
            return execution_result
            
        except subprocess.TimeoutExpired:
            error_msg = f"Command timed out after {timeout} seconds: {command}"
            logger.error(error_msg)
            return {
                "command": command,
                "return_code": -1,
                "stdout": "",
                "stderr": error_msg,
                "success": False,
                "execution_time": timeout,
                "working_directory": work_dir
            }
        
        except Exception as e:
            error_msg = f"Command execution failed: {e}"
            logger.error(error_msg)
            return {
                "command": command,
                "return_code": -1,
                "stdout": "",
                "stderr": error_msg,
                "success": False,
                "execution_time": None,
                "working_directory": work_dir
            }
    
    def _execute_command_async(self, command: str, callback: Optional[callable] = None,
                              timeout: int = 300, cwd: Optional[str] = None) -> Dict[str, Any]:
        """Execute a command asynchronously.
        
        Args:
            command: Command to execute
            callback: Optional callback function for results
            timeout: Maximum execution time
            cwd: Working directory
            
        Returns:
            Dictionary with process information
        """
        if not self._is_command_allowed(command):
            raise PermissionError(f"Command not allowed: {command}")
        
        work_dir = cwd or self.working_directory
        
        try:
            process = subprocess.Popen(
                command,
                shell=True,
                cwd=work_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Start monitoring thread if callback provided
            if callback:
                def monitor():
                    try:
                        stdout, stderr = process.communicate(timeout=timeout)
                        result = {
                            "command": command,
                            "return_code": process.returncode,
                            "stdout": stdout,
                            "stderr": stderr,
                            "success": process.returncode == 0,
                            "pid": process.pid
                        }
                        callback(result)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        callback({
                            "command": command,
                            "return_code": -1,
                            "stdout": "",
                            "stderr": f"Process timed out after {timeout} seconds",
                            "success": False,
                            "pid": process.pid
                        })
                
                thread = threading.Thread(target=monitor)
                thread.daemon = True
                thread.start()
            
            logger.info(f"Started async command: {command} (PID: {process.pid})")
            
            return {
                "command": command,
                "pid": process.pid,
                "started": True,
                "process": process  # Include process object for control
            }
            
        except Exception as e:
            error_msg = f"Failed to start async command: {e}"
            logger.error(error_msg)
            return {
                "command": command,
                "pid": None,
                "started": False,
                "error": error_msg
            }
    
    def _get_environment(self, var_name: Optional[str] = None) -> Union[str, Dict[str, str]]:
        """Get environment variable(s).
        
        Args:
            var_name: Specific variable name (returns all if None)
            
        Returns:
            Environment variable value or dictionary of all variables
        """
        if var_name:
            return os.environ.get(var_name, "")
        return dict(os.environ)
    
    def _set_environment(self, var_name: str, value: str) -> str:
        """Set an environment variable.
        
        Args:
            var_name: Variable name
            value: Variable value
            
        Returns:
            Success message
        """
        os.environ[var_name] = value
        logger.info(f"Set environment variable: {var_name}")
        return f"Set {var_name} = {value}"
    
    def _change_directory(self, path: str) -> str:
        """Change the working directory.
        
        Args:
            path: New working directory path
            
        Returns:
            Success message with new directory
        """
        try:
            os.chdir(path)
            self.working_directory = os.getcwd()
            logger.info(f"Changed directory to: {self.working_directory}")
            return f"Changed directory to: {self.working_directory}"
        except OSError as e:
            error_msg = f"Failed to change directory: {e}"
            logger.error(error_msg)
            raise OSError(error_msg)
    
    def _get_processes(self, filter_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get running processes.
        
        Args:
            filter_name: Filter processes by name
            
        Returns:
            List of process information
        """
        try:
            if os.name == 'nt':  # Windows
                cmd = "tasklist /fo csv"
            else:  # Unix-like
                cmd = "ps aux"
            
            result = self._execute_command(cmd)
            
            if not result["success"]:
                return []
            
            processes = []
            lines = result["stdout"].strip().split('\n')
            
            if os.name == 'nt':
                # Parse Windows tasklist output
                for line in lines[1:]:  # Skip header
                    parts = line.split(',')
                    if len(parts) >= 5:
                        name = parts[0].strip('"')
                        pid = parts[1].strip('"')
                        if not filter_name or filter_name.lower() in name.lower():
                            processes.append({
                                "name": name,
                                "pid": pid,
                                "memory": parts[4].strip('"')
                            })
            else:
                # Parse Unix ps output
                for line in lines[1:]:  # Skip header
                    parts = line.split(None, 10)
                    if len(parts) >= 11:
                        name = parts[10]
                        pid = parts[1]
                        if not filter_name or filter_name.lower() in name.lower():
                            processes.append({
                                "name": name,
                                "pid": pid,
                                "cpu": parts[2],
                                "memory": parts[3],
                                "user": parts[0]
                            })
            
            return processes
            
        except Exception as e:
            logger.error(f"Failed to get processes: {e}")
            return []
    
    def _kill_process(self, pid: int, force: bool = False) -> str:
        """Kill a process by PID.
        
        Args:
            pid: Process ID to kill
            force: Use force kill (SIGKILL on Unix)
            
        Returns:
            Success message
        """
        try:
            if os.name == 'nt':  # Windows
                signal_type = "/f" if force else "/t"
                cmd = f"taskkill {signal_type} /pid {pid}"
                result = self._execute_command(cmd)
                if result["success"]:
                    message = f"Killed process {pid}"
                else:
                    raise ProcessLookupError(f"Failed to kill process {pid}")
            else:  # Unix-like
                signal_type = signal.SIGKILL if force else signal.SIGTERM
                os.kill(pid, signal_type)
                message = f"Killed process {pid}"
            
            logger.info(message)
            return message
            
        except ProcessLookupError:
            error_msg = f"Process {pid} not found"
            logger.error(error_msg)
            raise ProcessLookupError(error_msg)
        except PermissionError:
            error_msg = f"Permission denied to kill process {pid}"
            logger.error(error_msg)
            raise PermissionError(error_msg)


# Convenience functions for direct use
def execute_command(command: str, timeout: int = 30) -> Dict[str, Any]:
    """Execute a shell command."""
    tool = ShellTool()
    result = tool.run("execute", command=command, timeout=timeout)
    if result["success"]:
        return result["result"]
    raise RuntimeError(result["error"])


def get_environment(var_name: Optional[str] = None) -> Union[str, Dict[str, str]]:
    """Get environment variable(s)."""
    tool = ShellTool()
    result = tool.run("get_env", var_name=var_name)
    if result["success"]:
        return result["result"]
    raise RuntimeError(result["error"])
