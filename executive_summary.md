# Amazon Q Developer CLI: Executive Summary (Updated)

## Overview

This document provides a concise summary of our investigation into Amazon Q Developer CLI's core features and their implications for building persistent learning systems.

## Key Findings

### 1. Knowledge Base
- **RAG-based system** for storing and retrieving information
- **Not automatically queried** for every prompt
- Requires **explicit references to the knowledge base** or semantically relevant queries
- Models don't automatically recognize references to "documents" as referring to knowledge base entries
- Different models (Claude 3.5 vs Claude 4) may have different retrieval behaviors
- Best for **reference information** that's occasionally needed

### 2. Hooks
- Run **shell commands** that inject output into conversation context
- Execute **before** prompt processing, with parallel execution
- Two types: `conversation_start` (once per conversation) and `per_prompt` (before each message)
- Limited to **10KB output** with **5-second timeout**
- Ideal for **dynamic, real-time context injection**

### 3. Profiles
- Comprehensive **configuration containers** for different working environments
- Maintain separate **context rules**, **hooks**, and **tool settings**
- Support easy **switching between environments**
- Perfect for managing **different projects** or **programming languages**

### 4. Context Management
- **Multiple uses** of the term "context" without precise definitions in documentation
- Includes conversation history, file context, hook output, and more
- Different types of context have different **integration mechanisms**
- Designed to provide relevant information without explicit mention in each query

### 5. Conversation Storage
- Stored in **SQLite database** at `~/Library/Application Support/amazon-q/data.sqlite3`
- Keys are **directory paths**, values are **JSON-serialized conversation states**
- `--resume` flag enables **directory-specific conversation continuity**
- Complete conversations are stored (extracted example was 479KB)
- JSON files in `~/.aws/amazonq/history/` exist but require further investigation to determine their exact purpose

### 6. MCP (Model Context Protocol)
- **Open protocol** for standardizing context provision to LLMs
- Connects Q to **external tools and services**
- Extends capabilities beyond built-in features
- Useful for **specialized data sources** and **domain-specific functionality**

## Implications for Persistent Learning Systems

### Optimal Feature Usage
- **Knowledge Base**: Store reference documentation, code examples, project specifications
- **Hooks**: Inject principles at conversation start, provide dynamic environment information
- **Profiles**: Manage different projects, languages, or AWS environments
- **Context Files**: Include project-specific information

### Hybrid Approach Recommendation
1. Use **conversation_start hooks** to inject working principles
2. Store **reference information** in the knowledge base
3. Maintain **project-specific context** in profiles
4. Use **custom scripts** only for gaps in native functionality

### Implementation Considerations
- Knowledge base requires **explicit references** to be useful
- Hooks must complete **within 5 seconds** to be included in context
- Profile switching provides a **clean separation** between different working environments
- Conversation storage is **directory-specific**, enabling contextual continuity

## Conclusion

Amazon Q Developer CLI provides a robust set of features for managing context and enhancing AI interactions. By leveraging these native capabilities and understanding their limitations, we can design an optimized persistent learning system that enhances productivity while minimizing custom development work.
