# RecipeHub

RecipeHub is a Flutter app for turning a food photo into a recipe, browsing meal ideas, saving recipes locally, and asking cooking questions.

## What works today

- Capture a food photo or choose one from the gallery.
- Send the image to a configurable recipe-generation API.
- View generated ingredients and cooking steps.
- Save recipes and images on the device.
- Configure the API endpoint from **Profile → Backend URL**.

Recipe generation requires a running backend with the model files described in [`recipeBackend/README.md`](recipeBackend/README.md). There is no shared production endpoint in this repository. The cooking assistant also uses the configured backend; set `GEMINI_API_KEY` on the server, never in the Flutter app.

## Run the Flutter app

Install Flutter for your platform, then from the repository root:

```sh
flutter pub get
flutter run
```

To run checks:

```sh
flutter analyze
flutter test
```

Without a configured backend URL, recipe generation stops with a clear setup message instead of showing a fabricated recipe. For production, configure an HTTPS endpoint under **Profile → Backend URL**.

## Run the recipe backend

The backend is a research-model inference service, not a turnkey hosted service. It requires the model vocabularies and checkpoint; these files are not included. Follow [`recipeBackend/README.md`](recipeBackend/README.md) to prepare the artifacts and start the API. Protect any public deployment with authentication, rate limiting, request-size limits, monitoring, and a cost budget before connecting it to paying users.

## Commercialization

This repository does not yet include account management, subscription checkout, app-store billing, or server-side entitlement checks. A subscription business model and a practical launch checklist are documented in [`MONETIZATION.md`](MONETIZATION.md). Before selling subscriptions, configure store products and billing, add privacy/terms/support pages, and verify all provider and model licenses.

## Project layout

- `lib/recipe_hub/` — image-to-recipe flow and recipe model.
- `lib/fitness_app/` — existing app screens and navigation, including the recipe library.
- `recipeBackend/` — Python/Flask inference API.
- `test/` — Flutter widget tests.

## License and third-party assets

No license file is currently included. Confirm ownership and licenses for the application code, model checkpoint, model vocabularies, fonts, and images before redistributing or selling the app. Add an appropriate `LICENSE` only after deciding what rights you intend to grant.
