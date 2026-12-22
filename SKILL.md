# RecipeHub contributor skill

Use this guide when modifying this repository.

## Product scope

RecipeHub is a Flutter food-photo recipe app backed by a Python/Flask model API. The mobile app captures or selects an image, sends it to the configured `/predict` endpoint, displays the response, and stores saved recipes locally.

## Important constraints

- There is no default or production API endpoint. Backend URLs are user-configured in Profile settings.
- Model checkpoints and vocabulary files are not checked into the repository.
- Do not add API keys, billing secrets, signing keys, or customer data to source control.
- The app is not subscription-ready until purchases, server-side entitlement checks, privacy/terms, and store configuration are complete.
- Keep error paths explicit. Never replace failed AI responses with a success-looking sample recipe.
- Preserve mobile and web compatibility when changing file, camera, or storage flows.

## Before changing code

1. Read the relevant screen, service, and model files together.
2. Check the README and backend setup notes for assumptions.
3. Keep changes focused and add tests for behavior that changes.

## Validation

From the repository root, run:

```sh
flutter pub get
flutter analyze
flutter test
```

For backend changes, install `recipeBackend/requirements.txt` in an isolated Python environment and run the relevant API tests. Do not download large model artifacts as part of routine tests.
