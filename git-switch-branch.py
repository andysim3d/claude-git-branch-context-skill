#!/usr/bin/env python3
"""
Reference implementation for git-switch-branch command.
This demonstrates the core workflow that Claude would follow.
"""

import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any


class GitBranchContext:
    """Manages context across git branches."""
    
    def __init__(self, repo_root: Optional[Path] = None):
        self.repo_root = repo_root or Path.cwd()
        self.context_dir = self.repo_root / ".claude" / "repo"
        self.config_path = self.repo_root / ".claude" / "config.json"
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create .claude directories if they don't exist."""
        self.context_dir.mkdir(parents=True, exist_ok=True)
    
    def _run_git(self, *args) -> str:
        """Execute git command and return output."""
        result = subprocess.run(
            ["git"] + list(args),
            cwd=self.repo_root,
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            raise RuntimeError(f"Git error: {result.stderr}")
        return result.stdout.strip()
    
    def get_current_branch(self) -> str:
        """Get the name of the current branch."""
        return self._run_git("branch", "--show-current")
    
    def get_modified_files(self) -> list:
        """Get list of modified files."""
        status = self._run_git("status", "--porcelain")
        files = []
        for line in status.split("\n"):
            if line.strip():
                # Format: "XY filename"
                files.append(line[3:])
        return files
    
    def has_uncommitted_changes(self) -> bool:
        """Check if there are uncommitted changes."""
        status = self._run_git("status", "--porcelain")
        return bool(status.strip())
    
    def load_context(self, branch: str) -> Optional[Dict[str, Any]]:
        """Load context for a given branch."""
        context_file = self.context_dir / f"{branch}.json"
        if not context_file.exists():
            return None
        
        try:
            with open(context_file, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print(f"Warning: Corrupted context file for {branch}")
            return None
    
    def save_context(self, branch: str, context: Dict[str, Any]):
        """Save context for a given branch."""
        context_file = self.context_dir / f"{branch}.json"
        
        # Add metadata
        context["metadata"] = {
            "last_updated": datetime.utcnow().isoformat() + "Z",
            "session_count": context.get("metadata", {}).get("session_count", 0) + 1
        }
        
        # Create backup if file exists
        if context_file.exists():
            backup_dir = self.context_dir.parent / "backups"
            backup_dir.mkdir(exist_ok=True)
            backup_file = backup_dir / f"{branch}.{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            context_file.rename(backup_file)
        
        with open(context_file, 'w') as f:
            json.dump(context, f, indent=2)
    
    def gather_context(self, branch: str) -> Dict[str, Any]:
        """
        Interactive context gathering.
        In actual implementation, this would be done through conversation with Claude.
        """
        print(f"\n=== Saving context for '{branch}' ===")
        
        # Load existing context if available
        existing = self.load_context(branch) or {}
        
        # Get task description
        current_task = existing.get("task", {}).get("description", "")
        task_desc = input(f"Task description [{current_task}]: ").strip() or current_task
        
        current_focus = existing.get("task", {}).get("current_focus", "")
        focus = input(f"Current focus [{current_focus}]: ").strip() or current_focus
        
        # Get file list
        modified_files = self.get_modified_files()
        print(f"Modified files: {', '.join(modified_files) if modified_files else 'none'}")
        
        # Get notes
        notes = input("Any notes to add? [Enter to skip]: ").strip()
        
        # Build context structure
        context = {
            "branch": branch,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "task": {
                "description": task_desc,
                "current_focus": focus,
                "blockers": existing.get("task", {}).get("blockers", []),
                "next_steps": existing.get("task", {}).get("next_steps", [])
            },
            "files": {
                "open": existing.get("files", {}).get("open", []),
                "modified": modified_files
            },
            "context": {
                "conversation_summary": existing.get("context", {}).get("conversation_summary", ""),
                "key_decisions": existing.get("context", {}).get("key_decisions", []),
                "notes": notes if notes else existing.get("context", {}).get("notes", "")
            }
        }
        
        return context
    
    def stash_changes(self, message: str = "Auto-stash before branch switch"):
        """Stash uncommitted changes."""
        print(f"Stashing changes: {message}")
        self._run_git("stash", "save", message)
    
    def switch_branch(self, target_branch: str, force: bool = False):
        """Switch to target branch."""
        # Check for uncommitted changes
        if self.has_uncommitted_changes() and not force:
            print("\n⚠️  You have uncommitted changes:")
            for file in self.get_modified_files():
                print(f"    - {file}")
            
            choice = input("\nWhat would you like to do?\n1. Stash changes\n2. Commit changes\n3. Cancel\nChoice: ")
            
            if choice == "1":
                self.stash_changes()
            elif choice == "2":
                print("Please commit your changes manually, then run this command again.")
                return False
            else:
                print("Branch switch cancelled.")
                return False
        elif force and self.has_uncommitted_changes():
            self.stash_changes()
        
        # Perform the switch
        try:
            self._run_git("checkout", target_branch)
            print(f"\n✓ Switched to branch '{target_branch}'")
            return True
        except RuntimeError as e:
            print(f"\n✗ Failed to switch branch: {e}")
            return False
    
    def display_context(self, context: Dict[str, Any]):
        """Display loaded context to user."""
        if not context:
            return
        
        task = context.get("task", {})
        files = context.get("files", {})
        ctx = context.get("context", {})
        
        print(f"\nLast worked on: {context.get('timestamp', 'unknown')}")
        
        if task.get("description"):
            print(f"Task: {task['description']}")
        
        if task.get("current_focus"):
            print(f"Current focus: {task['current_focus']}")
        
        if files.get("open") or files.get("modified"):
            print("\nFiles in progress:")
            for f in files.get("open", []) + files.get("modified", []):
                print(f"  - {f}")
        
        if ctx.get("notes"):
            print(f"\nNotes: {ctx['notes']}")
        
        if task.get("next_steps"):
            print("\nNext steps:")
            for i, step in enumerate(task['next_steps'], 1):
                print(f"  {i}. {step}")
    
    def execute_switch(self, target_branch: str, save_current: bool = True, 
                      restore_target: bool = True, force: bool = False):
        """
        Execute the full branch switch workflow:
        1. Save current context
        2. Clear context (conceptual)
        3. Switch branch
        4. Restore target context
        """
        current_branch = self.get_current_branch()
        
        # Step 1: Save current context
        if save_current and current_branch:
            context = self.gather_context(current_branch)
            self.save_context(current_branch, context)
            print(f"✓ Context saved for '{current_branch}'")
        
        # Step 2: Clear context (conceptual - just informing user)
        print("\nClearing current context...")
        
        # Step 3: Switch branch
        if not self.switch_branch(target_branch, force):
            return False
        
        # Step 4: Restore target context
        if restore_target:
            target_context = self.load_context(target_branch)
            if target_context:
                self.display_context(target_context)
                print("\n✓ Context restored. Ready to continue!")
            else:
                print(f"\n→ No existing context for '{target_branch}'")
                print("This appears to be a new branch. Creating context...")
                new_context = self.gather_context(target_branch)
                self.save_context(target_branch, new_context)
                print("✓ New context created!")
        
        return True


def main():
    """CLI entry point for git-switch-branch."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Switch git branches with context management")
    parser.add_argument("branch", help="Target branch name")
    parser.add_argument("--no-save", action="store_true", help="Don't save current context")
    parser.add_argument("--no-restore", action="store_true", help="Don't restore target context")
    parser.add_argument("--force", action="store_true", help="Force switch (auto-stash)")
    parser.add_argument("--new", action="store_true", help="Create new branch")
    
    args = parser.parse_args()
    
    manager = GitBranchContext()
    
    if args.new:
        # Create new branch (implementation omitted for brevity)
        print(f"Creating new branch: {args.branch}")
        subprocess.run(["git", "checkout", "-b", args.branch])
    
    manager.execute_switch(
        args.branch,
        save_current=not args.no_save,
        restore_target=not args.no_restore,
        force=args.force
    )


if __name__ == "__main__":
    main()
