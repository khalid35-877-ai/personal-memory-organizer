# Development Instructions: Personal Memory Organizer

This document records the intended development workflow, architecture decisions, known challenges, and the preferred way to solve them. It is written so that future AI agents or developers can follow the exact design intent, preserve the offline-first philosophy, and keep backend/mobile interactions consistent.

---

## 1. Core Philosophy

- The app is **offline-first**. Local capture and reminders are the primary functionality.
- The **mobile client is the source of truth** until sync is explicitly added.
- External AI (LLM) is **optional** and only used when internet is available.
- The system must be resilient: if the network is unavailable, the app still works normally.

---

## 2. Primary Development Flow

### Mobile-first behavior

1. Capture input locally.
2. Save it to SQLite immediately.
3. Schedule local notification reminders.
4. If internet is available later, optionally refine the entry via LLM.
5. Only use backend sync after the offline-first client is stable.

### Backend flow

- The backend is not required for MVP.
- The backend should support **deferred sync** rather than being mandatory.
- PostgreSQL is planned for the backend when sync is introduced.
- The backend must accept data from the mobile client and preserve local state semantics.

---

## 3. Key Conversations and Decisions

### Conversation 1: Offline-first vs LLM dependency

- Decision: Local storage is primary, and LLM must not block user workflows.
- Why: The app should be usable without internet.
- Implementation rule: Always persist memory entries locally before any AI request.

### Conversation 2: Voice input design

- Decision: Use built-in speech-to-text on mobile, not as a separate audio storage feature.
- Why: The user wants speech captured as text and saved immediately.
- Implementation rule: Voice capture is a native frontend module. It produces text that is stored in the same note format as keyboard input.

### Conversation 3: Notifications and reminders

- Decision: Reminders are scheduled locally, independent of network state.
- Why: Users expect fixed-time notifications whether online or offline.
- Implementation rule: Use local notifications and keep the reminder state in mobile storage.

### Conversation 4: Backend / GraphQL choice

- Decision: GraphQL is possible but not required for MVP.
- Why: The team may not have GraphQL experience, and REST is simpler initially.
- Implementation rule: If backend sync is added later, design the API to be flexible and optionally support GraphQL.

---

## 4. Common Challenges and Fixes

### Challenge: offline writes conflicting with later sync

- Fix: Add local `syncState`, `remoteId`, and `syncedAt` fields.
- Rule: Do not block local writes on network or backend sync.
- Rule: Sync should run in the background or be triggered manually.

### Challenge: LLM calls failing when offline

- Fix: Check connectivity before LLM requests and queue failed requests.
- Rule: Do not lose the note if the LLM refinement fails.
- Rule: Mark refinement state separately from note creation.

### Challenge: voice-to-text errors or unsupported platforms

- Fix: Provide fallback messaging and allow retry.
- Rule: Default to manual text entry if speech recognition is unavailable.
- Rule: Keep the audio-to-text step optional and non-blocking.

### Challenge: notification reliability across platforms

- Fix: Use a proven local notification plugin and test on both Android and iOS.
- Rule: Persist the reminder schedule in local storage.
- Rule: Rebuild notifications after app restart if needed by the platform.

---

## 5. Important System Rules

- Always treat local SQLite as the first persistence layer.
- Always preserve user content even if external services fail.
- Always keep AI/LLM usage additive, not mandatory.
- Always make reminders and review scheduling work offline.
- Always record the source of capture (`text`, `voice`, `media`).
- Always keep the local and remote models aligned, with sync metadata.

---

## 6. Notes for AI Agents

When generating code, documentation, or tasks:

- Follow the offline-first pattern strictly.
- Keep backend sync as a later feature, not part of initial app behavior.
- Define data models with local and remote fields clearly.
- Capture error paths and fallback behaviors explicitly.
- Preserve the separation between capture, storage, reminder, and AI refinement.

---

## 7. Future Development Checklist

- [ ] Verify offline note creation and editing flows.
- [ ] Verify voice-to-text capture works and saves text correctly.
- [ ] Verify local reminder scheduling triggers notifications reliably.
- [ ] Verify AI refinement only executes when online.
- [ ] Define PostgreSQL sync schema after mobile flows are stable.
- [ ] Decide between REST or GraphQL for backend sync if needed.
