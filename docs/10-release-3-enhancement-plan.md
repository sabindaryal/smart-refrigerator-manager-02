# Release 3: Inventory and Household Enhancements

## Purpose and scope

This release implements the eight enhancement areas agreed for the Smart Refrigerator Manager: shopping list, expiry reminders, precise quantities, food storage guidance, household sharing, recipe preferences, waste insights, and improved inventory filtering/sorting. It extends the current Spring Boot, Spring Security, JPA, and browser-based application. The Flutter QR-scanning client remains out of scope.

## Product outcome

A signed-in user can maintain measurable food stock, act on expiry and restock signals, plan meals around household preferences, review waste patterns, and share a fridge with a known registered account. All account data is protected by authenticated API ownership checks. English and Japanese labels are available for the new user interface.

## ScrumDesk setup guide

Create a ScrumDesk project called **Smart Refrigerator Manager - Release 3**. Use a two-week sprint cadence. Create the following workflow columns: Product Backlog, Ready, In Progress, Code Review, Verification, Done. Add labels `backend`, `frontend`, `security`, `localization`, `documentation`, and `release-3`.

### Epic R3-E1 - Shopping list

**Goal:** turn restock signals into a trackable household shopping list.

- **Story R3-1.1:** As a user, I can add a shopping item and amount so I can remember what to buy.
  - Acceptance: name is required; amount must be positive with at most three decimal places; the item is visible after refresh.
- **Story R3-1.2:** As a household member, I can mark an item purchased or remove it.
  - Acceptance: state persists; only users with fridge access can change it.
- **Story R3-1.3:** As a user, I can add all inventory items marked for restock to the list.
  - Acceptance: item name, current quantity, and unit are copied; repeated use may create duplicate entries and those can be removed.

### Epic R3-E2 - Expiry reminders

**Goal:** help users act before food expires.

- **Story R3-2.1:** As a user, I can configure an expiry reminder window from 0 to 30 days.
- **Story R3-2.2:** As a user, I can see items due on or before the configured window on the dashboard.
  - Acceptance: reminders are recalculated from current inventory and dates; no separate notification is created for another household.

### Epic R3-E3 - Accurate quantities and units

**Goal:** represent partial use and measurement correctly.

- **Story R3-3.1:** As a user, I can store and consume fractional quantities for kg, g, L, and mL.
  - Acceptance: up to three decimal places are accepted; stock cannot be consumed below zero; remaining quantity is retained.
- **Story R3-3.2:** As a user, I can choose the appropriate unit for pieces, packs, bottles, cartons, portions, and weights/volumes.
  - Acceptance: food-name unit suggestions remain editable; the selected unit is displayed consistently in inventory, waste, and list views.

### Epic R3-E4 - Storage guidance

**Goal:** make safe storage decisions easier.

- **Story R3-4.1:** As a user, I can mark food fresh/packaged or cooked/leftovers and see contextual guidance.
  - Acceptance: cooked rice and other leftovers have distinct guidance; packaged product labels remain the primary direction; reference guidance is linked.

### Epic R3-E5 - Household access

**Goal:** let a user share their fridge with another registered account.

- **Story R3-5.1:** As the inventory owner, I can grant access to an existing account by email.
- **Story R3-5.2:** As the owner, I can revoke a shared account's access.
  - Acceptance: inventory, menu suggestions, waste history, and shopping list are household-visible to direct members; unrelated accounts cannot read or mutate them; access changes are enforced server-side. This release grants access immediately to an existing account and does not send a pending email invitation.

### Epic R3-E6 - Recipe controls

**Goal:** make menu suggestions fit a user's needs.

- **Story R3-6.1:** As a user, I can save a dietary preference, avoid-list, serving count, and maximum cooking time.
  - Acceptance: settings persist per user; local suggestions obey time, dietary, and allergy controls where the local recipe catalogue can determine them; optional provider prompts include these constraints.
  - Safety note: allergy filtering is best-effort for a small local recipe catalogue and AI output. Users must verify recipe ingredients; this feature is not medical-grade allergy assurance.

### Epic R3-E7 - Waste insights

**Goal:** understand recurring sources of food waste.

- **Story R3-7.1:** As a user, I can view waste event totals grouped by food category.
  - Acceptance: aggregates use only household-visible waste history and update after a waste event.

### Epic R3-E8 - Inventory discovery

**Goal:** find and prioritize stock quickly.

- **Story R3-8.1:** As a user, I can filter inventory by category, restock status, empty stock, and expiry state.
- **Story R3-8.2:** As a user, I can sort by expiry date, name, or quantity.
  - Acceptance: search and filters can be combined; changing display controls does not mutate stock.

## Suggested sprint plan

### Sprint 1 - Data and safety foundations

- Add household sharing and access checks across food, waste, recipes, and shopping endpoints.
- Add shopping-list persistence and CRUD.
- Add reminder and recipe preference fields to the user profile.
- Review migration compatibility with H2, MySQL, and PostgreSQL.

### Sprint 2 - Dashboard experience

- Build the shopping list and restock action.
- Build expiry reminder and profile preference panels.
- Add category filters and sort controls.
- Add waste insight aggregation and visualization.

### Sprint 3 - Localization and release verification

- Complete English and Japanese copy for all new views and errors.
- Verify account isolation and shared-member access with two accounts.
- Verify quantity precision, stock boundaries, date-window boundaries, and shopping-list state.
- Update README, activity record, contribution record, and assessment evidence.

## Definition of Done

- Acceptance criteria are met and reviewed.
- User-owned or household-shared endpoints verify access on the server.
- English and Japanese visible labels and empty/error states are present.
- Java 21 compilation succeeds.
- Manual verification is recorded with actual results; unperformed checks are marked pending.
- Documentation records feature scope, architecture, limitations, contributor roles, and release evidence.

## Architecture and cohesion decisions

- `FeatureController` defines HTTP contracts; domain checks and orchestration belong to focused services.
- `ShoppingListService` owns shopping-list validation and household access.
- `HouseholdService` centralizes membership and access decisions.
- `FoodService`, `WasteService`, and `MenuSuggestionService` consume the same household access boundary.
- Profile preference validation is separated from display-name/language updates.
- Browser functions call JSON APIs; translated text is maintained in the shared English/Japanese message catalog.

## Release 3 activity record (2026-11-10)

- Added household-scoped inventory and waste access, with owner-managed sharing to a registered email account.
- Added household-visible shopping-list storage, add/toggle/delete controls, and transfer of marked restock items.
- Added configurable dashboard expiry reminders and saved reminder days.
- Added saved dietary preference, allergy list, servings, and maximum recipe time; local and optional AI suggestions receive applicable constraints.
- Added waste event totals and category breakdown visualization.
- Added category filtering and expiry/name/quantity sorting alongside existing search and status filters.
- Reused existing decimal quantity and storage-guidance features as foundations for this release.
- Added English/Japanese interface strings for the added dashboard controls.
- Java 21 compile succeeded. Browser interaction, two-account authorization, database-provider migration, and end-to-end checks remain pending unless recorded separately.

## Contribution and ownership

| Contributor | Responsibility | Work allocation |
| --- | --- | --- |
| Sabind Daryal | Implementation owner | All application coding: Java entities, repositories, services, API controllers, browser UI, localization, and integration fixes. |
| Harsha | ScrumDesk and assessment support | Backlog entry, sprint tracking, acceptance-criteria review, documentation review, and collecting verification evidence. No application coding is assigned to Harsha. |

The contribution table describes planned project responsibilities and must be reconciled with the actual team agreement before assessment submission.
