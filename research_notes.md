# Amazon Q Developer CLI Research Notes (Updated)

This document contains our research findings on how Amazon Q Developer CLI works, based on experiments, documentation analysis, and direct examination of the CLI's behavior.

## Table of Contents
1. [Knowledge Base Feature](#knowledge-base-feature)
2. [Hooks](#hooks)
3. [Profiles](#profiles)
4. [Context Management](#context-management)
5. [Conversation Storage](#conversation-storage)
6. [MCP (Model Context Protocol)](#mcp-model-context-protocol)
7. [Experimental Findings](#experimental-findings)
8. [Implications for Persistent Learning Systems](#implications-for-persistent-learning-systems)

## Knowledge Base Feature

The knowledge base in Amazon Q Developer CLI is a RAG (Retrieval-Augmented Generation) system with the following characteristics:

### Storage and Indexing
- Files, directories, and text can be added to the knowledge base using `/knowledge add`
- Content is indexed for semantic search
- Knowledge contexts are stored persistently across sessions
- Each entry has a unique context ID and metadata (as seen in `/knowledge show`)
- Multiple knowledge contexts can be maintained for different types of information

### Retrieval Behavior
- The agent does NOT automatically query the knowledge base for every prompt
- It primarily uses the knowledge base when:
  - Explicitly directed to reference the knowledge base (e.g., "What does our knowledge base say about X?")
  - When using direct file reading commands (as demonstrated with `fs_read`)
- Different models have different behaviors:
  - Claude 3.5 didn't automatically use the knowledge base in our tests
  - Claude 4 may be more likely to use knowledge base content, but still requires explicit or semantically relevant queries

### Commands and Operations
- `/knowledge add <path>`: Add a file or directory to the knowledge base
- `/knowledge show`: Display the knowledge base contents
- `/knowledge remove <path>`: Remove specified knowledge context by path
- `/knowledge update <path>`: Update a file or directory in knowledge base
- `/knowledge clear`: Remove all knowledge contexts
- `/knowledge status`: Show background operation status
- `/knowledge cancel`: Cancel a background operation

### Limitations
- No direct search command (we tried `/knowledge search` but it doesn't exist)
- Requires explicit file reading for direct access to content
- Not automatically integrated into every response
- Not meant for session-specific context or principles that should apply to every interaction
- Models don't automatically recognize references to "documents" as referring to knowledge base entries

### Intended Use
The knowledge base is designed for storing reference information that might be useful across multiple sessions, such as documentation, code examples, or project specifications.

## Hooks

Hooks are shell commands that inject output into the conversation context:

### Execution Timing
- Hooks run BEFORE the prompt is processed by the LLM
- "Asynchronous" refers to parallel execution of multiple hooks, not that they run after prompt processing
- The CLI waits for all hooks to complete (or timeout) before sending the prompt to the LLM
- There's a 5-second timeout mechanism to prevent hooks from blocking indefinitely
- Output is limited to 10KB

### Types of Hooks
- `conversation_start`: Run once at the beginning of a conversation
  - Output is added to the conversation history
  - Persists throughout the entire conversation
  - Useful for setting up initial context like project information, environment details, or work principles

- `per_prompt`: Run before each user message is processed
  - Output is attached to each prompt but not stored in conversation history
  - Useful for dynamic information that changes between messages (e.g., current git branch, system status)

### Profile-specific Hooks
- Different profiles can have different hooks
- When switching profiles, the hooks specific to that profile are used
- Hooks complement profiles by dynamically updating the context within the static framework profiles provide

### Commands and Operations
- `/hooks add <hook-name> --trigger <trigger-point> --command "<shell-command>"`: Add a new hook
- `/hooks list`: List all hooks
- `/hooks remove <hook-name>`: Remove a hook
- Global hooks can be added with the `--global` flag

### Intended Use
Hooks are designed for automating context gathering, such as:
- Injecting git status information
- Adding project metadata
- Including environment variables
- Running custom scripts to gather relevant information

They're particularly valuable for maintaining awareness of the current state of a project or environment without manual updates.

## Profiles

Profiles are comprehensive configuration containers that manage different working environments:

### Components
- Context rules (which files to include)
- Hooks (which commands to run)
- Tool trust settings
- Model preferences

### Structure
- **Global context**: Applied universally across all profiles
- **Workspace context**: Specific to the active profile, allowing customized behaviors per profile

### Commands and Operations
- `/profile`: List and see the current profile
- `/profile set <profile_name>`: Switch profiles
- `/profile create <profile_name>`: Create a new profile

### Intended Use
Profiles are intended for managing different working contexts, such as:
- Different projects with unique requirements
- Various programming languages or frameworks
- Separate AWS environments or accounts
- Different roles or tasks (e.g., development vs. operations)

They allow for quick context switching without manual reconfiguration.

## Context Management

The term "context" is used in multiple ways in Q Developer CLI, and the official documentation doesn't provide precise definitions for all uses. Based on our observations:

### Types of Context
- **LLM context window**: The token limit for the model's input
- **Conversation context**: The history of the current conversation
- **File context**: Files explicitly added via `/context add` that are included in the conversation
- **Hook context**: Output from hook commands that's injected into the conversation
- **Profile context**: Configuration specific to the current profile
- **Knowledge base context**: Information stored in the knowledge base
- **System context**: Information about the operating system, current directory, etc.

### Context Integration
- Hook output is directly injected into the prompt sent to the LLM
- File context is included when relevant
- Knowledge base content is only included when explicitly referenced
- Profile context primarily affects configuration rather than directly injecting content

### Intended Use
Context management is designed to provide the agent with relevant information without requiring explicit mention in each query. It helps maintain awareness of the current environment, project, and conversation state.

## Conversation Storage

Our investigation revealed how conversations are stored and managed:

### Storage Mechanism
- Conversations are stored in a SQLite database at `~/Library/Application Support/amazon-q/data.sqlite3`
- The database has a `conversations` table with key-value pairs
- Keys are directory paths, values are JSON-serialized conversation states
- The JSON contains the complete conversation history, including user messages, agent responses, and tool invocations
- Our extracted conversation file was 479KB, indicating comprehensive storage

### Resume Functionality
- The `--resume` flag retrieves the conversation associated with the current directory
- This enables directory-specific conversation continuity

### History Files
- JSON files in `~/.aws/amazonq/history/` also exist, but their exact purpose and content structure require further investigation
- These files may serve a different purpose than storing complete conversations
- Further research into the Q CLI codebase would be needed to determine their exact function

### Commands and Operations
- `q chat --resume`: Continue the most recent conversation
- `/save <name>`: Save the current conversation with a name
- `/load <name>`: Load a previously saved conversation

## MCP (Model Context Protocol)

MCP is an open protocol that standardizes how applications provide context to LLMs:

### Purpose
- Connects external tools to Amazon Q
- Extends capabilities beyond built-in features
- Standardizes integration with external services

### Implementation
- MCP servers are handled asynchronously, progressively loading available tools in the background
- Server status can be checked via the `/tools` command
- Server initialization timeout can be customized using a CLI setting (e.g., `q settings mcp.initTimeout [value]` in milliseconds)

### Intended Use
MCP is designed for extending Q's capabilities with external tools and services, particularly for:
- Connecting to specialized data sources
- Adding domain-specific functionality
- Integrating with existing systems and services

## Experimental Findings

Our experiments revealed several important insights:

### Knowledge Base Behavior
- When we added a test document with information about "Atlantis" to the knowledge base, Claude 3.5 didn't automatically use this information when asked "What is the capital of Atlantis?"
- When we asked "According to the test document, what is the capital of Atlantis?", the model looked for a document in its immediate context, not recognizing this as a reference to the knowledge base
- Direct file reading with `fs_read` was required to access the information
- There is no `/knowledge search` command to directly query the knowledge base

### Hook Execution
- We successfully created and tested hooks that run at conversation start
- Multiple hooks run in parallel at the start of a conversation
- Hook output is visible in the conversation context
- Profile-specific hooks only run when that profile is active

### Profile Management
- We created a test profile and successfully switched to it
- Profile-specific hooks were correctly associated with the profile
- The profile switch was immediate and maintained across sessions

### Conversation Storage
- We found that conversations are stored in a SQLite database with directory paths as keys
- The `--resume` flag successfully loads the conversation associated with the current directory
- We extracted a complete conversation (479KB) from the SQLite database, indicating comprehensive storage

## Implications for Persistent Learning Systems

Based on our research, here are the key implications for designing an optimized persistent learning system:

### Use the Right Tool for Each Job
- **Knowledge Base**: Best for reference information that's occasionally needed
- **Hooks**: Ideal for dynamic, real-time context injection
- **Profiles**: Perfect for managing different working environments
- **Context Files**: Good for project-specific information

### Leverage Native Capabilities
- Use the built-in features of Q Developer CLI where possible
- Extend only where needed with custom solutions

### Optimize for Different Types of Knowledge
- **Reference Knowledge**: Store in the knowledge base
- **Working Principles**: Inject via conversation_start hooks
- **Project Context**: Manage with profiles and context files
- **Dynamic Information**: Gather with per_prompt hooks

### Consider a Hybrid Approach
- Use hooks to inject principles at the start of conversations
- Store reference information in the knowledge base
- Maintain project-specific context in profiles
- Use custom scripts only for gaps in native functionality

This research provides a solid foundation for designing an optimized persistent learning system that leverages Q Developer CLI's native capabilities while extending them where needed.
