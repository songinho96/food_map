import 'package:flutter/material.dart';
import 'package:google_maps_flutter/google_maps_flutter.dart';
import 'package:restaurant_finder/services/api_service.dart';
import 'package:restaurant_finder/widgets/restaurant_card.dart';

class SearchScreen extends StatefulWidget {
  const SearchScreen({super.key});

  @override
  State<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends State<SearchScreen>
    with SingleTickerProviderStateMixin {
  final TextEditingController _controller = TextEditingController();
  late final TabController _tabController;
  late final ApiService _apiService;

  bool _isLoading = false;
  String? _error;
  List<Map<String, dynamic>> _items = [];

  static const LatLng _defaultCenter = LatLng(37.5665, 126.9780);

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
    _apiService = ApiService(baseUrl: 'http://127.0.0.1:8000');
  }

  @override
  void dispose() {
    _controller.dispose();
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _search() async {
    final query = _controller.text.trim();
    if (query.isEmpty) {
      setState(() {
        _error = '검색어를 입력해 주세요.';
        _items = [];
      });
      return;
    }

    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final result = await _apiService.search(query: query);
      if (!mounted) return;
      setState(() {
        _items = result;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _error = '검색 중 오류가 발생했습니다: $e';
        _items = [];
      });
    } finally {
      if (!mounted) return;
      setState(() {
        _isLoading = false;
      });
    }
  }

  Set<Marker> _markers() {
    final markers = <Marker>{};

    for (var i = 0; i < _items.length; i++) {
      final item = _items[i];
      final lat = _toDouble(item['lat']);
      final lng = _toDouble(item['lng']);
      if (lat == null || lng == null) continue;

      markers.add(
        Marker(
          markerId: MarkerId('m_$i'),
          position: LatLng(lat, lng),
          infoWindow: InfoWindow(title: (item['name'] ?? '').toString()),
          onTap: () => _openDetail(item),
        ),
      );
    }

    return markers;
  }

  double? _toDouble(dynamic value) {
    if (value is num) return value.toDouble();
    if (value is String) return double.tryParse(value);
    return null;
  }

  void _openDetail(Map<String, dynamic> item) {
    showModalBottomSheet<void>(
      context: context,
      builder: (context) {
        return Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                (item['name'] ?? 'Unknown').toString(),
                style: Theme.of(context).textTheme.titleLarge,
              ),
              const SizedBox(height: 8),
              Text('카테고리: ${(item['category'] ?? '-')}'),
              Text('주소: ${(item['road_address'] ?? item['address'] ?? '-')}'),
              Text('전화: ${(item['phone'] ?? '-')}'),
              Text('출처: ${(item['source'] ?? '-')}'),
              const SizedBox(height: 8),
            ],
          ),
        );
      },
    );
  }

  Widget _buildBody() {
    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }
    if (_error != null) {
      return Center(child: Text(_error!));
    }
    if (_items.isEmpty) {
      return const Center(child: Text('검색 결과가 없습니다.'));
    }

    return TabBarView(
      controller: _tabController,
      children: [
        ListView.builder(
          itemCount: _items.length,
          itemBuilder: (context, index) {
            final item = _items[index];
            return RestaurantCard(
              item: item,
              onTap: () => _openDetail(item),
            );
          },
        ),
        GoogleMap(
          initialCameraPosition: const CameraPosition(
            target: _defaultCenter,
            zoom: 12,
          ),
          markers: _markers(),
          myLocationButtonEnabled: false,
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Restaurant Finder'),
        bottom: TabBar(
          controller: _tabController,
          tabs: const [
            Tab(text: 'List'),
            Tab(text: 'Map'),
          ],
        ),
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _controller,
                    decoration: const InputDecoration(
                      hintText: '음식점 또는 메뉴 검색',
                      border: OutlineInputBorder(),
                    ),
                    onSubmitted: (_) => _search(),
                  ),
                ),
                const SizedBox(width: 8),
                ElevatedButton(
                  onPressed: _isLoading ? null : _search,
                  child: const Text('검색'),
                ),
              ],
            ),
          ),
          Expanded(child: _buildBody()),
        ],
      ),
    );
  }
}
