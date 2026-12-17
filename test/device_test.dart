import 'package:face_alot/core/mqtt/home_mqtt.dart';
import 'package:face_alot/features/home/smart_control_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  for (final pump in [true, false]) {
    testWidgets(
      'Relay routing and device tiles: ${pump ? "ESP32" : "ESP8266"}',
      (tester) async {
        final v = HomeVitals();
        expect(v.fresh, isFalse);
        v.ingest({
          'light': 'OFF',
          'door': 0,
          'fan': 'ON',
          'mode': 'MANUAL',
          if (pump) 'pump': 'OFF',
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
        expect(find.text('Bơm nước'), pump ? findsOneWidget : findsNothing);
        await tester.tap(find.text('Quạt'));
        expect(calls.single, pump ? 'fan:false' : 'fan_livingroom:false');
        if (pump) {
          await tester.tap(find.text('Bơm nước'));
          expect(calls.last, 'pump:true');
        }
        await tester.tap(find.text('Đèn'));
        expect(calls.last, 'led1:true');
        v.mode = 'AUTO';
        await render();
        await tester.tap(find.text('Quạt'));
        expect(calls.last, 'led1:true');
        await tester.tap(find.text('Cửa'));
        expect(calls.last, 'door_livingroom1:true');
      },
    );
  }
  test('No second relay for incomplete telemetry; stale frames expire', () {
    final v = HomeVitals()..ingest({'door': 90, 'light': 'ON', 'mode': 'AUTO'});
    expect(v.hasFan || v.hasPump, isFalse);
    expect(v.doorOpen, isTrue);
    v.received = DateTime.now().subtract(const Duration(seconds: 25));
    expect(v.fresh, isFalse);
  });
}
