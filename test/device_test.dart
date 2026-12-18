import 'package:face_alot/core/mqtt/home_mqtt.dart';
import 'package:face_alot/features/home/smart_control_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('ESP32 light and fan tiles send led1 and fan', (tester) async {
    final v = HomeVitals();
    v.ingest({
      'light': 'OFF',
      'door': 0,
      'fan': 'ON',
      'pump': 'OFF',
      'waterCm': 8,
      'soil': 40,
      'rain': 0,
      'mode': 'MANUAL',
    });
    final calls = <String>[];
    tester.view.physicalSize = const Size(320, 740);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    Future<void> render() => tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: DevicePanel(
            v: v,
            onToggle: (key, on) => calls.add('$key:$on'),
          ),
        ),
      ),
    );
    await render();
    expect(tester.takeException(), isNull);
    expect(find.text('Bơm nước'), findsNothing);
    expect(find.text('Quạt'), findsOneWidget);
    expect(v.lightOn, isFalse);
    expect(v.fanOn, isTrue);
    await tester.tap(find.text('Đèn'));
    expect(calls.last, 'led1:true');
    await tester.tap(find.text('Quạt'));
    expect(calls.last, 'fan:false');
    v.mode = 'AUTO';
    await render();
    await tester.tap(find.text('Đèn'));
    await tester.tap(find.text('Quạt'));
    expect(calls.length, 2);
    await tester.tap(find.text('Cửa'));
    expect(calls.last, 'door_livingroom1:true');
  });

  testWidgets('ESP8266: Đèn and Quạt use the real relays', (tester) async {
    final v = HomeVitals();
    v.ingest({
      'light': 'OFF',
      'door': 0,
      'fan': 'ON',
      'mode': 'MANUAL',
    });
    expect(v.swappedLightFan, isTrue);
    expect(v.lightOn, isTrue);
    expect(v.fanOn, isFalse);
    final calls = <String>[];
    tester.view.physicalSize = const Size(320, 740);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: DevicePanel(
            v: v,
            onToggle: (key, on) => calls.add('$key:$on'),
          ),
        ),
      ),
    );
    expect(find.text('Quạt'), findsOneWidget);
    await tester.tap(find.text('Đèn'));
    expect(calls.last, 'fan_livingroom:false');
    await tester.tap(find.text('Quạt'));
    expect(calls.last, 'led1:true');
  });

  test('No second relay for incomplete telemetry; stale frames expire', () {
    final v = HomeVitals()..ingest({'door': 90, 'light': 'ON', 'mode': 'AUTO'});
    expect(v.hasWater, isFalse);
    expect(v.hasFan, isFalse);
    expect(v.swappedLightFan, isFalse);
    expect(v.doorOpen, isTrue);
    v.received = DateTime.now().subtract(const Duration(seconds: 25));
    expect(v.fresh, isFalse);
  });
}
