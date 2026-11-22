# 4. System Design

## 4.1 Proposed Architecture

The project will retain its existing Spring Boot client-server architecture and extend it with three major enhancements:

1. Multilingual localization.
2. Food waste tracking and analytics.
3. AI-powered recipe recommendations.

## 4.2 Multilingual Localization Design

The localization feature will use Spring Boot's built-in internationalization support.

The proposed components are:

- `CookieLocaleResolver`: Stores the selected language in a browser cookie.
- `LocaleChangeInterceptor`: Handles language changes through a request parameter.
- `MessageSource`: Loads translated messages from language-specific properties files.
- Thymeleaf message expressions: Display translated server-rendered content.
- JavaScript localization: Displays translated dynamic content and user notifications.

Server-side message bundles present in the source are:

- `messages.properties` — English.
- `messages_ja.properties` — Japanese.
- `messages_ne.properties` — Nepali.

The profile language API currently accepts `en` and `ja`. A Nepali server message bundle exists, but the profile language selector and browser JavaScript dictionary do not offer Nepali.

## 4.3 Language Preference Persistence

The application uses both mechanisms: `LocaleConfig` provides an `APP_LOCALE` cookie for server-side locale resolution, while the `User` entity stores `preferredLanguage` and the profile API saves the English/Japanese selection. The browser JavaScript applies the selected dictionary and persists the profile preference for the signed-in account.

## 4.4 Existing System Compatibility

The implementation will preserve:

- Existing user registration and authentication.
- Existing food inventory records.
- Existing database category values.
- Existing user-specific data access.
- Existing food status codes used by application logic.

Only presentation text will be translated. Database values and internal application status codes will remain language-independent.
