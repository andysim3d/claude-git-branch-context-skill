# Quick Start Guide: Git Branch Context Skill

## Installation

1. **Copy the skill to your skills directory:**
   ```bash
   # For Claude Code
   cp -r git-branch-context-skill ~/.claude/skills/user/
   
   # Or place in your project's local skills directory
   mkdir -p .claude/skills
   cp -r git-branch-context-skill .claude/skills/
   ```

2. **Verify installation:**
   - The skill should appear in your available skills list
   - Check that `SKILL.md` is present and readable

## First Use

### 1. Try a simple switch
Just ask Claude naturally:
```
You: I need to switch from this feature branch to main
Claude: [Uses git-branch-context skill]
```

### 2. Use explicit command
```
You: git-switch-branch feature-payment
Claude: [Executes context save → switch → restore workflow]
```

### 3. Create new branch with context
```
You: Create a new branch called feature-notifications and set up context
Claude: [Creates branch, initializes context]
```

## What Happens Automatically

1. **Before switch:** Claude asks about your current task, files, and notes
2. **During switch:** Handles uncommitted changes safely
3. **After switch:** Shows you where you left off on the target branch

## Directory Structure Created

After first use, you'll see:
```
your-repo/
├── .claude/
│   ├── repo/
│   │   ├── main.json
│   │   ├── feature-payment.json
│   │   └── ...
│   └── config.json
└── .gitignore  (add .claude/ if you want to keep context private)
```

## Configuration (Optional)

Create `.claude/config.json` in your repo:
```json
{
  "auto_context": true,
  "context_retention_days": 90,
  "exclude_branches": ["main", "master", "develop"]
}
```

## Testing the Skill

Run the evaluation cases:
```bash
# Use skill-creator to run evals
cd git-branch-context-skill
# Then in Claude Code or Claude.ai:
"Can you run evals on the git-branch-context skill?"
```

## Common Use Cases

### Quick context switches
```
"Save context and switch to hotfix-login"
```

### Working on urgent bugs
```
"I need to drop everything and fix a critical bug"
[Claude saves your current state and helps you switch]
```

### Returning after days away
```
"Switch to feature-payment"
[Claude shows you: task, files, notes, what changed since last time]
```

## Tips for Success

1. **Be specific in task descriptions**
   - ✓ "Implementing JWT token validation for API auth"
   - ✗ "Working on auth"

2. **Add notes about blockers**
   - "Waiting for design review"
   - "Need database migration approval"

3. **List concrete next steps**
   - "Write tests for edge cases"
   - "Update API documentation"

## Privacy Note

Context files may contain:
- Task descriptions
- File paths
- Code notes
- Architecture decisions

**Add `.claude/` to `.gitignore` if:**
- Working on private/proprietary code
- Don't want to share mental notes with team

**Commit `.claude/` if:**
- Want team members to see context
- Building shared knowledge base
- Onboarding new team members

## Reference Implementation

A Python reference implementation is included in `scripts/git-switch-branch.py` that demonstrates the core workflow. While Claude will handle this conversationally, the script shows the underlying logic:

```bash
# Direct usage (if you want to try the standalone script)
python scripts/git-switch-branch.py feature-payment

# Force switch with auto-stash
python scripts/git-switch-branch.py hotfix-login --force

# Create new branch
python scripts/git-switch-branch.py feature-new --new
```

## Troubleshooting

**Skill not triggering?**
- Check skill is in the correct directory
- Verify `SKILL.md` has proper frontmatter
- Try explicit: "Use the git-branch-context skill to switch branches"

**Context not saving?**
- Ensure `.claude/repo/` directory is writable
- Check for JSON syntax errors in existing files
- Look at example context in `examples/example-context.json`

**Git commands failing?**
- Verify you're in a git repository
- Check git status manually
- Ensure branch names are correct

## Next Steps

1. Try switching between a few branches to build up context files
2. Review the context quality - is it useful?
3. Adjust your notes/task descriptions to be more helpful
4. Experiment with the workflow until it feels natural

## Getting Help

- Review `SKILL.md` for complete documentation
- Check `examples/example-context.json` for context structure
- Look at `evals/evals.json` for test scenarios
- Read `README.md` for detailed usage examples

## Advanced Usage

Once comfortable with basics:
- Set up automatic context cleanup
- Create context templates for different branch types
- Link contexts to issue tracker
- Export/share context with teammates
- Integrate with IDE plugins

---

Happy context switching! 🚀
