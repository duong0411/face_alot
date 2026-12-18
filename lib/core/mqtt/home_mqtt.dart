import 'dart:async';
import 'dart:convert';
import 'dart:math';

import 'package:flutter/foundation.dart';
import 'package:mqtt_client/mqtt_client.dart';
import 'package:mqtt_client/mqtt_server_client.dart';

import '../alerts/gas_alert.dart';
import '../config.dart';

class HomeVitals {
  double temp = 0, humi = 0, waterCm = 0;
  int gas = 0, door = 0, soil = 0;
  bool gasAlert = false,
      dark = false,
      lightOn = false,
      fanOn = false,
      soilDry = false,
      raining = false,
      waterEmpty = false,
      hasWater = false,
      hasFan = false;
  String mode = 'MANUAL';
  DateTime? received;
  Map<String, dynamic> rules = {};
  bool get doorOpen => door > 10;
  bool get fresh =>
      received != null && DateTime.now().difference(received!).inSeconds < 20;

  /// ESP8266 đã giao: topic led1 đang đóng quạt, đèn thật nằm ở topic fan.
  bool get swappedLightFan => hasFan && !hasWater;
  String get lightKey => swappedLightFan ? 'fan_livingroom' : 'led1';
  String get fanKey => swappedLightFan ? 'led1' : 'fan';

  void ingest(Map<String, dynamic> j) {
    if (j['light'] == null ||
        j['door'] is! num ||
        !['AUTO', 'MANUAL'].contains(j['mode'])) {
      return;
    }
    temp = (j['temp'] as num?)?.toDouble() ?? temp;
    humi = (j['humi'] as num?)?.toDouble() ?? humi;
    gas = (j['gas'] as num?)?.toInt() ?? gas;
    gasAlert = j['gasAlert'] == 1;
    dark = j['dark'] == 1;
    hasWater =
        j.containsKey('waterCm') &&
        j.containsKey('soil') &&
        j.containsKey('rain');
    hasFan = j.containsKey('fan');
    final reportedLight = j['light'] == 'ON';
    final reportedFan = j['fan'] == 'ON';
    lightOn = swappedLightFan ? reportedFan : reportedLight;
    fanOn = swappedLightFan ? reportedLight : reportedFan;
    door = (j['door'] as num).toInt();
    mode = j['mode'];
    final pct = j['soilPct'] ?? j['soil'];
    if (pct is num && pct >= 0 && pct <= 100) soil = pct.toInt();
    soilDry = j['soilDry'] == 1;
    raining = j['rain'] == 1;
    waterCm = (j['waterCm'] as num?)?.toDouble() ?? 0;
    waterEmpty = j['waterEmpty'] == 1;
    received = DateTime.now();
  }
}

class HomeMqtt extends ChangeNotifier {
  MqttServerClient? _client;
  HomeVitals vitals = HomeVitals();
  Timer? _expiry;
  String _chip = '';
  bool get connected =>
      _client?.connectionStatus?.state == MqttConnectionState.connected;
  bool get ready => connected && vitals.fresh && _chip == AppConfig.chipId;
  String _topic(String key) => 'tele/${_chip}_$key/status';

  Future<void> connect() async {
    disconnect();
    _chip = AppConfig.chipId;
    final id = 'facealot_home_${Random().nextInt(1 << 30)}';
    final c = MqttServerClient.withPort(AppConfig.mqttWss, id, 443);
    _client = c;
    c.useWebSocket = true;
    c.websocketProtocols = MqttClientConstants.protocolsSingleDefault;
    c.logging(on: false);
    c.keepAlivePeriod = 30;
    c.autoReconnect = true;
    c.connectionMessage = MqttConnectMessage()
        .withClientIdentifier(id)
        .startClean();
    void offline() {
      if (_client != c) return;
      vitals.received = null;
      notifyListeners();
    }

    c.onDisconnected = offline;
    c.onAutoReconnect = offline;
    c.onAutoReconnected = () {
      if (_client == c) requestRules();
    };
    try {
      await c.connect().timeout(const Duration(seconds: 12));
      if (c != _client) {
        c.disconnect();
        return;
      }
      if (!connected) throw StateError('Offline');
      c.updates?.listen((events) {
        if (c != _client) return;
        for (final e in events) {
          final msg = e.payload as MqttPublishMessage;
          if (msg.header?.retain == true) continue;
          final text = MqttPublishPayload.bytesToStringAsString(
            msg.payload.message,
          );
          if (e.topic == 'tele/$_chip/status' && text == 'offline') {
            offline();
            continue;
          }
          try {
            apply(e.topic, jsonDecode(text) as Map<String, dynamic>);
          } on FormatException {
            continue;
          } on TypeError {
            continue;
          }
        }
        notifyListeners();
      });
      for (final key in [
        'vitals',
        'mode',
        'rules',
        'led1',
        'fan',
        'fan_livingroom',
        'door_livingroom1',
      ]) {
        c.subscribe(_topic(key), MqttQos.atMostOnce);
      }
      c.subscribe('tele/$_chip/status', MqttQos.atMostOnce);
      requestRules();
    } catch (_) {
      if (c == _client) disconnect();
      rethrow;
    }
  }

  Future<void> reconnect() => connect();
  void apply(String topic, Map<String, dynamic> j) {
    final v = vitals;
    if (topic == _topic('vitals')) {
      v.ingest(j);
      if (!v.fresh) return;
      _expiry?.cancel();
      _expiry = Timer(const Duration(seconds: 21), notifyListeners);
      unawaited(
        GasAlert.instance.handleVitals(
          gasAlert: v.gasAlert,
          gas: v.gasAlert ? 1 : 0,
        ),
      );
    } else if (topic == _topic('rules')) {
      if (!j.containsKey('ack') && j.containsKey('doorHoldSec')) v.rules = j;
    } else if (topic == _topic('mode') &&
        ['AUTO', 'MANUAL'].contains(j['value'])) {
      v.mode = j['value'];
    } else if (topic == _topic('door_livingroom1') && j['value'] is num) {
      v.door = (j['value'] as num).toInt();
    } else if (['ON', 'OFF'].contains(j['value'])) {
      final on = j['value'] == 'ON';
      if (topic == _topic(v.lightKey)) v.lightOn = on;
      if (v.hasFan && topic == _topic(v.fanKey)) v.fanOn = on;
    }
  }

  void _send(String topic, String value) {
    if (!connected || _chip != AppConfig.chipId) throw StateError('Offline');
    final b = MqttClientPayloadBuilder()..addUTF8String(value);
    _client!.publishMessage(topic, MqttQos.atLeastOnce, b.payload!);
  }

  void requestRules() {
    if (connected && _chip == AppConfig.chipId) {
      _send(AppConfig.cmndRulesGet, 'GET');
    }
  }

  void setMode(bool auto) {
    if (ready) _send(AppConfig.cmndMode, auto ? 'AUTO' : 'MANUAL');
  }

  void toggle(String key, bool on) {
    if (!ready) return;
    if (key != 'door_livingroom1' && vitals.mode == 'AUTO') return;
    if (![
      vitals.lightKey,
      if (vitals.hasFan) vitals.fanKey,
      'door_livingroom1',
    ].contains(key)) {
      return;
    }
    _send('cmnd/${_chip}_$key/POWER', on ? 'ON' : 'OFF');
  }

  void saveRules(Map<String, num> changes) {
    if (!ready) throw StateError('Offline');
    _send(AppConfig.cmndRules, jsonEncode(changes));
  }

  void disconnect() {
    _expiry?.cancel();
    final c = _client;
    _client = null;
    c?.disconnect();
    vitals = HomeVitals();
  }
}
