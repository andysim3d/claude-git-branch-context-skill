---
name: git-branch-context
description: Manage development context across git branches by automatically saving and restoring task state. Use when switching between branches to preserve conversation context, current task details, and work-in-progress state. Triggers include "switch branch", "checkout branch", "work on different branch", or any git branch switching command.
---

# Git Branch Context Management

This skill enables seamless context switching between git branches by preserving your current development state and restoring the context associated with your target branch.

## When to Use This Skill

**Trigger conditions:**
- User runs commands like `git checkout <branch>`, `git switch <branch>`, or `git-switch-branch <branch>`
- User says "switch to [branch]", "work on [branch]", or "checkout [branch]"
- User wants to save current context before switching branches
- User wants to restore context after switching to a branch

## Core Workflow

When switching branches, this skill follows a four-step process:

1. **Save Current Context** - Capture current branch's development state
2. **Clear Context** - Reset the working context
3. **Switch Branch** - Execute the git checkout operation
4. **Restore Context** - Load the target branch's saved context

## Implementation

### Directory Structure

Context files are stored in a `.claude/` directory at the repository root:

```
repository-root/
├── .claude/
│   ├── repo/
│   │   ├── main.json
│   │   ├── feature-auth.json
│   │   ├── fix-bug-123.json
│   │   └── ...
│   └── config.json
├── .git/
└── [project files]
```

### Context File Format

Each branch context is stored as a JSON file with the following structure:

```json
{
  "branch": "feature-auth",
  "timestamp": "2026-02-14T10:30:00Z",
  "task": {
    "description": "Implement OAuth2 authentication flow",
    "current_focus": "Adding JWT token validation",
    "blockers": [],
    "next_steps": [
      "Write tests for token refresh",
      "Update API documentation"
    ]
  },
  "files": {
    "open": [
      "src/auth/oauth.py",
      "src/auth/jwt_validator.py"
    ],
    "modified": [
      "src/auth/oauth.py"
    ]
  },
  "context": {
    "conversation_summary": "Working on OAuth2 implementation. Discussed token expiry handling and refresh flow. Need to add error handling for invalid tokens.",
    "key_decisions": [
      "Using 1-hour access token expiry",
      "Implementing sliding refresh tokens"
    ],
    "notes": "Remember to check CORS configuration for production deployment"
  },
  "metadata": {
    "last_updated": "2026-02-14T10:30:00Z",
    "session_count": 3
  }
}
```

### Step 1: Save Current Context

Before switching branches, capture the current development state.

**Actions:**
1. Determine the current branch name using `git branch --show-current`
2. Gather context information:
   - Current task description and focus
   - Files currently being worked on (`git status`)
   - Conversation summary and key decisions
   - Any blockers or next steps
3. Create/update the context file at `.claude/repo/<current-branch>.json`

**Interaction with user:**
- Ask if they want to add any notes or update the task description
- Confirm what files are in focus
- Capture any blockers or important context to remember

**Example dialogue:**
```
I'll save your current context for branch 'feature-auth' before switching.

Current focus: Implementing OAuth2 authentication flow
Files in progress: src/auth/oauth.py, src/auth/jwt_validator.py

Would you like to add any notes or update the task description before I save? 
(Press Enter to skip)
```

### Step 2: Clear Context

Reset the conversation context to prepare for the new branch.

**Actions:**
1. Inform the user that context is being cleared
2. Clear any task-specific state from the current session
3. Prepare for fresh context from the target branch

**Note:** This step is conceptual - in practice, we inform the user that the conversation will focus on the new branch's context.

### Step 3: Switch Branch

Execute the git branch switch operation.

**Actions:**
1. Run `git checkout <target-branch>` or `git switch <target-branch>`
2. Verify the switch was successful
3. Handle any git errors (uncommitted changes, conflicts, etc.)

**Error handling:**
- If there are uncommitted changes, ask user if they want to:
  - Stash changes: `git stash save "Auto-stash before switching to <branch>"`
  - Commit changes: Guide through commit process
  - Abort switch: Cancel the operation

**Example error handling:**
```
⚠️  You have uncommitted changes in:
  - src/auth/oauth.py
  
Would you like to:
1. Stash changes (recommended)
2. Commit changes now
3. Cancel branch switch

Choice: 
```

### Step 4: Restore Context

Load and present the context for the target branch.

**Actions:**
1. Check if context file exists for target branch at `.claude/repo/<target-branch>.json`
2. If exists:
   - Load and parse the context file
   - Present task summary and current focus
   - List relevant files
   - Display any notes, blockers, or next steps
3. If doesn't exist:
   - Inform user this is a new branch context
   - Ask if they want to create a new context entry

**Context presentation:**
```
✓ Switched to branch 'feature-payment'

Last worked on: 2 days ago
Task: Integrate Stripe payment processing
Current focus: Testing webhook handlers

Files in progress:
  - src/payments/stripe_handler.py
  - tests/test_stripe_webhooks.py

Notes:
  - Need to test subscription cancellation flow
  - Check webhook signature validation

Next steps:
  1. Add integration tests for failed payments
  2. Update documentation for payment flow
  
Ready to continue where you left off!
```

## Command Interface

### Primary Command: `git-switch-branch`

```bash
git-switch-branch <target-branch> [options]
```

**Options:**
- `--no-save` - Skip saving current context
- `--no-restore` - Skip restoring target context
- `--force` - Force switch even with uncommitted changes (uses git stash)
- `--new` - Create a new branch and initialize context

**Examples:**
```bash
# Standard switch with context management
git-switch-branch feature-payment

# Switch without saving current context
git-switch-branch main --no-save

# Force switch (auto-stash uncommitted changes)
git-switch-branch hotfix-123 --force

# Create new branch with context
git-switch-branch feature-new-api --new
```

### Alternative: Intercept Standard Git Commands

Optionally, intercept standard `git checkout` and `git switch` commands to automatically trigger context management.

**Configuration option** in `.claude/config.json`:
```json
{
  "auto_context": true,
  "intercept_git_commands": true,
  "auto_save_interval": 300
}
```

## Context Management Features

### Automatic Context Updates

Periodically save context during active work sessions:
- Update file lists based on `git status`
- Capture conversation summaries every 10-15 minutes
- Track session duration and activity

### Context Merging

When returning to a branch after extended time:
- Show diff of what changed since last session
- Highlight new commits or external changes
- Alert about potential merge conflicts

### Cross-Branch Context

Track relationships between branches:
- Parent branch (where feature was branched from)
- Related branches (working on similar features)
- Dependency tracking (blocking/blocked by)

```json
{
  "branch": "feature-payment",
  "relationships": {
    "parent": "main",
    "related": ["feature-billing", "feature-invoices"],
    "blocks": [],
    "blocked_by": ["feature-auth"]
  }
}
```

### Context Search

Find context across all branches:
```bash
git-branch-context search "authentication"
git-branch-context list --active-last-week
git-branch-context summary
```

## Configuration

### Global Configuration

`.claude/config.json` at repository root:
```json
{
  "version": "1.0",
  "auto_context": true,
  "context_directory": ".claude/repo",
  "intercept_git_commands": false,
  "auto_save_interval": 300,
  "context_retention_days": 90,
  "exclude_branches": ["main", "master", "develop"],
  "prompt_on_switch": true
}
```

### Per-Branch Configuration

Override settings for specific branches in the context file:
```json
{
  "branch": "feature-experimental",
  "config": {
    "auto_save": false,
    "retention_days": 30
  }
}
```

## Implementation Guidelines

### When User Initiates Branch Switch

1. **Detect Intent:**
   - Parse user message for branch switch keywords
   - Identify target branch name
   - Check for any flags or options

2. **Pre-Switch Validation:**
   - Verify target branch exists
   - Check for uncommitted changes
   - Ensure context directory exists

3. **Execute Workflow:**
   - Follow the 4-step process: Save → Clear → Switch → Restore
   - Handle errors gracefully at each step
   - Provide clear feedback to user

4. **Post-Switch Setup:**
   - Present restored context
   - Suggest next actions based on saved state
   - Ask if user wants to update or clarify anything

### Context Quality

**Good context includes:**
- Clear, specific task descriptions
- Concrete next steps (not vague TODOs)
- Important decisions and their rationale
- Links to relevant documentation or issues
- Warnings about gotchas or edge cases

**Bad context includes:**
- Vague descriptions like "working on stuff"
- Outdated information
- No clear next steps
- Missing critical context

**Improve context quality by:**
- Asking targeted questions during save
- Suggesting specific phrasing
- Validating that context would be useful to "future you"

### Error Handling

**Common scenarios:**

1. **Uncommitted changes:**
   - Offer to stash, commit, or abort
   - Preserve context regardless of choice

2. **Merge conflicts:**
   - Save context before resolving
   - Add conflict resolution notes to context

3. **Branch doesn't exist:**
   - Offer to create new branch
   - Initialize fresh context

4. **Corrupted context file:**
   - Attempt recovery
   - Create backup before overwriting
   - Fall back to minimal context

### Privacy and Security

**Do NOT save in context:**
- Passwords or API keys
- Sensitive user data
- Authentication tokens
- Private configuration values

**Safe to save:**
- File paths (relative to repo root)
- Public documentation links
- Task descriptions
- Code structure notes

## Example Usage Scenarios

### Scenario 1: Interrupted by Urgent Bug

```
User: I need to fix a critical bug in production. Can you help me switch to a hotfix branch?
Claude: I'll help you switch to a hotfix branch. First, let me save your current context.

You're currently on 'feature-payment' working on Stripe integration.
Current focus: Testing webhook handlers

Let me save this state...

✓ Context saved for feature-payment

Now switching to hotfix branch. Do you want to:
1. Create a new hotfix branch from main
2. Switch to an existing hotfix branch

User: Create new hotfix-login-error from main

Claude: Creating hotfix-login-error from main...

✓ Created and switched to hotfix-login-error

This is a new branch. Let me set up the context:
- Task: Fix critical login error in production
- Parent branch: main
- Created: 2026-02-14T10:30:00Z

What's the specific issue you're fixing?

User: Users can't log in when using social auth

Claude: Got it. I've initialized the context:

Task: Fix critical login error - social auth broken
Current focus: Diagnosing social auth login failure
Priority: P0 - Production down

✓ Context ready. Let's diagnose the issue.
```

### Scenario 2: Returning After Days Away

```
User: git-switch-branch feature-payment

Claude: Switching to feature-payment...

✓ Switched to branch 'feature-payment'

Last worked on: 3 days ago
Task: Integrate Stripe payment processing
Current focus: Testing webhook handlers

You were working on:
  - src/payments/stripe_handler.py
  - tests/test_stripe_webhooks.py

Notes from last session:
  - Successfully implemented basic webhook handling
  - Need to test subscription cancellation flow
  - Webhook signature validation is working

Next steps you identified:
  1. Add integration tests for failed payments
  2. Update documentation for payment flow
  3. Test refund scenarios

⚠️  3 new commits on this branch since you last worked on it:
  - abc1234 "Add payment retry logic" (2 days ago)
  - def5678 "Fix webhook timeout" (1 day ago)
  - ghi9012 "Update Stripe API version" (4 hours ago)

Would you like me to summarize what changed in these commits?
```

### Scenario 3: Context-Aware Suggestions

```
User: Can you help me add error handling?

Claude: I can help with that! Based on your current context on 'feature-payment', you're working on Stripe webhook handlers.

For webhook error handling, you should consider:

1. **Invalid signature errors**
   - Already implemented in `stripe_handler.py` line 45
   - Returns 401 for invalid signatures

2. **Missing required fields**
   - Current gaps: subscription_id validation
   - Recommend adding in `validate_webhook_data()`

3. **Stripe API errors**
   - Network timeouts (addressed in recent commit def5678)
   - Rate limiting (not yet handled)

Which error scenario do you want to tackle first?
```

## Best Practices

### For Users

1. **Be specific in task descriptions**
   - ✓ "Implementing OAuth2 with JWT tokens for API authentication"
   - ✗ "Working on auth stuff"

2. **Update context regularly**
   - When making key decisions
   - When changing approach
   - Before taking breaks

3. **Use consistent branch naming**
   - feature/descriptive-name
   - fix/issue-number-description
   - hotfix/critical-issue

4. **Add blockers immediately**
   - When stuck on something
   - When waiting for external input
   - When dependencies are missing

5. **Review context before committing**
   - Ensure it accurately reflects state
   - Remove outdated information
   - Add any new insights

### For Claude

1. **Always confirm before saving**
   - Show what will be saved
   - Ask for clarifications
   - Let user edit before writing

2. **Make context actionable**
   - Suggest specific next steps
   - Link to relevant files and docs
   - Highlight important decisions

3. **Handle edge cases gracefully**
   - Dirty working directory
   - Detached HEAD state
   - Conflicts during switch

4. **Provide context diffs**
   - What changed since last session
   - New commits on branch
   - External modifications

5. **Respect user privacy**
   - Never save secrets
   - Sanitize sensitive data
   - Warn about risky inclusions

## Maintenance and Cleanup

### Automatic Cleanup

Remove context for:
- Merged branches (configurable retention period)
- Deleted branches
- Stale contexts (no updates for N days)

### Manual Cleanup

```bash
# List all contexts
git-branch-context list

# Remove context for specific branch
git-branch-context remove feature-old-name

# Clean up merged branch contexts
git-branch-context cleanup --merged

# Archive old contexts (move to .claude/archive/)
git-branch-context archive --older-than 90d
```

### Context Export/Import

Share context with team members:

```bash
# Export context
git-branch-context export feature-payment > feature-payment-context.json

# Import context
git-branch-context import feature-payment-context.json
```

## Integration with Other Tools

### IDE Integration

Context files can be read by IDE extensions to:
- Show current task in status bar
- Highlight relevant files
- Surface next steps in TODO panel

### Issue Tracking

Link context to issues:

```json
{
  "branch": "feature-payment",
  "issue": {
    "tracker": "github",
    "number": 456,
    "url": "https://github.com/org/repo/issues/456"
  }
}
```

### CI/CD

Use context in automated workflows:
- Add context to PR descriptions
- Include next steps in review comments
- Track feature completion

## Advanced Features

### Context Templates

Define templates for common branch types:

```json
{
  "templates": {
    "feature": {
      "task": {
        "description": "",
        "current_focus": "",
        "acceptance_criteria": [],
        "next_steps": []
      }
    },
    "bugfix": {
      "task": {
        "description": "",
        "current_focus": "",
        "reproduction_steps": [],
        "root_cause": "",
        "fix_approach": ""
      }
    }
  }
}
```

### Smart Context Inference

Automatically populate context from:
- Commit messages
- PR descriptions
- Issue comments
- Code changes

### Multi-Repo Support

Track context across multiple repositories:

```
.claude/
├── repos/
│   ├── backend/
│   │   └── feature-api.json
│   └── frontend/
│       └── feature-ui.json
└── global-context.json
```

## Troubleshooting

### Context file not found
- Check `.claude/repo/` directory exists
- Verify branch name matches file name
- Look for typos in branch name

### Context file corrupted
- Check JSON syntax
- Restore from `.claude/backups/`
- Recreate from git history

### Switch fails silently
- Check git status for errors
- Verify branch exists
- Check file permissions

### Performance issues
- Limit context file size (< 100KB)
- Clean up old contexts
- Use compression for large histories

## Security Considerations

### Access Control

Context files may contain:
- Implementation details
- Architecture decisions
- TODO items
- Team notes

**Recommendations:**
- Add `.claude/` to `.gitignore` for private repos
- Optionally commit `.claude/` for team sharing
- Use `.claude/repo/.gitkeep` to track directory only

### Sensitive Data

**Never include:**
- API keys or credentials
- Database passwords
- Private keys
- PII or customer data
- Internal URLs (staging/production)

**Safe practices:**
- Use placeholders: `API_KEY=<see vault>`
- Reference, don't embed: "See .env.example"
- Sanitize automatically before save

## Conclusion

The git-branch-context skill enables efficient context switching across branches by:
- Preserving your mental model of each branch's work
- Reducing cognitive load when switching tasks
- Maintaining continuity across sessions
- Enabling faster resumption of work

By following the four-step workflow (Save → Clear → Switch → Restore) and maintaining high-quality context, you can seamlessly move between branches without losing track of your progress, decisions, or next steps.

Start using this skill to make branch switching as smooth as possible, turning context management from a mental burden into an automated process that just works.
