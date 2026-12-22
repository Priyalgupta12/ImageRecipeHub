# Subscription launch plan

The selected business model is a free tier with an optional paid subscription. Billing is **not wired into the app yet**: this repository has no payment SDK, store products, entitlement service, or customer account backend. Do not advertise paid features or accept payment until those pieces are implemented and tested.

## Suggested product split

- **Free:** a small, clearly disclosed number of recipe generations, recipe library, and basic cooking guidance.
- **Pro:** a larger generation allowance, meal planning, dietary and serving-size adaptations, and shopping-list export.

Set limits and prices only after measuring inference costs, retention, and willingness to pay. Keep the free tier useful enough for customers to evaluate the product.

## Required implementation before launch

1. Choose a billing provider that supports Apple App Store and Google Play subscriptions (for example, RevenueCat), then create monthly and annual products in each store.
2. Implement purchases and restore-purchases flows in the app. Keep platform public SDK keys in build configuration; never put private provider credentials in Flutter code.
3. Verify purchases and entitlements on a trusted server. Do not rely on a locally stored `isPremium` flag to authorize expensive backend inference.
4. Enforce free and paid usage limits on the backend, authenticate requests, and add rate limits and cost monitoring.
5. Add account deletion, privacy disclosures, terms, support contact, subscription renewal/cancellation details, and store-required purchase disclosures.
6. Test sandbox purchases, renewals, cancellations, refunds, restore flows, and backend failure cases on both platforms before release.

## Release blockers in this repository

- No trained model checkpoint or vocabulary files are included.
- The current backend is not configured for production hosting or authenticated access.
- The Flutter app's package identifiers and release signing are still template defaults.
- No production billing, account system, privacy policy, or terms are present.
- Confirm that all bundled artwork, fonts, and machine-learning artifacts are licensed for commercial use.

This checklist is engineering guidance, not legal, tax, or pricing advice.
