import 'package:flutter/material.dart';
import 'package:restaurant_finder/screens/search_screen.dart';

void main() {
  runApp(const RestaurantFinderApp());
}

class RestaurantFinderApp extends StatelessWidget {
  const RestaurantFinderApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Restaurant Finder',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.orange),
      ),
      home: const SearchScreen(),
    );
  }
}
