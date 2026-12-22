import 'dart:io';
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';
import 'package:shared_preferences/shared_preferences.dart';

class Recipe {
  final String name;
  final String description;
  final List<String> ingredients;
  final List<String> instructions;
  Recipe({
    required this.name,
    required this.description,
    required this.ingredients,
    required this.instructions,
  });
}

class RecipeGenerator {
  static const Duration _requestTimeout = Duration(seconds: 60);

  Future<Uri> _getPredictionUri() async {
    final prefs = await SharedPreferences.getInstance();
    final backendUrl = prefs.getString('backend_url')?.trim();
    if (backendUrl == null || backendUrl.isEmpty) {
      throw RecipeGenerationException(
        'Recipe generation is not configured. Add your backend URL in Profile.',
      );
    }

    final uri = Uri.tryParse(backendUrl);
    if (uri == null ||
        !uri.hasAuthority ||
        (uri.scheme != 'https' && uri.scheme != 'http')) {
      throw RecipeGenerationException(
        'The backend URL must be a valid HTTP or HTTPS address.',
      );
    }

    final normalizedUrl = backendUrl.replaceFirst(RegExp(r'/+$'), '');
    return Uri.parse('$normalizedUrl/predict');
  }

  Future<List<Recipe>> generateRecipesFromImage(File imageFile) async {
    if (!await imageFile.exists()) {
      throw RecipeGenerationException('The selected image could not be found.');
    }

    final uri = await _getPredictionUri();
    final request = http.MultipartRequest('POST', uri)
      ..files.add(
        await http.MultipartFile.fromPath(
          'file',
          imageFile.path,
          filename: 'recipe-image.jpg',
          contentType: MediaType('image', 'jpeg'),
        ),
      );

    final streamedResponse =
        await request.send().timeout(_requestTimeout);
    final response = await http.Response.fromStream(streamedResponse)
        .timeout(_requestTimeout);

    Map<String, dynamic> body;
    try {
      final decoded = json.decode(response.body);
      if (decoded is! Map<String, dynamic>) {
        throw const FormatException('Expected a JSON object.');
      }
      body = decoded;
    } on FormatException {
      throw RecipeGenerationException(
        response.statusCode == 200
            ? 'The recipe service returned an unreadable response.'
            : 'Recipe generation failed (HTTP ${response.statusCode}).',
      );
    }

    if (response.statusCode != 200 || body['status'] != 'success') {
      final message = body['error']?.toString();
      throw RecipeGenerationException(
        message == null || message.isEmpty
            ? 'Recipe generation failed (HTTP ${response.statusCode}).'
            : message,
      );
    }

    final title = body['title'];
    final rawIngredients = body['ingredients'];
    final rawInstructions = body['instructions'];
    if (title is! String ||
        rawIngredients is! List ||
        rawInstructions is! List ||
        rawIngredients.any((item) => item is! String) ||
        rawInstructions.any((item) => item is! String)) {
      throw RecipeGenerationException(
        'The recipe service returned incomplete recipe data.',
      );
    }

    final ingredients = List<String>.from(rawIngredients);
    final instructions = List<String>.from(rawInstructions);
    return [
      Recipe(
        name: title,
        description: 'A generated recipe with ${ingredients.length} ingredients',
        ingredients: ingredients,
        instructions: instructions,
      ),
    ];
  }
}

class RecipeGenerationException implements Exception {
  final String message;

  const RecipeGenerationException(this.message);

  @override
  String toString() => message;
}