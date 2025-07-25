# Implementation Recommendations for Persistent Learning with Q Developer CLI

This document provides practical recommendations for implementing a persistent learning system using Amazon Q Developer CLI's native capabilities.

## Table of Contents
1. [Overall Architecture](#overall-architecture)
2. [Knowledge Base Implementation](#knowledge-base-implementation)
3. [Hook Implementation](#hook-implementation)
4. [Profile Implementation](#profile-implementation)
5. [Context Management](#context-management)
6. [Example Implementation](#example-implementation)

## Overall Architecture

We recommend a hybrid approach that leverages the strengths of each Q Developer CLI feature:

1. **Knowledge Base**: Store reference information, documentation, and reusable code examples
2. **Hooks**: Inject working principles and dynamic context
3. **Profiles**: Manage different projects or domains
4. **Context Files**: Include project-specific information

This architecture minimizes custom development while maximizing the use of native capabilities.

## Knowledge Base Implementation

### Recommended Structure
Organize knowledge base content into categories:

1. **Core Documentation**
   - Company coding standards
   - Architecture guidelines
   - Best practices

2. **Domain-Specific Knowledge**
   - Project-specific documentation
   - Technical specifications
   - API references

3. **Reusable Code Examples**
   - Common patterns
   - Utility functions
   - Configuration templates

### Implementation Steps
1. Create markdown files for each knowledge category
2. Add files to knowledge base using `/knowledge add <path>`
3. Verify addition with `/knowledge show`
4. Create a README with instructions for explicitly querying the knowledge base

### Usage Guidelines
- Train users to explicitly reference the knowledge base in queries
- Use specific questions like "According to our coding standards, how should we..."
- Consider creating a hook that reminds users about available knowledge base resources

## Hook Implementation

### Conversation Start Hooks

Create hooks that run at the start of each conversation to inject:

1. **Working Principles**
```bash
/hooks add principles --trigger conversation_start --command 'cat ~/principles.md'
```

2. **Project Context**
```bash
/hooks add project-context --trigger conversation_start --command 'echo "Project: $(basename $(pwd))" && cat README.md | head -20'
```

3. **Environment Information**
```bash
/hooks add env-info --trigger conversation_start --command 'echo "Environment: $ENV" && echo "Version: $(cat VERSION)"'
```

### Per-Prompt Hooks

Create hooks that run before each prompt to inject dynamic information:

1. **Git Status**
```bash
/hooks add git-status --trigger per_prompt --command 'git status --short'
```

2. **Recent Changes**
```bash
/hooks add recent-changes --trigger per_prompt --command 'git diff --stat HEAD~1'
```

### Performance Considerations
- Keep hook output under 10KB to avoid truncation
- Ensure hooks complete within 5 seconds to avoid timeouts
- Use efficient commands that produce concise output
- Consider caching mechanisms for expensive operations

## Profile Implementation

### Profile Structure

Create profiles for different contexts:

1. **Project Profiles**
   - One profile per major project
   - Include project-specific hooks and context files

2. **Domain Profiles**
   - Profiles for different programming languages or frameworks
   - Include language-specific best practices and tools

3. **Role Profiles**
   - Profiles for different roles (developer, architect, etc.)
   - Include role-specific context and tools

### Implementation Steps
1. Create profiles using `/profile create <name>`
2. Switch to profile using `/profile set <name>`
3. Add profile-specific hooks
4. Add profile-specific context files

### Usage Guidelines
- Switch profiles when changing projects or contexts
- Consider creating a script to automate profile switching based on directory
- Document available profiles and their purposes

## Context Management

### File Context
Add relevant files to context for specific sessions:

1. **Project Files**
```bash
/context add README.md
/context add architecture.md
```

2. **Configuration Files**
```bash
/context add .env.example
/context add config/*.yaml
```

### Context Precedence
Be aware of how different types of context interact:

1. Hook output is directly injected into the prompt
2. File context is included when relevant
3. Knowledge base content is only included when explicitly referenced
4. Profile context primarily affects configuration

### Context Limitations
- Be mindful of token limits in the LLM context window
- Prioritize the most important context
- Consider creating summaries of large documents

## Example Implementation

Here's a complete example implementation for a software development team:

### Directory Structure
```
~/
├── .q-cli/
│   ├── knowledge/
│   │   ├── coding-standards.md
│   │   ├── architecture-guidelines.md
│   │   └── best-practices.md
│   ├── hooks/
│   │   ├── principles.sh
│   │   ├── git-status.sh
│   │   └── project-context.sh
│   └── profiles/
│       ├── backend.yaml
│       ├── frontend.yaml
│       └── devops.yaml
└── projects/
    ├── project-a/
    │   └── ...
    └── project-b/
        └── ...
```

### Setup Script
```bash
#!/bin/bash
# setup-q-cli.sh

# Create knowledge base
echo "Setting up knowledge base..."
q chat --no-interactive "/knowledge add ~/.q-cli/knowledge/coding-standards.md"
q chat --no-interactive "/knowledge add ~/.q-cli/knowledge/architecture-guidelines.md"
q chat --no-interactive "/knowledge add ~/.q-cli/knowledge/best-practices.md"

# Create profiles
echo "Creating profiles..."
q chat --no-interactive "/profile create backend"
q chat --no-interactive "/profile create frontend"
q chat --no-interactive "/profile create devops"

# Add global hooks
echo "Adding global hooks..."
q chat --no-interactive "/hooks add principles --trigger conversation_start --command 'cat ~/.q-cli/hooks/principles.sh'"
q chat --no-interactive "/hooks add git-status --trigger per_prompt --command 'git status --short 2>/dev/null || echo \"Not a git repository\"'"

# Add profile-specific hooks
echo "Adding profile-specific hooks..."
q chat --no-interactive "/profile set backend"
q chat --no-interactive "/hooks add backend-context --trigger conversation_start --command 'echo \"Backend Development Context\" && cat ~/.q-cli/hooks/backend-context.sh'"

q chat --no-interactive "/profile set frontend"
q chat --no-interactive "/hooks add frontend-context --trigger conversation_start --command 'echo \"Frontend Development Context\" && cat ~/.q-cli/hooks/frontend-context.sh'"

q chat --no-interactive "/profile set devops"
q chat --no-interactive "/hooks add devops-context --trigger conversation_start --command 'echo \"DevOps Context\" && cat ~/.q-cli/hooks/devops-context.sh'"

echo "Setup complete!"
```

### Usage Instructions
1. Run the setup script to initialize the knowledge base, profiles, and hooks
2. Switch to the appropriate profile for your current task
3. Start a new conversation with `q chat`
4. Explicitly reference the knowledge base when needed
5. Use the `--resume` flag to continue conversations in the same directory

### Maintenance
- Regularly update knowledge base content
- Review and optimize hooks for performance
- Add new profiles as projects or domains evolve
- Document the system for new team members

By following these recommendations, you can create a powerful persistent learning system that leverages Amazon Q Developer CLI's native capabilities while minimizing custom development work.
