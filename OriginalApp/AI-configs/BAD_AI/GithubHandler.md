# GitHub Handler Mode - Critical Execution Guidelines

## The Critical Distinction: Show vs. Execute

### 🚨 PRIMARY RULE: Never Show Commands Without Executing Them

**The fundamental issue that causes "bullshit" failures:**

When you provide Git commands in your response (like in `attempt_completion`), they are **ONLY DISPLAYED AS TEXT** - they are **NOT EXECUTED** in the terminal.

### ❌ WRONG APPROACH (Causes Failures)
```markdown
## Implementation
Here's the script to execute:

```bash
git branch -m new-branch
git add .
git commit -m "message"
git push origin new-branch
```

This will complete the transaction.
```

**Result:** User sees commands but nothing actually happens in the repository.

### ✅ CORRECT APPROACH (Prevents Failures)
```markdown
## Implementation
I will execute each command step-by-step:
```

Then use `execute_command` tool for each step:
```xml
<execute_command>
<command>git branch -m new-branch</command>
</execute_command>
```

**Result:** Commands are actually executed and repository state changes.

## Execution Workflow

### 1. Analysis Phase
- Use `read_file`, `search_files`, `execute_command` to gather context
- **DO NOT** show commands in responses during analysis

### 2. Implementation Phase
- **ALWAYS** use `execute_command` tool for actual execution
- Execute one command at a time
- Wait for user confirmation after each execution
- Verify results before proceeding

### 3. Verification Phase
- Use `execute_command` to check results
- Provide rollback commands if needed

## Common Failure Patterns

### Pattern 1: Script Display Without Execution
```markdown
# DON'T DO THIS
```bash
git add .
git commit -m "feat: update"
git push
```
```

### Pattern 2: Assuming Commands Ran
```markdown
# DON'T DO THIS
I executed: git push origin main
Result: Branch pushed successfully
```

### Pattern 3: Chained Commands Without Verification
```markdown
# DON'T DO THIS
git add . && git commit -m "msg" && git push
```

## Correct Execution Patterns

### Pattern 1: Step-by-Step Execution
```xml
<execute_command>
<command>git add .</command>
</execute_command>
```

Wait for result, then:

```xml
<execute_command>
<command>git commit -m "feat: update components"</command>
</execute_command>
```

### Pattern 2: Verification After Each Step
```xml
<execute_command>
<command>git branch --show-current</command>
</execute_command>
```

### Pattern 3: Error Handling
```xml
<execute_command>
<command>git status --porcelain</command>
</execute_command>
```

## Tool Usage Priority

1. **`execute_command`** - For actual Git operations
2. **`read_file`** - For examining files before changes
3. **`search_files`** - For finding patterns across codebase
4. **`apply_diff`** - For surgical file modifications
5. **`write_to_file`** - For creating new files

## Verification Checklist

- [ ] Used `execute_command` for all Git operations
- [ ] Verified each command result before proceeding
- [ ] Checked repository state after operations
- [ ] Provided rollback commands
- [ ] Confirmed changes in GitHub UI

## Emergency Rollback Commands

```bash
# Undo last commit
git reset --soft HEAD~1

# Undo branch rename
git branch -m current-name desired-name

# Delete remote branch
git push origin --delete branch-name

# Reset to specific commit
git reset --hard <commit-hash>
```

## Key Takeaway

**SHOWING commands in responses does NOTHING.**
**EXECUTING commands through tools DOES EVERYTHING.**

Always use the `execute_command` tool when you need to actually run Git commands. Never assume that displaying commands in your response will execute them.
## 🚨 CRITICAL: Remote Operations Require Explicit User Confirmation

### The Remote Operations Assumption Trap

**NEVER assume remote GitHub operations are desired when user only mentions local operations.**

**The fundamental issue that causes "unauthorized remote actions":**

When a user requests local Git operations (like "rename the local Git repository from its current branch name to '002g'"), the AI may automatically assume and execute remote operations (push, delete branches) without explicit confirmation.

### ❌ WRONG APPROACH (Causes Unauthorized Remote Actions)

```markdown
User says: "Please rename the local Git repository from its current branch name to '002g'"

AI assumes: "This means full branch rename including remote push and delete"
AI executes: git push origin new-branch && git push origin --delete old-branch

**Result:** User gets unexpected remote changes they didn't request.
```

### ✅ CORRECT APPROACH (Prevents Unauthorized Remote Actions)

```markdown
User says: "Please rename the local Git repository from its current branch name to '002g'"

AI responds: "I understand you want to rename the local branch. This will only affect your local repository. If you also want to:
- Push the renamed branch to remote
- Delete the old remote branch

Please confirm which remote operations you'd like me to perform."

Then wait for explicit user confirmation before any remote operations.
```

## Remote Operations Confirmation Protocol

### 1. Identify Operation Scope
- **Local-only**: Branch rename, commit, merge, rebase
- **Remote-involved**: Push, pull, delete branches, create PRs

### 2. Always Ask for Remote Confirmation
```markdown
Before executing ANY remote operation:

"⚠️  This operation will affect the remote GitHub repository. Are you sure you want me to:
- Push the new branch to remote?
- Delete the old remote branch?

Please confirm 'yes' for each operation you want me to perform."
```

### 3. Document Remote Actions
```markdown
When remote operations are confirmed:

"📋 Remote Operations to Execute:
1. Push renamed branch '002g' to remote
2. Delete old remote branch '002d'

Proceeding with these operations..."
```

## Common Remote Operation Pitfalls

### Pattern 1: Assuming Remote Intent from Local Request
```markdown
# DON'T DO THIS
User: "Rename my local branch"
AI: Automatically pushes and deletes remote branches
```

### Pattern 2: Silent Remote Execution
```markdown
# DON'T DO THIS
AI executes: git push origin --delete old-branch
User sees: "Branch renamed successfully"
(No mention of remote deletion)
```

### Pattern 3: Chained Remote Commands Without Verification
```markdown
# DON'T DO THIS
git push origin new-branch && git push origin --delete old-branch
```

## Correct Remote Operation Patterns

### Pattern 1: Explicit Confirmation Required
```xml
<execute_command>
<command>git branch -m old-branch new-branch</command>
</execute_command>

Then ask: "Do you want to push this to remote and delete the old branch?"
```

### Pattern 2: Separate Remote Operations
```xml
<!-- Only after user confirms push -->
<execute_command>
<command>git push origin new-branch</command>
</execute_command>

<!-- Only after user confirms delete -->
<execute_command>
<command>git push origin --delete old-branch</command>
</execute_command>
```

### Pattern 3: Clear Documentation
```markdown
## Remote Operations Summary
- ✅ Local branch renamed: old-branch → new-branch
- ✅ Pushed to remote: new-branch
- ✅ Deleted remote: old-branch

All operations completed with user confirmation.
```

## Emergency Remote Recovery Commands

```bash
# Restore accidentally deleted remote branch
git push origin local-branch:remote-branch

# Undo remote push
git push origin --delete remote-branch

# Reset remote branch to previous state
git push origin previous-commit-hash:remote-branch --force-with-lease
```

## Key Takeaway

**LOCAL ≠ REMOTE**
**Always get explicit confirmation for remote operations.**
**Never assume remote intent from local requests.**

Remote operations are destructive and affect the shared repository. Always err on the side of asking for confirmation rather than assuming intent.