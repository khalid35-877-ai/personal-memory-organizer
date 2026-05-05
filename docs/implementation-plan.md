# Implementation Plan: Personal Memory Organizer

Use this checklist to track development progress step by step. Each item is grouped by phase and includes a short description for clarity.

---

## Phase 1: Foundation (Offline-First Mobile MVP)

- [x] Define and finalize the local data model for memory entries
  - `MemoryEntry`, tags, attachments, reminders, refinement metadata
- [x] Set up the Flutter project structure
  - screens, services, models, repositories
- [x] Implement local SQLite storage
  - create database schema, migrations, data access methods
- [x] Build the basic note capture screen
  - text input, save button, confirmation flow
- [x] Implement local note listing and detail screens
  - show recent items, open/edit saved notes
- [x] Add metadata and source tracking
  - capture source, createdAt, updatedAt, isImportant, isRefined

## Phase 2: Voice Input and Media Support

- [ ] Integrate native speech-to-text capture
  - add voice button, capture flow, transcription preview
- [ ] Save voice-transcribed text as a normal note
  - store `voice` source type, allow editing before save
- [x] Add media attachment support
  - attach images/files, save local references, display attachments
- [x] Implement attachment cleanup
  - remove files when note is deleted or attachment removed

## Phase 3: Reminder and Notification System

- [ ] Design reminder scheduling model
  - `Reminder` entity, repeat patterns, next scheduled time
- [ ] Integrate local notification plugin
  - schedule notifications, handle taps, display reminders
- [ ] Add reminder UI controls
  - set review time, enable/disable reminder, repeat options
- [ ] Persist reminders in local storage
  - survive app restarts, rebuild notifications if required

## Phase 4: Optional AI Refinement Layer

- [ ] Define AI refinement metadata
  - `isRefined`, `refinedAt`, `importanceLevel`, `llmSummary`
- [ ] Add online connectivity check
  - detect internet availability before AI calls
- [ ] Implement refinement request flow
  - send note text to LLM only if online, save refined result
- [ ] Show refinement status in UI
  - indicate when a note is refined or marked important
- [ ] Handle offline/refinement failures gracefully
  - queue pending requests or disable feature when offline

## Phase 5: Sync Planning and Backend Preparation

- [ ] Define backend sync data model
  - remote IDs, sync state, timestamps, conflict rules
- [ ] Decide on backend API style
  - REST or GraphQL based on developer preference
- [ ] Document PostgreSQL schema for sync
  - notes, attachments, reminders, tags, user metadata
- [ ] Add sync metadata to local data model
  - `remoteId`, `syncState`, `syncedAt`
- [ ] Create backend design notes for future implementation
  - optional services, API contract, offline sync behavior

## Phase 6: UI/UX Polish and Testing

- [ ] Refine the main user flow
  - capture, review, remind, edit
- [ ] Add list filtering and search basics
  - search by text, tags, importance
- [ ] Improve mobile styling and spacing
  - clean cards, metadata chips, action buttons
- [ ] Test across Android and iOS (if available)
  - voice capture, notifications, storage persistence
- [ ] Validate offline and online behavior
  - create notes offline, refine online, preserve state
- [ ] Document known issues and fix patterns
  - record backend/mobile challenges in `development-instructions.md`

---

## Notes

- Prioritize offline first: every note must be saved locally before any network or AI action.
- Keep AI features optional and non-blocking.
- Backend sync is a future enhancement, not required for the MVP.
- Use the checkboxes to move from foundation to polish in a clear order.
