import 'dart:convert';

import 'package:http/http.dart' as http;

class ApiService {
  ApiService({required this.baseUrl});

  final String baseUrl;

  Future<List<Map<String, dynamic>>> search({required String query}) async {
    final uri = Uri.parse('$baseUrl/search').replace(queryParameters: {
      'query': query,
      'size': '10',
    });

    final response = await http.get(uri);
    if (response.statusCode != 200) {
      throw Exception('Search failed: ${response.statusCode}');
    }

    final jsonBody = json.decode(response.body) as Map<String, dynamic>;
    final rawItems = jsonBody['items'];
    if (rawItems is! List) {
      return [];
    }

    return rawItems
        .whereType<Map>()
        .map((e) => e.map((key, value) => MapEntry('$key', value)))
        .toList();
  }
}
