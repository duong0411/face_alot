import 'dart:io';

import 'package:face_alot/core/api/api_errors.dart';
import 'package:face_alot/core/mqtt/door_mqtt.dart';
import 'package:face_alot/core/mqtt/home_mqtt.dart';
import 'package:face_alot/core/providers/auth_provider.dart';
import 'package:face_alot/core/theme/app_theme.dart';
import 'package:face_alot/core/widgets/home_atmosphere.dart';
import 'package:face_alot/core/widgets/house_code_sheet.dart';
import 'package:face_alot/features/auth/login_screen.dart';
import 'package:face_alot/features/auth/register_screen.dart';
import 'package:face_alot/features/face/face_register_screen.dart';
import 'package:face_alot/features/face/face_unlock_screen.dart';
import 'package:face_alot/features/home/home_screen.dart';
import 'package:face_alot/features/home/smart_control_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Đặt SHOTS=1 và chạy với --update-goldens để xuất ảnh màn hình.
final _shots = Platform.environment['SHOTS'] == '1';

Future<void> _loadFonts() async {
  final be = FontLoader('BeVietnamPro');
  for (final w in ['Regular', 'Medium', 'SemiBold', 'Bold', 'ExtraBold']) {
    be.addFont(rootBundle.load('assets/fonts/BeVietnamPro-$w.ttf'));
  }
  await be.load();
  final icons = FontLoader('MaterialIcons')
    ..addFont(rootBundle.load('fonts/MaterialIcons-Regular.otf'));
  await icons.load();
}

Widget _app(Widget home) => ChangeNotifierProvider(
  create: (_) => AuthProvider(),
  child: MaterialApp(
    debugShowCheckedModeBanner: false,
    theme: AppTheme.light(),
    home: home,
  ),
);

HomeVitals _vitals() => HomeVitals()
  ..ingest({
    'light': 'ON',
    'door': 0,
    'fan': 'OFF',
    'waterCm': 8,
    'soil': 40,
    'rain': 0,
    'temp': 28.4,
    'humi': 71,
    'mode': 'MANUAL',
  });

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    await _loadFonts();
  });

  final screens = <String, Widget Function()>{
    'login': () => const LoginScreen(),
    'register': () => const RegisterScreen(),
    'home': () => const HomeScreen(),
    'face_register': () => const FaceRegisterScreen(),
    'control': () => Scaffold(
      body: HomeAtmosphere(
        child: SafeArea(
          child: ListView(
            padding: const EdgeInsets.all(20),
            children: [
              DevicePanel(v: _vitals(), onToggle: (_, _) {}),
              const SizedBox(height: 16),
              VitalsPanel(v: _vitals()),
            ],
          ),
        ),
      ),
    ),
    'control_offline': () => Scaffold(
      body: HomeAtmosphere(
        child: ListView(
          padding: const EdgeInsets.all(20),
          children: [
            ConnectionPanel(
              connecting: false,
              serverReached: true,
              onRetry: () {},
              onChangeHouse: () {},
            ),
          ],
        ),
      ),
    ),
    for (final s in UnlockStage.values)
      'unlock_${s.name}': () => Scaffold(
        backgroundColor: const Color(0xFF66757E),
        body: UnlockOverlay(
          stage: s,
          status: s == UnlockStage.doorFailed
              ? 'Cửa chưa phản hồi. Kiểm tra nguồn điện, WiFi của bộ điều khiển và mã nhà.'
              : 'Đưa khuôn mặt vào khung',
          name: 'Minh Anh',
          onRetry: () {},
        ),
      ),
  };

  for (final e in screens.entries) {
    // Máy nhỏ + cỡ chữ lớn là trường hợp dễ tràn giao diện nhất.
    for (final (size, scale) in [
      (const Size(390, 844), 1.0),
      (const Size(320, 568), 1.4),
    ]) {
      testWidgets('${e.key} không tràn ở ${size.width} x$scale', (t) async {
        t.view.physicalSize = size;
        t.view.devicePixelRatio = 1;
        t.platformDispatcher.textScaleFactorTestValue = scale;
        addTearDown(t.view.reset);
        addTearDown(t.platformDispatcher.clearTextScaleFactorTestValue);
        await t.pumpWidget(_app(e.value()));
        await t.pump(const Duration(milliseconds: 500));
        expect(t.takeException(), isNull);
        if (_shots) {
          await expectLater(
            find.byType(MaterialApp),
            matchesGoldenFile(
              '../build/shots/${e.key}_${size.width.toInt()}.png',
            ),
          );
        }
      });
    }
  }

  testWidgets('đăng nhập báo lỗi ngay tại ô nhập', (t) async {
    await t.pumpWidget(_app(const LoginScreen()));
    await t.tap(find.text('Đăng nhập'));
    await t.pump();
    expect(find.text('Vui lòng nhập email'), findsOneWidget);
    expect(find.text('Vui lòng nhập mật khẩu'), findsOneWidget);
  });

  test('chỉ coi là mở khi cửa báo góc mở', () {
    expect(isDoorOpenReport('{"value":90}'), isTrue);
    expect(isDoorOpenReport('{"value":0}'), isFalse);
    expect(isDoorOpenReport('offline'), isFalse);
    expect(isDoorOpenReport('[]'), isFalse);
  });

  test('mã nhà không chứa ký tự đặc biệt của MQTT', () {
    expect(validateHouseCode('esp32'), isNull);
    expect(validateHouseCode(' '), isNotNull);
    expect(validateHouseCode('a/b'), isNotNull);
    expect(validateHouseCode('#'), isNotNull);
  });

  test('lỗi kỹ thuật không lộ ra người dùng', () {
    expect(
      friendlyError(const SocketException('Failed host lookup'), 'x'),
      contains('Kiểm tra mạng'),
    );
    expect(friendlyError(const FormatException('<html>'), 'x'), 'x');
    expect(
      friendlyError(Exception('Email này đã được sử dụng'), 'x'),
      'Email này đã được sử dụng',
    );
  });
}
