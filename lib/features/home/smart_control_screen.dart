import 'package:flutter/material.dart';
import '../../core/alerts/gas_alert.dart';
import '../../core/config.dart';
import '../../core/mqtt/home_mqtt.dart';
import '../../core/theme/app_theme.dart';
import '../../core/widgets/home_atmosphere.dart';
import '../../core/widgets/house_code_sheet.dart';

class SmartControlScreen extends StatefulWidget {
  const SmartControlScreen({super.key});

  @override
  State<SmartControlScreen> createState() => _SmartControlScreenState();
}

class _SmartControlScreenState extends State<SmartControlScreen> {
  final _mqtt = HomeMqtt();
  bool _connecting = false;
  bool _gasDialogShown = false;

  @override
  void initState() {
    super.initState();
    GasAlert.instance.requestPermission();
    _boot();
  }

  Future<void> _boot() async {
    setState(() => _connecting = true);
    _mqtt.removeListener(_syncFromMqtt);
    _mqtt.addListener(_syncFromMqtt);
    try {
      await _mqtt.connect();
    } catch (_) {
      // Giao diện đọc _mqtt.connected để báo mất kết nối.
    }
    if (mounted) setState(() => _connecting = false);
  }

  Future<void> _changeHouse() async {
    if (await showHouseCodeSheet(context) && mounted) await _boot();
  }

  void _syncFromMqtt() {
    if (mounted && _mqtt.ready) _maybeShowGasDialog(_mqtt.vitals);
  }

  void _maybeShowGasDialog(HomeVitals v) {
    if (!v.gasAlert) {
      _gasDialogShown = false;
      return;
    }
    if (_gasDialogShown || !mounted) return;
    _gasDialogShown = true;
    showDialog<void>(
      context: context,
      barrierDismissible: false,
      builder: (ctx) => AlertDialog(
        icon: const Icon(
          Icons.warning_amber_rounded,
          color: AppColors.danger,
          size: 40,
        ),
        title: const Text('Cảnh báo gas'),
        content: Text(
          'Phát hiện khí gas trong nhà. Hãy khóa bình gas, mở cửa cho thoáng '
          'và không bật tắt thiết bị điện.',
        ),
        actions: [
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: AppColors.danger),
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Đã hiểu'),
          ),
        ],
      ),
    );
  }

  @override
  void dispose() {
    _mqtt.removeListener(_syncFromMqtt);
    _mqtt.disconnect();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _mqtt,
      builder: (context, _) {
        final v = _mqtt.vitals;
        final isAuto = v.mode == 'AUTO';
        return Scaffold(
          body: HomeAtmosphere(
            child: SafeArea(
              child: Column(
                children: [
                  ScreenHeader(
                    title: 'Điều khiển nhà',
                    trailing: StatusDot(
                      ok: _mqtt.ready,
                      label: _mqtt.ready
                          ? 'Đã kết nối'
                          : _connecting
                          ? 'Đang kết nối'
                          : 'Chưa kết nối',
                    ),
                  ),
                  Expanded(
                    child: ListView(
                      padding: const EdgeInsets.fromLTRB(20, 12, 20, 28),
                      physics: const BouncingScrollPhysics(),
                      children: [
                        if (!_mqtt.ready || _connecting)
                          ConnectionPanel(
                            connecting: _connecting,
                            serverReached: _mqtt.connected,
                            onRetry: _boot,
                            onChangeHouse: _changeHouse,
                          )
                        else ...[
                          if (v.gasAlert)
                            const Padding(
                              padding: EdgeInsets.only(bottom: 12),
                              child: _AlertBanner(text: 'Phát hiện khí gas'),
                            ),
                          _ModeSwitch(isAuto: isAuto, onChanged: _mqtt.setMode),
                          Padding(
                            padding: const EdgeInsets.symmetric(vertical: 12),
                            child: Text(
                              isAuto
                                  ? 'Nhà đang tự điều chỉnh. Chọn Thủ công để tự bật tắt.'
                                  : 'Chạm vào thiết bị để bật hoặc tắt.',
                              style: Theme.of(context).textTheme.bodySmall,
                            ),
                          ),
                          DevicePanel(v: v, onToggle: _mqtt.toggle),
                          const SizedBox(height: 22),
                          Text(
                            'Trong nhà',
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                          const SizedBox(height: 10),
                          VitalsPanel(v: v),
                          const SizedBox(height: 16),
                          if (v.rules.isEmpty)
                            OutlinedButton.icon(
                              onPressed: _mqtt.requestRules,
                              icon: const Icon(Icons.sync),
                              label: const Text('Xem cài đặt tự động'),
                            )
                          else
                            _RulesEditor(key: ObjectKey(v), mqtt: _mqtt),
                        ],
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }
}

class _AlertBanner extends StatelessWidget {
  const _AlertBanner({required this.text});
  final String text;
  static const Color color = AppColors.danger;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: color.withValues(alpha: 0.55)),
      ),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(14, 12, 14, 12),
        child: Row(
          children: [
            Icon(Icons.warning_amber_rounded, color: color),
            const SizedBox(width: 10),
            Expanded(
              child: Text(
                text,
                style: Theme.of(context).textTheme.titleSmall?.copyWith(
                  color: color,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Đang kết nối hoặc mất kết nối: nói rõ chuyện gì xảy ra và cần làm gì.
class ConnectionPanel extends StatelessWidget {
  const ConnectionPanel({
    super.key,
    required this.connecting,
    required this.serverReached,
    required this.onRetry,
    required this.onChangeHouse,
  });

  final bool connecting;
  final bool serverReached;
  final VoidCallback onRetry;
  final VoidCallback onChangeHouse;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final (title, message) = connecting
        ? ('Đang kết nối với nhà bạn', 'Vui lòng đợi trong giây lát.')
        : serverReached
        ? (
            'Đang chờ thiết bị trả lời',
            'Nếu chờ lâu, hãy kiểm tra bộ điều khiển đã cắm điện, có WiFi và mã nhà "${AppConfig.chipId}" là đúng.',
          )
        : (
            'Không có kết nối mạng',
            'Kiểm tra WiFi hoặc 4G trên điện thoại rồi thử lại.',
          );
    return SoftPanel(
      padding: const EdgeInsets.all(24),
      child: Column(
        children: [
          if (connecting)
            const CircularProgressIndicator()
          else
            Icon(
              serverReached ? Icons.sensors_rounded : Icons.wifi_off_rounded,
              size: 52,
              color: AppColors.amber,
            ),
          const SizedBox(height: 18),
          Text(title, textAlign: TextAlign.center, style: text.titleMedium),
          const SizedBox(height: 6),
          Text(
            message,
            textAlign: TextAlign.center,
            style: text.bodyMedium?.copyWith(color: AppColors.inkSoft),
          ),
          if (!connecting) ...[
            const SizedBox(height: 20),
            PrimaryButton(label: 'Thử lại', onPressed: onRetry),
            const SizedBox(height: 6),
            TextButton(
              onPressed: onChangeHouse,
              child: const Text('Đổi mã nhà'),
            ),
          ],
        ],
      ),
    );
  }
}

class VitalsPanel extends StatelessWidget {
  const VitalsPanel({super.key, required this.v});
  final HomeVitals v;

  @override
  Widget build(BuildContext context) {
    final metrics = [
      _Metric(
        icon: Icons.thermostat_rounded,
        label: 'Nhiệt độ',
        value: '${v.temp.toStringAsFixed(1)}°C',
      ),
      _Metric(
        icon: Icons.water_drop_outlined,
        label: 'Độ ẩm',
        value: '${v.humi.toStringAsFixed(0)}%',
      ),
      _Metric(
        icon: Icons.shield_outlined,
        label: 'Khí gas',
        value: v.gasAlert ? 'Nguy hiểm' : 'An toàn',
        warn: v.gasAlert,
      ),
      _Metric(
        icon: Icons.wb_sunny_outlined,
        label: 'Ánh sáng',
        value: v.dark ? 'Trời tối' : 'Đủ sáng',
      ),
      if (v.hasWater) ...[
        _Metric(
          icon: Icons.grass_rounded,
          label: v.soilDry ? 'Đất đang khô' : 'Độ ẩm đất',
          value: '${v.soil.clamp(0, 100)}%',
          warn: v.soilDry,
        ),
        _Metric(
          icon: Icons.umbrella_outlined,
          label: 'Ngoài trời',
          value: v.raining ? 'Có mưa' : 'Không mưa',
        ),
        _Metric(
          icon: Icons.water_rounded,
          label: v.waterCm <= 0
              ? 'Bể nước'
              : 'Bể nước, cách ${v.waterCm.toStringAsFixed(1)} cm',
          value: v.waterCm <= 0
              ? 'Chưa đo được'
              : v.waterEmpty
              ? 'Sắp cạn'
              : 'Đủ nước',
          warn: v.waterEmpty,
        ),
      ],
    ];
    return LayoutBuilder(
      builder: (context, c) => Wrap(
        spacing: 12,
        runSpacing: 12,
        children: [
          for (final m in metrics)
            SizedBox(width: (c.maxWidth - 12) / 2, child: m),
        ],
      ),
    );
  }
}

class _Metric extends StatelessWidget {
  const _Metric({
    required this.icon,
    required this.label,
    required this.value,
    this.warn = false,
  });

  final IconData icon;
  final String label;
  final String value;
  final bool warn;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return SoftPanel(
      padding: const EdgeInsets.all(14),
      child: SizedBox(
        width: double.infinity,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(
              icon,
              size: 22,
              color: warn ? AppColors.danger : AppColors.sage,
            ),
            const SizedBox(height: 8),
            Text(
              value,
              style: text.titleMedium?.copyWith(
                color: warn ? AppColors.danger : AppColors.ink,
              ),
            ),
            Text(
              label,
              style: text.bodySmall?.copyWith(color: AppColors.inkSoft),
            ),
          ],
        ),
      ),
    );
  }
}

class _ModeSwitch extends StatelessWidget {
  const _ModeSwitch({required this.isAuto, required this.onChanged});

  final bool isAuto;
  final ValueChanged<bool> onChanged;

  @override
  Widget build(BuildContext context) {
    return SoftPanel(
      padding: const EdgeInsets.all(6),
      child: Row(
        children: [
          Expanded(
            child: _ModeChip(
              selected: !isAuto,
              label: 'Thủ công',
              icon: Icons.touch_app_rounded,
              onTap: () => onChanged(false),
            ),
          ),
          Expanded(
            child: _ModeChip(
              selected: isAuto,
              label: 'Tự động',
              icon: Icons.auto_awesome_rounded,
              onTap: () => onChanged(true),
            ),
          ),
        ],
      ),
    );
  }
}

class _ModeChip extends StatelessWidget {
  const _ModeChip({
    required this.selected,
    required this.label,
    required this.icon,
    required this.onTap,
  });

  final bool selected;
  final String label;
  final IconData icon;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return AnimatedContainer(
      duration: const Duration(milliseconds: 220),
      curve: Curves.easeOutCubic,
      decoration: BoxDecoration(
        color: selected ? AppColors.sage : Colors.transparent,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 14),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(
                  icon,
                  size: 18,
                  color: selected ? Colors.white : AppColors.inkSoft,
                ),
                const SizedBox(width: 8),
                Flexible(
                  child: Text(
                    label,
                    style: TextStyle(
                      fontWeight: FontWeight.w600,
                      color: selected ? Colors.white : AppColors.inkSoft,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class DevicePanel extends StatelessWidget {
  const DevicePanel({super.key, required this.v, required this.onToggle});
  final HomeVitals v;
  final void Function(String, bool) onToggle;
  @override
  Widget build(BuildContext context) {
    final auto = v.mode == 'AUTO';
    return LayoutBuilder(
      builder: (context, c) {
        final cols = c.maxWidth < 280 ? 1 : 2;
        Widget tile(
          String key,
          String title,
          IconData icon,
          bool active,
          Color accent,
        ) {
          final door = key == 'door_livingroom1';
          final enabled = !auto || door;
          final state = door
              ? (active ? 'Đang mở' : 'Đã đóng')
              : (active ? 'Đang bật' : 'Đang tắt');
          return SizedBox(
            width: (c.maxWidth - 12 * (cols - 1)) / cols,
            child: Material(
              color: active
                  ? accent.withValues(alpha: .13)
                  : Theme.of(context).colorScheme.surface,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(20),
                side: BorderSide(
                  color: accent.withValues(alpha: active ? 0.55 : 0.16),
                ),
              ),
              clipBehavior: Clip.antiAlias,
              child: InkWell(
                onTap: enabled ? () => onToggle(key, !active) : null,
                child: Padding(
                  padding: const EdgeInsets.all(14),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          CircleAvatar(
                            radius: 18,
                            backgroundColor: accent.withValues(alpha: .13),
                            child: Icon(icon, color: accent, size: 21),
                          ),
                          if (enabled)
                            Icon(
                              active
                                  ? Icons.toggle_on_rounded
                                  : Icons.toggle_off_outlined,
                              size: 36,
                              color: active ? accent : AppColors.inkSoft,
                            )
                          else
                            const Icon(
                              Icons.auto_awesome_outlined,
                              size: 18,
                              color: AppColors.inkSoft,
                            ),
                        ],
                      ),
                      const SizedBox(height: 14),
                      Text(
                        title,
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                      Text(
                        state,
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: active ? accent : AppColors.inkSoft,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          );
        }

        return Wrap(
          spacing: 12,
          runSpacing: 12,
          children: [
            tile(
              v.lightKey,
              'Đèn',
              v.lightOn
                  ? Icons.lightbulb_rounded
                  : Icons.lightbulb_outline_rounded,
              v.lightOn,
              const Color(0xffa76605),
            ),
            if (v.hasFan)
              tile(
                v.fanKey,
                'Quạt',
                Icons.air_rounded,
                v.fanOn,
                const Color(0xff02796f),
              ),
            tile(
              'door_livingroom1',
              'Cửa',
              v.doorOpen
                  ? Icons.door_front_door_outlined
                  : Icons.meeting_room_outlined,
              v.doorOpen,
              const Color(0xff7455a2),
            ),
          ],
        );
      },
    );
  }
}

class _RulesEditor extends StatefulWidget {
  const _RulesEditor({super.key, required this.mqtt});
  final HomeMqtt mqtt;
  @override
  State<_RulesEditor> createState() => _RulesEditorState();
}

class _RulesEditorState extends State<_RulesEditor> {
  final changes = <String, num>{};
  @override
  Widget build(BuildContext context) {
    final v = widget.mqtt.vitals;
    final r = v.rules;
    num val(String k) => changes[k] ?? (r[k] as num?) ?? 0;
    void change(String key, num value) => setState(() {
      if (r[key] == value) {
        changes.remove(key);
      } else {
        changes[key] = value;
      }
    });
    Widget toggle(String k, String name) {
      if (!r.containsKey(k)) return const SizedBox.shrink();
      return SwitchListTile.adaptive(
        contentPadding: EdgeInsets.zero,
        title: Text(name),
        value: val(k) == 1,
        onChanged: (on) => change(k, on ? 1 : 0),
      );
    }

    Widget slider(
      String k,
      String name,
      String unit,
      double min,
      double max, {
      int steps = 1,
    }) {
      if (!r.containsKey(k)) return const SizedBox.shrink();
      final x = val(k).toDouble();
      return Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('$name · ${x.toStringAsFixed(x == x.round() ? 0 : 1)} $unit'),
          Slider(
            min: min,
            max: max,
            divisions: ((max - min) * steps).round(),
            value: x.clamp(min, max),
            onChanged: (n) => change(
              k,
              steps == 1 ? n.round() : double.parse(n.toStringAsFixed(1)),
            ),
          ),
        ],
      );
    }

    String? invalid;
    if (v.hasFan &&
        r.containsKey('tempFanOn') &&
        val('tempFanOff') >= val('tempFanOn')) {
      invalid = 'Nhiệt độ tắt quạt phải thấp hơn nhiệt độ bật.';
    }
    if (v.hasWater && val('soilDryOn') >= val('soilWetOff')) {
      invalid = 'Ngưỡng đất khô phải thấp hơn ngưỡng đủ ẩm.';
    }
    if (v.hasWater && val('waterOkCm') >= val('waterEmptyCm')) {
      invalid = 'Khoảng cách đầy phải nhỏ hơn khoảng cách cạn.';
    }
    return SoftPanel(
      padding: const EdgeInsets.symmetric(horizontal: 16),
      child: ExpansionTile(
        tilePadding: EdgeInsets.zero,
        shape: const Border(),
        collapsedShape: const Border(),
        leading: const Icon(Icons.tune_rounded),
        title: const Text('Cài đặt tự động'),
        children: [
          toggle('darkLightOn', 'Bật đèn khi trời tối'),
          if (v.hasFan) ...[
            slider('tempFanOn', 'Bật quạt từ', '°C', 0, 60, steps: 2),
            slider(
              'tempFanOff',
              'Tắt quạt khi xuống đến',
              '°C',
              0,
              60,
              steps: 2,
            ),
          ],
          if (v.hasWater) ...[
            const Divider(),
            slider('soilDryOn', 'Đất khô từ ngưỡng này trở xuống', '%', 0, 90),
            slider('soilWetOff', 'Đất đủ ẩm từ', '%', 1, 100),
            slider(
              'waterEmptyCm',
              'Khoảng cách khi cạn',
              'cm',
              1,
              400,
              steps: 2,
            ),
            slider(
              'waterOkCm',
              'Khoảng cách khi đủ nước',
              'cm',
              0,
              399,
              steps: 2,
            ),
            toggle('buzzerOnEmpty', 'Báo còi khi bể cạn'),
          ],
          const Divider(),
          if (r.containsKey("gasScaleMax"))
            slider('gasThreshold', 'Ngưỡng cảm biến gas', 'mức', 0, 1023),
          toggle('gasOpenDoor', 'Mở cửa khi có cảnh báo gas'),
          if (v.hasFan) toggle('gasFanOn', 'Bật quạt khi có cảnh báo gas'),
          slider('doorHoldSec', 'Thời gian giữ cửa', 'giây', 1, 60),
          toggle('buzzerOnGas', 'Báo còi khi có gas'),
          if (invalid != null)
            Text(invalid, style: const TextStyle(color: AppColors.danger)),
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 12),
            child: FilledButton.icon(
              onPressed: changes.isEmpty || invalid != null
                  ? null
                  : () {
                      widget.mqtt.saveRules(changes);
                      setState(changes.clear);
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(
                          content: Text('Đã gửi cài đặt đến thiết bị'),
                        ),
                      );
                    },
              icon: const Icon(Icons.check),
              label: const Text('Lưu cài đặt'),
            ),
          ),
        ],
      ),
    );
  }
}
