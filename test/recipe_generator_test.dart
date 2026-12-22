import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:best_flutter_ui_templates/recipe_hub/models/recipe_model.dart';

void main() {
  late Directory tempDirectory;
  late File imageFile;

  setUp(() async {
    SharedPreferences.setMockInitialValues({});
    tempDirectory = await Directory.systemTemp.createTemp('recipehub_test_');
    imageFile = File('${tempDirectory.path}/photo.jpg');
    await imageFile.writeAsBytes([1, 2, 3]);
  });

  tearDown(() async {
    await tempDirectory.delete(recursive: true);
  });

  test('requires a configured backend instead of returning a fake recipe',
      () async {
    await expectLater(
      RecipeGenerator().generateRecipesFromImage(imageFile),
      throwsA(
        isA<RecipeGenerationException>().having(
          (error) => error.message,
          'message',
          contains('backend URL'),
        ),
      ),
    );
  });

  test('rejects non-HTTP backend URLs', () async {
    final preferences = await SharedPreferences.getInstance();
    await preferences.setString('backend_url', 'ftp://recipes.example');

    await expectLater(
      RecipeGenerator().generateRecipesFromImage(imageFile),
      throwsA(isA<RecipeGenerationException>()),
    );
  });
}
