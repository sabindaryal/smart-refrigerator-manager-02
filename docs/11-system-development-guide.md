# Smart Refrigerator Manager System Development Guide

**Release:** 3 enhancement set  
**Runtime:** Java 21, Spring Boot 3.4.1, Spring Security, Spring Data JPA, Thymeleaf, browser JavaScript, H2/MySQL/PostgreSQL profiles.

This guide explains how the current codebase is assembled, how each capability travels from the browser to storage, which files own each responsibility, and how to run and maintain the application. It documents the implementation as it exists in this repository; the separate assessment report remains a working draft for the student to critically complete.

## 1. Product capabilities

| Capability | What it does | Main implementation |
| --- | --- | --- |
| Account registration and login | Creates an account, stores a BCrypt password hash, signs in using a Spring Security session, and signs out by invalidating the session. | `UserController`, `UserService`, `SecurityConfig`, `UserDetailsServiceImpl` |
| Email password reset | Issues a random six-digit code, stores a BCrypt hash and 10-minute expiry, sends it through SMTP when configured, and clears it after successful use. Local development falls back to logging the code. | `UserService`, `OtpEmailService`, `SmtpOtpEmailService`, `LoggingOtpEmailService`, `OtpEmailConfig` |
| User profile and language | Stores display name and preferred language. The visible interface has English/Japanese dictionaries; the message bundles also include Nepali server-side resources. | `User`, `FeatureController`, `UserService`, `static/js/i18n.js` |
| Inventory | Stores food name, expiry date, category, decimal quantity, unit, storage state, restock flag, and owning user. Status is derived from expiry date. | `Food`, `FoodController`, `FoodService`, `FoodRepository` |
| Partial consumption | Validates a positive amount no larger than available stock; subtracts it and saves the remaining amount, or deletes the row when the amount reaches zero. | `POST /api/foods/{id}/consume`, `FoodService.consumeFood`, `app.js` `consumeFood` |
| Waste tracking | Records the name/category/unit/reason/time in waste history and decreases inventory in a single transaction. | `WasteService.recordWaste`, `WasteEvent`, `WasteEventRepository` |
| Storage advice | Lets a user mark an item fresh/packaged or cooked/leftovers and shows advice, with separate handling for cooked rice and general leftovers. | `Food.storageType`, `app.js` `storageGuidance`, `storageCardMarkup`, bilingual strings |
| Shopping list | Persists household-visible items with quantity, unit, and purchase state; marked-for-restock inventory can be copied into the list. | `ShoppingItem`, `ShoppingController`, `ShoppingListService`, `ShoppingItemRepository` |
| Expiry reminders | Calculates a dashboard list of items whose expiry is on/before today plus the user's configured 0-30 day window. This is in-app only, not email/push. | `DashboardController`, `User.expiryReminderDays`, `/api/expiry-alerts` |
| Household sharing | An owner can grant or revoke direct access for a registered account. Access is checked in service logic for inventory, waste, menu input, and shopping list. The grant is immediate, not a pending invitation. | `HouseholdShare`, `HouseholdShareRepository`, `HouseholdService`, `HouseholdController` |
| Menu suggestions | Matches a fixed local recipe set against available stock; optionally calls an OpenAI-compatible completion endpoint if configured. | `MenuSuggestionService`, `/api/menu-suggestions` |
| Recipe preferences | Saves dietary preference, comma-separated allergy avoid-list, serving count and maximum cook time; these guide local matching and the optional AI prompt. This is best-effort, not allergy assurance. | `User`, `PATCH /api/profile/preferences`, `MenuSuggestionService` |
| Waste insights | Aggregates history into event count, total quantity, category count, and reason count; browser renders category bars. | `DashboardController`, `/api/waste/insights`, `app.js` `loadWasteInsights` |
| Search, filters, sorting | Searches name/category; combines category, restock, empty-stock, expiring, and expired filters; sorts by expiry, name, or quantity. | `index.html`, `app.js` `filterFoods` |
| Mobile QR client | Not part of this release. Flutter scanning was explicitly deferred. | Future scope |

## 2. Architecture

The app uses a browser-to-REST-to-service-to-repository flow. Thymeleaf serves the dashboard/auth pages. Browser JavaScript handles events, i18n, dialogs, toasts, filters, and asynchronous API calls. Spring Security establishes the session and filters protected requests. Controllers validate request shape and translate service errors into HTTP responses. Services enforce business rules and account/household access. JPA repositories load and persist entity rows.

```mermaid
flowchart LR
  B[Browser: HTML CSS JavaScript] -->|HTTP session + JSON| S[Spring Security filter chain]
  S --> C[REST and page controllers]
  C --> F[FoodService]
  C --> W[WasteService]
  C --> H[HouseholdService]
  C --> L[ShoppingListService]
  C --> M[MenuSuggestionService]
  F --> R[Spring Data JPA repositories]
  W --> R
  H --> R
  L --> R
  M --> R
  R --> D[(H2 / MySQL / PostgreSQL)]
  M -. optional configured provider .-> AI[Chat completions API]
  U[SMTP or local OTP logger] -. password reset .-> C
```

### Responsibility map

| Layer | Responsibilities | Examples |
| --- | --- | --- |
| Web views | Static structure, forms, dialog slots, stable element IDs. | `templates/index.html`, `login.html`, `signup.html`, `forgot-password.html` |
| Browser UI | Fetches APIs; escapes user strings; translates messages; displays cards and toasts. | `static/js/app.js`, `static/js/i18n.js`, `static/css/style.css` |
| Controllers | HTTP route binding, principal extraction, status mapping. | `FoodController`, `FeatureController`, `DashboardController`, `ShoppingController`, `HouseholdController` |
| Services | Validation, transitions, transactions, access decisions, suggestions. | `FoodService`, `WasteService`, `HouseholdService`, `MenuSuggestionService`, `UserService` |
| Repositories | Entity queries and persistence. | `FoodRepository`, `WasteEventRepository`, `ShoppingItemRepository`, `HouseholdShareRepository`, `UserRepository` |
| Entities | Relational state and domain data. | `User`, `Food`, `WasteEvent`, `ShoppingItem`, `HouseholdShare` |

## 3. Domain data and relationships

```mermaid
erDiagram
  USER ||--o{ FOOD : owns
  USER ||--o{ WASTE_EVENT : records
  USER ||--o{ SHOPPING_ITEM : adds
  USER ||--o{ HOUSEHOLD_SHARE : owner
  USER ||--o{ HOUSEHOLD_SHARE : member
  USER {
    int id PK
    string username
    string email
    string password_hash
    string preferred_language
    int expiry_reminder_days
    string diet_and_allergy_preferences
  }
  FOOD {
    long id PK
    int user_id FK
    string name
    decimal quantity
    string unit
    date expiry_date
    string category
    string storage_type
    boolean needs_restock
  }
  WASTE_EVENT {
    long id PK
    int user_id FK
    string food_name
    decimal quantity
    string unit
    string reason
    datetime recorded_at
  }
  SHOPPING_ITEM {
    long id PK
    int user_id FK
    string name
    decimal quantity
    string unit
    boolean purchased
  }
  HOUSEHOLD_SHARE {
    long id PK
    int owner_id FK
    int member_id FK
  }
```

`Food.quantity` and `WasteEvent.quantity` use `BigDecimal` with precision 10 and scale 3. Food units are validated against a closed set. `Food.user` is excluded from JSON to prevent recursive entity serialization and hiding user data. Shopping items likewise omit the linked `User` from JSON. `HouseholdShare` has a unique owner/member constraint. There is no separate Household aggregate: access is represented by direct share edges. A user sees their own records and records attached to users in direct share edges returned by `HouseholdService.accessibleUserIds`.

## 4. HTTP interface

All `/api/**` routes require an authenticated session. The UI calls them through `api()` in `app.js`.

| Method and route | Purpose | Main checks |
| --- | --- | --- |
| `GET /api/auth/status` | Session status and username for the UI. | Auth status from Spring Security. |
| `GET /api/foods` | Load accessible inventory. | Authenticated principal; accessible user IDs. |
| `POST /api/foods` | Add inventory. | Positive amount, precision, supported unit/storage type. |
| `PATCH /api/foods/{id}` | Change amount/unit/state/restock/date. | Shared access and field validation. |
| `DELETE /api/foods/{id}` | Remove inventory record. | Shared access. |
| `POST /api/foods/{id}/consume` | Use part/all of a stock amount. | `0 < amount <= available`, precision <= 3. |
| `GET /api/waste` | List household-accessible waste records. | Authenticated principal and household-scoped query. |
| `POST /api/foods/{id}/waste` | Reduce food and append a waste event. | Ownership, amount, transaction, supported reason supplied by UI. |
| `GET /api/waste/insights` | Event count, total amount, groups by category/reason. | Uses scoped waste history. |
| `GET /api/menu-suggestions` | Return local recipe matches or configured provider results. | Uses household stock and current user's recipe preferences. |
| `GET /api/expiry-alerts` | Return food expiring within the configured window. | Authenticated profile and household inventory. |
| `GET /api/shopping-list` | List accessible shopping items. | Household accessible IDs. |
| `POST /api/shopping-list` | Create a measured list item. | Name <= 80 chars; amount positive; <= 3 decimals. |
| `PATCH /api/shopping-list/{id}` | Mark purchased/unpurchased. | Household access. |
| `DELETE /api/shopping-list/{id}` | Remove an item. | Household access. |
| `GET /api/household/members` | List accounts this user owns a direct share to. | Authenticated principal. |
| `POST /api/household/members` | Grant account access by registered email. | Cannot share to self or duplicate. |
| `DELETE /api/household/members` | Revoke direct access by email. | Current user must be the share owner. |
| `GET/PATCH /api/profile` | Read/edit display name and language. | Name length, language in `en`/`ja`. |
| `PATCH /api/profile/preferences` | Save reminder and recipe preferences. | Reminder 0-30, servings 1-20, time 5-240, length bounds. |

## 5. Feature flows

### 5.1 Consume a measured amount

1. `displayFoods()` renders the current quantity and `Use amount` action.
2. `consumeFood(id, max)` opens the custom dialog and collects a decimal amount.
3. Browser checks positive finite input and current stock bound.
4. API posts JSON to `/api/foods/{id}/consume`.
5. `FoodController` resolves the authenticated principal and delegates to `FoodService`.
6. `FoodService` checks household access, validates precision, subtracts stock, and persists the remainder. Exact exhaustion removes the row.
7. Browser reloads inventory and displays a localized toast.

### 5.2 Record waste

`recordWaste` submits quantity and reason to `/api/foods/{id}/waste`. `WasteService.recordWaste` runs transactionally: it verifies access and amount, creates a snapshot event containing food name/category/unit/reason/time/user, subtracts the amount from Food, saves either remaining stock or deletes fully wasted stock, then saves the event. The UI refreshes stock, history, and waste insights.

### 5.3 Household sharing

Owner submits an already-registered email to `HouseholdController`. `HouseholdService.share` looks up the account and creates a unique `HouseholdShare`. For each API action, services use `accessibleUserIds` or `canAccess`; the client never supplies a trusted owner ID. Revocation deletes the owner/member relation. A share is immediate; there is no invitation acceptance step or email.

### 5.4 Menu suggestion

`MenuSuggestionService` loads positive household stock. Without `AI_API_KEY`, the service matches normalized food names and Japanese aliases against six local recipes, computes a score from matched ingredients, filters by time and preferences where understood, and returns the top five. If a key is configured, it sends inventory names, amounts, categories, dates, language, dietary preference, avoid-list, portions, and time limit to the configured chat-completions endpoint; provider failure falls back to local matching. Configure the provider only after adding a privacy notice and reviewing third-party handling. AI output and allergy filtering are not guaranteed safe.

## 6. Security and privacy

`SecurityConfig` permits login, signup, reset pages, and static assets; remaining paths require authentication. The session login uses Spring Security and `BCryptPasswordEncoder`. Password reset codes are random, stored as a BCrypt hash, expire after 10 minutes, and are cleared on successful reset. Local OTP logging is development-only; production needs SMTP secrets and must not expose reset codes in logs.

The principal is passed to API controllers with `@AuthenticationPrincipal`. Food, waste, shopping, and household access checks are in services. User foreign keys and response JSON prevent client-supplied user IDs from defining ownership. The API is session-based. **Current code disables Spring CSRF checks on every `/api/**` route**, despite the browser attaching a CSRF header; this should be reviewed before production because session-authenticated state changes may be exposed to cross-site request forgery. Production also needs HTTPS, secrets management, database migrations instead of automatic schema updates, rate limiting for OTP/login, audit policy for household sharing, and privacy handling for AI provider data.

## 7. Localization and UI

`i18n.js` stores English and Japanese dictionaries in `messages.en`/`messages.ja`. `applyLanguage` updates `data-i18n`, placeholder, and aria-label attributes and changes the document language. Dynamic UI calls `text(key)`. When adding UI copy, add both language keys and use `text()`; escape server/user strings with `escapeHtml()`. Category values are persisted in Japanese and translated for display by `categoryName()`. A wider language roadmap should move category keys to stable language-neutral values rather than persisting translated labels.

## 8. Code map and change guidance

| File/directory | How it works / when to change |
| --- | --- |
| `src/main/java/.../config/SecurityConfig.java` | Login, authorization, logout, CSRF configuration. Security changes belong here and need regression review. |
| `.../controller/UserController.java` | Server-rendered login/signup/reset routes and auth status. |
| `.../controller/FoodController.java` | Inventory CRUD and partial consumption JSON routes. Keep HTTP mapping/response concerns here. |
| `.../controller/FeatureController.java` | Waste, recipe, profile, and profile preference routes. |
| `.../controller/DashboardController.java` | Expiry reminder and waste aggregate read endpoints. |
| `.../controller/ShoppingController.java` | Shopping list route contract. |
| `.../controller/HouseholdController.java` | Share and revoke route contract. |
| `.../service/FoodService.java` | Inventory validation, status change, consume, delete, unit/state allow-lists. |
| `.../service/WasteService.java` | Transactional waste event and stock update. |
| `.../service/HouseholdService.java` | Direct share management and shared-access policy. Update this policy before adding new shared entities. |
| `.../service/ShoppingListService.java` | Shopping list validation and membership access. |
| `.../service/MenuSuggestionService.java` | Local matching, preference filters, provider request, fallback. |
| `.../service/UserService.java` | Registration, profile, OTP lifecycle, password encoding. |
| `.../repository/*Repository.java` | Database queries. Add account scoping in repository/service together. |
| `.../model/*.java` | JPA data and validation constraints. Do not expose linked User/password via JSON. |
| `src/main/resources/templates/index.html` | Dashboard markup and UI element IDs expected by `app.js`. |
| `src/main/resources/static/js/app.js` | API client, render, form events, filters/sort, dialogs/toasts. |
| `src/main/resources/static/js/i18n.js` | English/Japanese UI dictionary and language application. |
| `src/main/resources/static/css/style.css` | Layout and responsive visual system. |
| `src/main/resources/application*.properties` | H2/local, optional MySQL, production PostgreSQL. Keep secrets external. |

## 9. Run and configuration

Requirements: Java 21. Default `application.properties` activates `local`, using in-memory H2; data resets when the process stops. Start with `sh mvnw spring-boot:run`; open `http://localhost:8080`. A local demo account is `demo` / `Demo12345!` and local seed creates 20 sample foods when the demo account is absent. Set `DB_URL`, `DB_USERNAME`, `DB_PASSWORD` for the MySQL profile. The production properties use `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` and PostgreSQL.

SMTP settings use `spring.mail.*` and secrets from the runtime environment. Optional AI settings are `AI_API_KEY`, `AI_API_URL`, and `AI_MODEL`. Never commit credentials. H2 is disposable, not a production persistence option.

## 10. Quality evidence and limits

The existing JUnit suite contains a Spring context-load test only. In this documentation task, no automated tests were run or added. Prior implementation verification recorded Java 21 compile, JavaScript syntax checks, `git diff --check`, startup on port 8081 (port 8080 was already occupied), and a login page HTTP 200. The report must not claim feature-level or cross-account tests unless the group runs and records them. Planned cases should include two-account access/revocation, amount boundaries, waste transaction consistency, preference ranges, sharing race/duplicate handling, SQL compatibility, and UI localization.

The latest repository does not contain a top-level license file in this working copy. Confirm the upstream license and fork obligations before asserting redistribution rights. `pom.xml` declares Spring Boot 3.4.1 and Java 21; run compatibility/security checks against the versions actually deployed. No CI workflow is present in `.github` at the time this guide was written.

## 11. Glossary

- **Entity:** a JPA class mapped to a database table.
- **Repository:** Spring Data interface that performs persistent queries.
- **Service:** application component containing business rules and transaction boundaries.
- **Household access:** access to records whose owning user IDs are returned by the direct share graph.
- **BigDecimal scale 3:** at most three fractional decimal places for food amounts.
- **CSRF:** cross-site request forgery, in which a browser may send an authenticated state-changing request from an unintended origin.
- **OTP:** one-time password/code used for a password reset.
- **SRS:** software requirements specification.
