# Frontend

## Overview

The frontend is a Vue 3 + Vite application for the EGF pain detection system. It provides:

- Login and role-based entry
- Client-side patient management and pain detection workflows
- Admin-side dashboard, patient management, and user management
- Shared infrastructure for routing, auth state, API access, polling, toast notifications, and reusable UI shells

## Current Structure

```text
frontend/
├── public/
├── src/
│   ├── api/
│   │   ├── admin.js           # Admin-related API wrappers
│   │   ├── auth.js            # Auth API wrappers
│   │   ├── client.js          # Client-related API wrappers
│   │   └── index.js           # Misc API utilities / legacy helpers
│   ├── components/
│   │   ├── common/
│   │   │   ├── BaseModal.vue
│   │   │   ├── SearchToolbar.vue
│   │   │   └── ToastStack.vue
│   │   ├── layout/
│   │   │   └── AppShell.vue   # Shared sidebar + header layout shell
│   │   └── patients/
│   │       └── PatientRecordsTable.vue
│   ├── composables/
│   │   ├── usePolling.js
│   │   └── useToast.js
│   ├── constants/
│   │   └── app.js             # Roles, storage keys, menu definitions
│   ├── router/
│   │   ├── guards.js          # Route auth and role guards
│   │   └── index.js
│   ├── stores/
│   │   └── user.ts            # Pinia user/session store
│   ├── utils/
│   │   ├── auth.js            # Session helpers and route defaults
│   │   ├── request.js         # Axios instance + interceptors
│   │   └── storage.js         # localStorage access helpers
│   ├── views/
│   │   ├── client/
│   │   │   ├── ClientDashboard.vue
│   │   │   ├── ClientDetection.vue
│   │   │   ├── ClientLayout.vue
│   │   │   └── ClientPatients.vue
│   │   ├── server/
│   │   │   ├── ServerDashboard.vue
│   │   │   ├── ServerLayout.vue
│   │   │   ├── ServerPatients.vue
│   │   │   └── ServerUsers.vue
│   │   ├── Home.vue
│   │   └── LoginView.vue
│   ├── App.vue
│   ├── main.js
│   └── style.css
├── index.html
├── package.json
└── vite.config.js
```

## Architecture Notes

### Shared infrastructure

- `src/utils/request.js` is the single Axios entry for authenticated HTTP requests.
- `src/router/guards.js` centralizes auth and role-based navigation checks.
- `src/stores/user.ts` restores and clears user session state.
- `src/utils/auth.js` and `src/utils/storage.js` isolate session persistence details.

### Reusable UI layer

- `AppShell.vue` is the shared shell for client and admin layouts.
- `SearchToolbar.vue`, `ToastStack.vue`, and `BaseModal.vue` are shared presentation components.
- `PatientRecordsTable.vue` is reused by both client and admin patient pages.

### Page responsibilities

- `Home.vue` handles quick role-based login entry and pending-account messaging.
- `LoginView.vue` handles the main login/register experience.
- `ClientDetection.vue` owns upload, preview, configuration, and result display for pain detection.
- Dashboard and management pages focus on composing shared modules with page-specific data fetching.

## Development Guidance

- Add API wrappers in `src/api/` before calling backend endpoints from views.
- Prefer shared composables/components before introducing page-local utility logic.
- Keep session reads/writes inside `utils/auth.js`, `utils/storage.js`, or `stores/user.ts`.
- Keep role/menu definitions in `src/constants/app.js`.
- When adding new client/admin sections, first consider whether they fit into `AppShell` and existing common components.

## Verification

Production build can be verified with:

```bash
npm run build
```

The current refactored frontend passes this build check.

## Related Doc

See [docs/frontend-architecture.md](../docs/frontend-architecture.md) for a Chinese architecture summary.
