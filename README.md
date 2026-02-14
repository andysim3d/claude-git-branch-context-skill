# Git Branch Context Management Skill

A Claude skill that manages development context across git branches, enabling seamless switching between tasks without losing your place.

## Quick Start

1. **Install the skill** by placing it in your skills directory
2. **Use it** whenever switching git branches:
   ```
   User: I need to switch to the feature-auth branch
   Claude: [uses git-branch-context skill]
   ```

## What It Does

- **Saves context** before switching branches (task, files, notes, next steps)
- **Switches branches** safely (handles uncommitted changes)
- **Restores context** from target branch (shows where you left off)
- **Tracks progress** across work sessions

## Usage Examples

### Basic Branch Switch
```
User: Switch to feature-payment branch

Claude: I'll help you switch branches. First, let me save your current context.

Current branch: feature-auth
Task: Implementing OAuth2 authentication
Files: src/auth/oauth.py, src/auth/jwt_validator.py

Any notes to add before I save? [Enter to skip]

User: Remember to check CORS config

Claude: ✓ Context saved for feature-auth

Switching to feature-payment...

✓ Switched to branch 'feature-payment'

Last worked on: 2 days ago
Task: Integrate Stripe payment processing
Current focus: Testing webhook handlers

Next steps:
1. Add integration tests for failed payments
2. Update documentation

Ready to continue!
```

### Creating New Branch
```
User: git-switch-branch feature-notifications --new

Claude: Creating new branch 'feature-notifications'...

✓ Created and switched to feature-notifications

This is a new branch. What will you be working on?

User: Adding email and push notifications for user activity

Claude: Great! I've initialized the context:

Branch: feature-notifications
Task: Adding email and push notifications for user activity
Created: 2026-02-14T10:30:00Z

What should be the first focus area?
```

### Handling Uncommitted Changes
```
User: Switch to main

Claude: You have uncommitted changes in:
  - src/auth/oauth.py (12 lines modified)
  
Would you like to:
1. Stash changes (recommended)
2. Commit changes now
3. Cancel switch

User: 1

Claude: ✓ Stashed changes as "WIP: OAuth implementation"
✓ Switched to main
✓ Restored main branch context
```

## Context File Structure

Context is saved in `.claude/repo/<branch-name>.json`:

```json
{
  "branch": "feature-payment",
  "timestamp": "2026-02-14T10:30:00Z",
  "task": {
    "description": "Integrate Stripe payment processing",
    "current_focus": "Testing webhook handlers",
    "next_steps": [
      "Add integration tests for failed payments",
      "Update documentation for payment flow"
    ]
  },
  "files": {
    "open": ["src/payments/stripe_handler.py"],
    "modified": ["src/payments/stripe_handler.py"]
  },
  "context": {
    "conversation_summary": "Implemented basic webhook handling...",
    "notes": "Need to test subscription cancellation flow"
  }
}
```

## Configuration

Create `.claude/config.json` in your repo root:

```json
{
  "auto_context": true,
  "context_directory": ".claude/repo",
  "auto_save_interval": 300,
  "context_retention_days": 90,
  "exclude_branches": ["main", "master", "develop"]
}
```

## Commands

The skill responds to natural language or explicit commands:

- `git-switch-branch <branch>` - Full context switch
- `git-switch-branch <branch> --force` - Force switch (auto-stash)
- `git-switch-branch <branch> --new` - Create new branch
- "Switch to [branch]" - Natural language
- "Save my current context" - Manual save
- "What's my current context?" - View current state

## Privacy & Security

**DO NOT save:**
- Passwords or API keys
- Sensitive user data
- Authentication tokens
- Database credentials

**Safe to save:**
- Task descriptions
- File paths
- Code structure notes
- Public documentation links
- Next steps and decisions

## Testing the Skill

Evaluation test cases are provided in `evals/evals.json`:

1. Basic branch switching
2. Handling uncommitted changes
3. New branch context creation
4. Restoring old context
5. Context quality improvement

To run evals:
```
Use the skill-creator skill in "Eval" mode
```

## Tips for Best Results

1. **Be specific** - "Implementing JWT token validation" not "working on auth"
2. **Update regularly** - Save context when making key decisions
3. **Add next steps** - What should "future you" focus on?
4. **Note blockers** - What's preventing progress?
5. **Review before saving** - Ensure context is accurate and useful

## Integration Ideas

- **IDE plugins** - Show current context in status bar
- **Issue tracking** - Link context to GitHub/Jira issues
- **PR templates** - Auto-populate from branch context
- **Team sharing** - Export/import context between teammates

## Troubleshooting

**Context not saving?**
- Check `.claude/` directory exists and is writable
- Verify JSON syntax in existing context files

**Branch switch fails?**
- Check for uncommitted changes
- Verify branch exists
- Review git status for errors

**Context file corrupted?**
- Check JSON syntax with a validator
- Restore from `.claude/backups/` if available
- Recreate from scratch if necessary

## Contributing

Ideas for improvements:
- [ ] Automatic context from commit messages
- [ ] Multi-repo context tracking
- [ ] Context templates by branch type
- [ ] Team context sharing
- [ ] Integration with project management tools

## License

This skill is provided as-is for use with Claude Code and Claude.ai.
