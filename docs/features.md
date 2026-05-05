# Feature Definitions: Personal Memory Organizer

This document describes each feature in detail, including purpose, user intent, expected behavior, system design, and implementation notes. The goal is to provide clear specifications for AI agents or developers building the product.

---

## Feature 1: Offline-First Capture

### Purpose
Allow users to capture any memory content immediately, even without internet. The app must operate as a standalone local-first application.

### User Intent
A user wants to save thoughts, links, notes, or media quickly without waiting for connectivity or backend synchronization.

### Behavior
- The user can create a new memory entry instantly.
- Captured content is persisted locally before any external processing.
- The app gives immediate confirmation that the data is saved.
- If the device is offline, the user is still able to create, edit, and review entries.

### System Design
- Primary storage is local SQLite database.
- Each memory entry has a unique local identifier.
- Metadata includes creation timestamp, last edited timestamp, and capture source.
- Local cache is the source of truth on the client until sync is enabled.

### Data Model
- `MemoryEntry`
  - `id` (UUID or local integer)
  - `title` (optional)
  - `content` (text)
  - `sourceType` (e.g., handwritten text, voice transcription, link, media)
  - `createdAt`
  - `updatedAt`
  - `isImportant` (boolean, default false)
  - `isRefined` (boolean, default false)
  - `reviewAt` (optional scheduled review datetime)
  - `tags` (optional array or relation)
  - `status` (draft, saved, reviewed)

### Implementation Notes
- Use Flutter plugins for SQLite such as `sqflite` or `moor`/`drift`.
- Design the local schema to be extendable for future sync IDs and remote state.
- Keep the local write path fast and resilient to app restarts.

---

## Feature 2: Native Voice-to-Text Input

### Purpose
Enable users to dictate thoughts naturally and convert them into text entries.

### User Intent
A user wants to capture a memory by speaking, without typing.

### Behavior
- The user taps a voice capture button.
- The app uses the platform’s built-in speech recognition API.
- Speech is converted to text in real time or after the recording.
- The resulting text is saved as a normal memory entry.
- The user may review and edit the transcribed text before saving.

### System Design
- Use Flutter-compatible speech recognition plugins.
- The voice capture module should be independent of AI processing.
- The app should display a transcription preview before final save.
- If speech-to-text fails, the user receives an error message and can retry.

### Data Model
- Store the transcription result in the same `content` field as textual notes.
- Add a `captureSource` field or tag value `voice`.
- Maintain optional fields for original audio file reference if storing recordings.

### Implementation Notes
- Use platform-specific speech recognition APIs through Flutter plugin wrappers.
- Keep the voice flow simple: record → transcribe → save.
- Avoid depending on third-party cloud speech APIs for the MVP.

---

## Feature 3: Local Reminder Scheduling

### Purpose
Remind users to review saved entries at the time they choose.

### User Intent
A user wants to receive a notification at a fixed time to revisit their memory content.

### Behavior
- The user sets a daily review time or review schedule.
- The app schedules local notifications for that time.
- Notifications are delivered even when the app is closed.
- If the user opens a reminder, the related content is shown immediately.

### System Design
- Notification scheduling is managed locally on the device.
- Each scheduled reminder is linked to one or more memory entries.
- Reminder logic should support repeated daily or custom intervals.
- The app stores the next reminder datetime in local storage.

### Data Model
- `Reminder`
  - `id`
  - `memoryEntryId`
  - `scheduledAt`
  - `repeatPattern` (daily, weekdays, custom)
  - `isActive`

### Implementation Notes
- Use Flutter notification plugins like `flutter_local_notifications`.
- Ensure compatibility with Android and iOS background notification systems.
- Keep reminders decoupled from online state.

---

## Feature 4: Optional LLM Refinement and Importance Marking

### Purpose
Provide AI-assisted refinement of entries and identify important content only when internet is available.

### User Intent
A user wants their saved text polished, summarized, or flagged for high importance when online.

### Behavior
- The user can request AI refinement for a note.
- If the device is online, the app sends the text to an LLM endpoint.
- The agent receives a refined version of the text or an importance score.
- The app stores the refined text and marks the item as refined.
- If offline, the option is disabled or queued until connection returns.

### System Design
- AI processing is optional and performed after local save.
- The core app works offline without the AI layer.
- There is a clear separation between local store and external LLM calls.
- Use an asynchronous task or queue for refinement requests.
- The system persists whether an entry has been refined and whether it is deemed important.

### Data Model
- `MemoryEntry` adds:
  - `isRefined`
  - `refinedAt`
  - `importanceLevel` (low, normal, high)
  - `llmSummary` (optional)

### Implementation Notes
- Use a network availability check before calling the LLM API.
- Keep API endpoints abstracted behind a service layer.
- For MVP, maintain the local entry even when the LLM call fails.
- Consider a retry queue for pending refinement requests.

---

## Feature 5: Media and File Attachment Support

### Purpose
Allow users to attach images, files, or links to their memory entries.

### User Intent
A user wants to save supporting context with images, documents, or references.

### Behavior
- The user can attach one or more media items to a note.
- Media is stored locally and associated with the memory entry.
- Attached media is displayed in the review screen.
- If the user removes an entry, its media files are cleaned up.

### System Design
- Store media file references in the local database.
- Keep files in app-specific storage directories.
- Use a relation table for attachments to allow multiple files per entry.
- Display thumbnails or file names in the UI.

### Data Model
- `Attachment`
  - `id`
  - `memoryEntryId`
  - `filePath`
  - `mimeType`
  - `title`
  - `createdAt`

### Implementation Notes
- Use Flutter file picker plugins for media selection.
- Save copies of selected files to app storage to avoid external deletion issues.
- Keep attachment size and storage usage in mind.

---

## Feature 6: Structured Organization and Retrieval

### Purpose
Help users find memories quickly through tags, categories, and search.

### User Intent
A user wants to browse or search their stored memories efficiently.

### Behavior
- The user can tag entries or allow automatic categorization.
- The user can browse memories by date, tag, or importance.
- Search is supported on note text, tags, and titles.
- The app provides a timeline or digest view.

### System Design
- Support tags as a separate table or JSON field.
- Use local search queries on SQLite for speed.
- Provide list sorting and filtering options.
- Optional auto-category generation can be added later.

### Data Model
- `Tag`
  - `id`
  - `name`
- `MemoryEntryTag`
  - `memoryEntryId`
  - `tagId`

### Implementation Notes
- Start with manual tagging and timeline-based browsing.
- Keep search implementation simple and extensible.
- Plan for later semantic search over vector embeddings if needed.

---

## Feature 7: Deferred Sync with PostgreSQL Backend

### Purpose
Provide optional cross-device sync and backup while preserving offline-first behavior.

### User Intent
A user wants their local memories to be backed up and available on other devices once they connect to the internet.

### Behavior
- The app continues to work offline.
- When the device is online, local entries can be uploaded to a backend.
- The backend stores synced entries in PostgreSQL.
- Sync is optional and does not block local save operations.

### System Design
- The mobile app has a local-first architecture with a sync module.
- Sync can be implemented as background tasks or manual sync actions.
- Conflict resolution is based on timestamps and entry IDs.
- The backend can expose REST or GraphQL APIs.

### Data Model
- Add remote identifiers to local entries:
  - `remoteId`
  - `syncedAt`
  - `syncState` (pending, synced, failed)

### Implementation Notes
- For initial development, keep sync out of MVP core flows.
- Use PostgreSQL schema that mirrors local data structures.
- Consider using tools like Hasura or a custom API server later.

---

## Feature 8: User Experience and Workflow

### Purpose
Create a frictionless flow for fast capture, review, and follow-up.

### User Intent
A user wants to interact with the app naturally, capture content quickly, and revisit it when it matters.

### Behavior
- The main screen shows a quick capture button and recent items.
- Entry creation is fast and minimal.
- Each saved item can be reviewed, edited, or marked important.
- Reminder notifications open directly into the relevant entry.

### System Design
- Adopt a lightweight navigation structure.
- Keep core actions visible and easy to access.
- Display summary cards with important markers and next review time.
- Use consistent metadata indicators for refinements and importance.

### Implementation Notes
- Keep the UI minimal for the MVP.
- Prioritize mobile-first usability and quick interactions.
- Separate capture, entry detail, and review flows clearly.

---

## Feature 9: AI Agent Intention Notes

### Intent Summary
The app is intended to be an offline-first personal memory system with optional AI intelligence. The core value is immediate capture, persistent review reminders, and later refinement when internet is available.

### Developer Guidance
- Treat local storage as the primary system.
- Keep AI usage optional and non-blocking.
- Ensure reminders work without network access.
- Design the data model for future sync expansion.
- Provide clear flags for `isRefined`, `isImportant`, and `syncState`.

### System Expectations
- The app should be usable end-to-end without a backend.
- AI enhancement should feel additive, not mandatory.
- Media and voice input should be treated as standard capture sources.
- Sync should be a later enhancement, not a requirement for MVP.

---

## Feature 10: Deployment and Testing Notes

### Purpose
Guide the development and validation of key behaviors.

### Testing Priorities
- Offline creation and retrieval of entries
- Voice capture and transcription flow
- Local reminder scheduling and notification delivery
- LLM refinement request handling when internet is available
- Safe failure of AI features when offline
- Data persistence across app restarts

### Implementation Notes
- Validate the SQLite schema early.
- Mock online/offline behavior in integration tests.
- Keep the system modular so the AI layer can be updated independently.
- Document any API contract for future sync services.
