# The Case of the Mysterious History Files: An AWS Q CLI Investigation

It was a foggy Tuesday morning when the case landed on my desk. A client had discovered strange JSON files lurking in their ~/.aws/amazonq/history/ directory - files that seemed to contain fragments of conversations, yet weren't referenced anywhere in the official documentation. "What are these files?" they asked. "Where did they come from, and what secrets do they hold?" As a digital detective specializing in AWS mysteries, I knew this wouldn't be a simple case. The files had all the markings of a classic enigma: obscure formats, cryptic naming patterns, and connections to technologies that weren't immediately apparent. Armed with nothing but command-line tools and determination, I set out to uncover the truth behind these mysterious history files.

## The Initial Discovery

My investigation began where all good technical mysteries start - in the terminal. The client had noticed these files while exploring their AWS configuration directory:

```bash
$ ls -la ~/.aws/amazonq/history/
total 2160
drwxr-xr-x  23 user  staff     736 Jul 22 18:15 .
drwxr-xr-x@  8 user  staff     256 Jul 22 21:47 ..
-rw-------   1 user  staff    1506 Jun  5 21:51 chat-history-1d6484c12ad4da807e6c544b956f64e7.json
-rw-------   1 user  staff    1506 Jun 29 08:16 chat-history-30f1b1316a4d5ba2b0cf1309606b9d99.json
-rw-------   1 user  staff    1506 Jun 12 08:13 chat-history-320ebc125ec758366958470d8a8a6a8c.json
-rw-------   1 user  staff    2215 Jul 22 18:15 chat-history-3e203d8b1cc58ea94b4fa2c8ddeac953.json
...
-rw-------   1 user  staff  464318 Jun 21 10:58 chat-history-f4c0cd5828ba319eee81ef918916290f.json
-rw-------@  1 user  staff  197712 Jul 13 22:26 chat-history-f8bc58609c65bdfe32357b21767f4b4d.json
-rw-------   1 user  staff    1486 Jul 19 00:47 chat-history-no-workspace.json
```

A collection of JSON files with cryptic hexadecimal identifiers, varying dramatically in size from 1.5KB to 464KB. Some appeared to be templates or empty structures, while others contained substantial data. But what data? And why were they here?

## The First Clue: File Format Analysis

I began by examining one of the smaller files, careful not to overwhelm my investigation tools. In this line of work, you learn quickly that some files are dangerous to open fully - they can flood your context window with so much data that your cognitive processes grind to a halt. A rookie mistake I wasn't about to make.

```bash
$ cat ~/.aws/amazonq/history/chat-history-no-workspace.json
```

```json
{"filename":"chat-history-no-workspace.json","collections":[{"name":"tabs","data":[],"idIndex":null,"binaryIndices":{"updatedAt":{"name":"updatedAt","dirty":false,"values":[]},"isOpen":{"name":"isOpen","dirty":false,"values":[]}},"constraints":null,"uniqueNames":["historyId"],"transforms":{},"objType":"tabs","dirty":false,"cachedIndex":null,"cachedBinaryIndex":null,"cachedData":null,"adaptiveBinaryIndices":true,"transactional":false,"cloneObjects":false,"cloneMethod":"parse-stringify","asyncListeners":false,"disableMeta":false,"disableChangesApi":true,"disableDeltaChangesApi":true,"autoupdate":false,"serializableIndices":true,"disableFreeze":true,"ttl":null,"maxId":0,"DynamicViews":[],"events":{"insert":[],"update":[],"pre-insert":[],"pre-update":[],"close":[],"flushbuffer":[],"error":[],"delete":[null],"warning":[null]},"changes":[],"dirtyIds":[],"isIncremental":false}],"databaseVersion":1.5,"engineVersion":1.5,"autosave":true,"autosaveInterval":1000,"autosaveHandle":null,"throttledSaves":true,"options":{"adapter":null,"autosave":true,"autoload":true,"autosaveInterval":1000,"persistenceMethod":"fs","serializationMethod":"normal","destructureDelimiter":"$<\n","recursiveWait":true,"recursiveWaitLimit":false,"recursiveWaitLimitDuration":2000,"started":1752904048886},"persistenceMethod":"adapter","persistenceAdapter":null,"verbose":false,"events":{"init":[null],"loaded":[],"flushChanges":[],"close":[],"changes":[],"warning":[]},"ENV":"NODEJS","isIncremental":false}
```

The structure was immediately recognizable to an experienced eye - this was a LokiJS database file, a lightweight document-oriented database commonly used in JavaScript applications. But why would the Amazon Q CLI, written in Rust, be using a JavaScript database format?

## The Dangerous Territory: Examining Larger Files

I needed to look at the larger files, but here's where things get tricky. Opening a 464KB JSON file directly could be disastrous for my investigation tools. In this business, we call it "context overflow" - when a file is so large that attempting to process it all at once causes your cognitive systems to fail.

Instead, I used specialized tools to safely extract just the structure:

```bash
$ jq 'keys' ~/.aws/amazonq/history/chat-history-f4c0cd5828ba319eee81ef918916290f.json
[
  "ENV",
  "autosave",
  "autosaveHandle",
  "autosaveInterval",
  "collections",
  "databaseVersion",
  "engineVersion",
  "events",
  "filename",
  "isIncremental",
  "options",
  "persistenceAdapter",
  "persistenceMethod",
  "throttledSaves",
  "verbose"
]
```

The structure was consistent with the smaller files - definitely LokiJS. But what was inside the collections?

```bash
$ jq '.collections[0].name' ~/.aws/amazonq/history/chat-history-f4c0cd5828ba319eee81ef918916290f.json
"tabs"
```

Tabs? This was getting interesting. Let's see if there's any data:

```bash
$ jq '.collections[0].data | length' ~/.aws/amazonq/history/chat-history-f4c0cd5828ba319eee81ef918916290f.json
1
```

One data entry. Now we're getting somewhere. But what's in it?

```bash
$ jq '.collections[0].data[0] | keys' ~/.aws/amazonq/history/chat-history-f4c0cd5828ba319eee81ef918916290f.json
[
  "$loki",
  "conversations",
  "historyId",
  "isOpen",
  "meta",
  "tabType",
  "title",
  "updatedAt"
]
```

Conversations! Now we're onto something. But how many?

```bash
$ jq '.collections[0].data[0].conversations | length' ~/.aws/amazonq/history/chat-history-f4c0cd5828ba319eee81ef918916290f.json
1
```

And the critical clue:

```bash
$ jq '.collections[0].data[0].conversations[0].clientType' ~/.aws/amazonq/history/chat-history-f4c0cd5828ba319eee81ef918916290f.json
"vscode"
```

"vscode" - now that was unexpected. These files weren't primarily for the CLI at all!

## The Official Storage: SQLite Database

While investigating these mysterious JSON files, I couldn't ignore the official storage mechanism for Amazon Q CLI conversations. The CLI stores its complete conversation history in a SQLite database located at:

```
~/Library/Application Support/amazon-q/data.sqlite3
```

This database contains the entire transcript of your conversations with Amazon Q, including all messages, tool uses, and results. It's what enables the powerful `--resume` flag in the Q CLI, allowing you to pick up conversations exactly where you left off.

But here's where things get dangerous for digital detectives like myself - the conversation entries in this SQLite database are stored as single, enormous lines of JSON. Even a simple `head -1` command on these entries could flood your context window with megabytes of data, causing cognitive overload and investigation failure.

To safely examine this database, you need specialized techniques:

```bash
# Export to a file first
sqlite3 ~/Library/Application\ Support/amazon-q/data.sqlite3 \
  "SELECT * FROM conversations LIMIT 1" > conversation_sample.txt

# Then examine safely with tools like jq
jq 'keys' conversation_sample.txt
```

This approach prevents the dreaded context overflow that has claimed many an investigator before me.

## The Source Code Investigation

To truly understand these files, I needed to examine the Amazon Q CLI source code. I cloned the repository and began searching for clues:

```bash
$ grep -r "lokijs" --include="*.rs" /path/to/amazon-q-cli
No matches found
```

Interesting. No direct references to LokiJS in the Rust code. What about references to the history directory?

```bash
$ grep -r ".aws/amazonq/history" --include="*.rs" /path/to/amazon-q-cli
No matches found
```

Even more curious. The CLI code didn't seem to be directly interacting with these files. But then I found something:

```bash
$ grep -r -i "vscode" /path/to/amazon-q-cli | head -5
/path/to/amazon-q-cli/crates/chat-cli/src/auth/index.html: <span class="pass-icon icon-2x icon icon-vscode-pass success-icon"></span>
/path/to/amazon-q-cli/crates/chat-cli/src/auth/index.html: <span class="icon-2x icon icon-vscode-error denial-icon"></span>
/path/to/amazon-q-cli/crates/amzn-codewhisperer-client/src/types/_ide_category.rs: IdeCategory::VsCode => { /* ... */ },
/path/to/amazon-q-cli/crates/amzn-codewhisperer-client/src/types/_ide_category.rs: VsCode,
/path/to/amazon-q-cli/crates/amzn-codewhisperer-client/src/types/_ide_category.rs: "VSCODE" => IdeCategory::VsCode,
```

References to VS Code throughout the codebase! The CLI was clearly designed to work alongside the VS Code extension, but the history files themselves weren't directly referenced.

## The Case Breaks Open: The VS Code Connection

The pieces finally came together. These LokiJS files weren't primarily for the CLI at all - they were created and used by the Amazon Q Developer extension for VS Code! The clientType field explicitly set to "vscode" was the smoking gun.

VS Code extensions are typically built using web technologies (JavaScript/TypeScript), which explains the use of LokiJS - a popular JavaScript document database. The CLI, meanwhile, uses its own SQLite database for conversation storage, which powers features like the `--resume` flag.

The `--resume` flag is particularly important for CLI users - it allows you to continue a previous conversation exactly where you left off. This works because the SQLite database stores complete conversation histories, unlike the LokiJS files which appear to be more focused on the VS Code extension's needs.

## The Final Revelation

So what are these files really for? They appear to be:

1. Created and primarily used by the Amazon Q Developer extension for VS Code
2. Possibly accessed by the Amazon Q CLI for interoperability with the VS Code extension
3. Using LokiJS as a lightweight, document-oriented database for storing chat history
4. Not directly referenced in the Amazon Q CLI source code, suggesting they are managed by a different component
5. Separate from the main CLI chat history, which is stored in the SQLite database

This explains why these files appeared to be "incomplete transcripts" - they were never meant to be the primary storage for the CLI's chat history, but rather a format used by the VS Code extension that the CLI might interact with for cross-tool compatibility.

## Lessons for the Curious Investigator

If you're exploring the inner workings of Amazon Q CLI yourself, remember these key points:

1. **Mind the context window**: Large JSON files, especially those in the SQLite database, can easily overwhelm your tools if not handled carefully. Always use tools like `jq` to extract only what you need.

2. **The `--resume` flag**: This powerful feature relies on the SQLite database at ~/Library/Application Support/amazon-q/data.sqlite3, not the LokiJS files in ~/.aws/amazonq/history/.

3. **Cross-tool integration**: Amazon Q exists across multiple interfaces (CLI, VS Code, etc.), and these tools may share data in ways that aren't immediately obvious.

4. **Safe investigation techniques**: When exploring unknown files, start small and use tools that let you examine structure before content.

## Case Closed

As I closed my terminal and filed away my notes, I couldn't help but appreciate the elegant design. Two different tools, built with different technologies, working together seamlessly through shared data formats. The mystery of the ~/.aws/amazonq/history/ files wasn't a bug or an oversight - it was a glimpse into the sophisticated architecture that powers the Amazon Q ecosystem.

Another case closed, but in this line of work, there's always another mystery waiting just around the corner. Until next time, happy investigating!

---

*This detective story is based on a real investigation into the Amazon Q CLI and VS Code extension. All technical details are accurate as of July 2025.*
