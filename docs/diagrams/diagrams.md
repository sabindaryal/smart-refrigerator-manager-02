# Smart Refrigerator Manager UML diagrams

The diagrams in this folder were checked against the current Java entities, controllers, services, repositories, security configuration, and browser JavaScript. The `.puml` files are the editable PlantUML source; the `.png` files are readable previews. They are source-verified project diagrams, not exports from Visual Paradigm or GitUML.

## Use case diagram

`use-case-diagram.png` and `use-case-diagram.puml` show guest, authenticated-user, and household-owner roles, plus the optional SMTP and AI integrations. The actor and use cases are limited to behavior present in the current web application. The Flutter QR scanner and unimplemented invitation-acceptance flow are excluded.

Implementation details represented in the diagram:

- Profile language selection accepts English (`en`) and Japanese (`ja`). A Nepali server message bundle exists but is not offered by the profile language control.
- Password-reset email delivery uses SMTP when configured; local development can use a logging fallback.
- Menu suggestions use local ingredient matching by default and may call the configured AI-compatible provider. The allergy disclaimer remains applicable.
- Waste insights count and group events by category/reason; the current raw `totalQuantity` sum does not normalize units.

## Class diagrams

`class-diagram.png` and `class-diagram.puml` show the five persistent JPA model classes and their fields/relationships. `Food.user` is optional in the entity mapping because its `@JoinColumn` does not specify `nullable=false`; the application service assigns the current user when saving inventory. `WasteEvent.user`, `ShoppingItem.user`, and both `HouseholdShare` references are mandatory.

The model relationships are:

- One `User` can be associated with zero or more `Food`, `WasteEvent`, and `ShoppingItem` records.
- A `Food` can have zero or one associated `User` at the JPA mapping level.
- Each `WasteEvent`, `ShoppingItem`, and `HouseholdShare` references one `User` in each declared user role.
- `HouseholdShare` has distinct `owner` and `member` roles and a unique `(owner_id, member_id)` constraint.

## Sequence diagrams

The complete implemented web-system sequence diagram is split by user journey so the whole application can be represented without putting unrelated actions into one unreadable interaction. Each PNG and scalable SVG has a corresponding editable PlantUML source:

- `main-sequence-diagram.png` / `main-sequence-diagram.svg` / `main-sequence-diagram.puml`: the report-ready overview of opening inventory, adding food, consuming a partial quantity, recording waste transactionally, and reviewing the user's waste history. This is the main sequence to include in the assessment report.

- `AuthenticationFlows.png` / `authentication-sequence.puml`: registration, Spring Security login, reset-code request, and password reset.
- `InventoryFlows.png` / `inventory-sequence.puml`: inventory listing, create, update, delete, and measured consumption, including authorization and stock outcomes.
- `WasteFlows.png` / `waste-sequence.puml`: transactional waste recording, partial/full stock reduction, history, and insights.
- `MenuSuggestionFlow.png` / `menu-suggestions-sequence.puml`: household inventory filtering, optional configured AI, local fallback, and returned suggestions.
- `ProfileExpiryFlows.png` / `profile-expiry-sequence.puml`: profile/language and recipe-preference updates plus calculated expiry reminders.
- `ShoppingHouseholdFlows.png` / `shopping-household-sequence.puml`: shared shopping-list operations and direct household share/revoke.
- `partial-consumption-sequence.png` / `partial-consumption-sequence.puml`: the focused measured-consumption sequence retained for a concise single-feature submission.

The diagrams follow current behavior and show validation, permission, provider-fallback, and success branches where those are implemented. They also call out known behavior that should not be mistaken for intended behavior:

- An unauthenticated API request can be redirected by form login to `/login`. Browser `fetch()` follows redirects by default; the current consume UI checks `response.ok`, so a final login-page `200` can look like success.
- Missing food IDs in update/delete/consume paths can throw `RuntimeException` without a controller-specific mapping; framework handling determines the response.
- Waste insight quantities are summed as raw numbers and are not converted between units.
- AI suggestions include inventory and user preference data in the configured provider request; the call is made only when an AI API key is configured. Local matching is the fallback.

## Source files checked

- Models: `User`, `Food`, `WasteEvent`, `ShoppingItem`, `HouseholdShare`.
- Consumption: `FoodController`, `FoodService`, `FoodRepository`.
- Access control: `HouseholdService`, `HouseholdShareRepository`, `SecurityConfig`.
- Related use cases: `UserController`, `FeatureController`, `DashboardController`, `ShoppingController`, `HouseholdController`, `UserService`, `WasteService`, `MenuSuggestionService`, `ShoppingListService`, and the corresponding repositories.
- Browser behavior: `static/js/app.js` and `static/js/i18n.js`.

The class/use-case preview images are regenerated with `render_project_diagrams.py` using Python and Pillow. Sequence previews are rendered from their `.puml` sources with PlantUML, for example `java -jar plantuml.jar -tpng docs/diagrams/*-sequence.puml`. For the assessment tool workflow, GitUML can be used to generate an automatic class-diagram draft from the public GitHub repository, then compare it with these checked fields/relationships. Recreate/refine the use-case view in Visual Paradigm if the submission specifically requires a Visual Paradigm project/export.
