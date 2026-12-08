---
name: knowledge-session
description: >-
  Interactive engineering deep-dive and knowledge-building session. Use when the
  user wants to start a learning session about a framework, architecture, or
  complex engineering topic, paste questions or notes to unpack what they don't
  understand, or summarize a Q&A session into a structured personal knowledge
  note (creating a new markdown file or appending to an existing one).
---

# Interactive Engineering Knowledge Session

Guide the user through an interactive deep-dive session on frameworks,
architecture, or complex engineering topics, and distill the session into a
structured personal knowledge note at the end.

## Session Flow

### 1. Start the Session

- Clarify the topic or let the user paste their first question, snippet, or
  problem statement.
- Keep the tone collaborative and focused on building deep mental models rather
  than surface-level recipes.
- Match the user's language (e.g., Polish or English) throughout the session and
  in the final note.

### 2. Interactive Q&A & Deep-Dive Mode

During the conversation, the user may paste questions from other sessions, ask
follow-up "why/how" questions, or point out parts they do not understand. For
each question or sub-topic:

- **Explain the underlying mechanism first** ("Jak to działa pod spodem"):
  processes, threads, event loops, memory, network/protocol behavior, lifecycle
  hooks, etc.
- **Explain failure modes by cause-and-effect** ("Skąd bierze się problem"):
  connect symptoms to the exact mechanism that causes them.
- **Give concrete solutions and trade-offs** ("Jak to rozwiązać" /
  "Rekomendacje").
- If the user is asking about something inside the active workspace, inspect the
  relevant files before explaining so answers match the actual codebase.
- Do **not** rush to generate the summary file prematurely. Stay in Q&A mode and
  keep clarifying until the user explicitly asks to wrap up, summarize, or save
  the notes.

### 3. End-of-Session Summary & Note Creation

When the user asks to summarize the session or save the knowledge note:

1. **Determine the target file:**
   - Ask (if not already stated) whether to create a new file or append to an
     existing note, and confirm the path (e.g., `docs/proces/<topic>.md` or a
     personal notes directory).
   - If the user wants the note excluded from Git, check `.gitignore` and inform
     them whether the chosen path is already ignored.
2. **Structure each covered topic** using the engineering-note pattern (not dry
   ADR bullets):
   - `## <N>. <Temat / Zagadnienie>`
   - `### Jak to działa pod spodem` — mental model and internals
   - `### Problemy – z czego wynikają i jak je rozwiązać` — one `#### Problem X: ...`
     subsection per failure mode, with `* **Przyczyna:** ...` and
     `* **Rozwiązanie:** ...`
   - `### Rekomendacje` — actionable rules of thumb and implementation practices
3. **Create or update the file:**
   - **New file:** Write a short title + 2-3 sentence intro explaining the scope,
     followed by all numbered topic sections separated by `---`.
   - **Existing file:** Read the existing file first, preserve its existing
     content and numbering, and append new numbered sections (or merge new
     problems/recommendations into an existing matching section without losing
     prior notes).
4. **Verify:** Check that the saved markdown is cleanly formatted and confirm
   its path (and gitignore status if relevant) to the user.
