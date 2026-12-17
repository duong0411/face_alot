import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../core/alerts/gas_alert.dart';
import '../../core/config.dart';
import '../../core/mqtt/home_mqtt.dart';
import '../../core/providers/auth_provider.dart';
import '../../core/theme/app_theme.dart';
import '../../core/widgets/home_atmosphere.dart';

class SmartControlScreen extends StatefulWidget {
  const SmartControlScreen({super.key});

  @override
  State<SmartControlScreen> createState() => _SmartControlScreenState();
}

class _SmartControlScreenState extends State<SmartControlScreen> {
  final _mqtt = HomeMqtt();
  late final TextEditingController _chipCtrl;
  String _status = 'Đang kết nối nhà...';
  bool _online = false;
  bool _connecting = false;
  bool _gasDialogShown = false;

  @override
  void initState() {
    super.initState();
    _chipCtrl = TextEditingController(text: AppConfig.chipId);
    GasAlert.instance.requestPermission();
    _boot();
  }

  Future<void> _boot() async {
    setState(() {
      _connecting = true;
      _status = 'Đang kết nối nhà ${AppConfig.chipId}...';
      _online = false;
    });
    try {
      await _mqtt.connect();
      _mqtt.addListener(_syncFromMqtt);
      if (!mounted) return;
      setState(() {
        _status = 'Đã kết nối · ${AppConfig.chipId}';
        _online = true;
        _connecting = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _status = 'Mất kết nối — kiểm tra mạng / Chip ID';
        _online = false;
        _connecting = false;
      });
    }
  }

  Future<void> _connectHouse() async {
    final id = _chipCtrl.text.trim();
    if (id.isEmpty || RegExp(r'[+#/]').hasMatch(id)) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Nhập Chip ID trước khi kết nối')),
      );
      return;
    }
    setState(() {
      _connecting = true;
      _status = 'Đang kết nối nhà $id...';
      _online = false;
    });
    final auth = context.read<AuthProvider>();
    try {
      final ok = await auth.saveChipId(id);
      if (!ok) {
        throw Exception(auth.errorMessage ?? 'Không lưu Chip ID');
      }
      _mqtt.removeListener(_syncFromMqtt);
      await _mqtt.reconnect();
      _mqtt.addListener(_syncFromMqtt);
      if (!mounted) return;
      setState(() {
        _status = 'Đã kết nối · ${AppConfig.chipId}';
        _online = true;
        _connecting = false;
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Đã nối nhà Chip ID ${AppConfig.chipId}')),
      );
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _status = 'Kết nối thất bại — kiểm tra mạng / Chip ID';
        _online = false;
        _connecting = false;
      });
    }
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
          'Phát hiện khí gas tại nhà ${AppConfig.chipId}. '
          'Kiểm tra thông báo trên thiết bị.',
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
    _chipCtrl.dispose();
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
                  Padding(
                    padding: const EdgeInsets.fromLTRB(8, 4, 16, 0),
                    child: Row(
                      children: [
                        IconButton(
                          onPressed: () => Navigator.pop(context),
                          icon: const Icon(Icons.arrow_back_rounded),
                        ),
                        Expanded(
                          child: Text(
                            'Điều khiển nhà',
                            style: Theme.of(context).textTheme.titleLarge,
                          ),
                        ),
                        StatusDot(
                          ok: _online && _mqtt.ready,
                          label: _mqtt.ready ? 'Trực tuyến' : 'Chờ kết nối',
                        ),
                      ],
                    ),
                  ),
                  Expanded(
                    child: ListView(
                      padding: const EdgeInsets.fromLTRB(20, 12, 20, 28),
                      physics: const BouncingScrollPhysics(),
                      children: [
                        _HouseChipConnect(
                          controller: _chipCtrl,
                          connecting: _connecting,
                          onConnect: _connectHouse,
                        ),
                        const SizedBox(height: 16),
                        if (!_mqtt.ready || _connecting)
                          SoftPanel(
                            padding: const EdgeInsets.all(20),
                            child: Row(
                              children: [
                                const Icon(Icons.sensors_outlined),
                                const SizedBox(width: 14),
                                Expanded(
                                  child: Text(
                                    _connecting
                                        ? 'Đang kết nối…'
                                        : _mqtt.connected
                                        ? 'Đang chờ dữ liệu từ thiết bị. Kiểm tra nguồn và Chip ID nếu chưa có phản hồi.'
                                        : _status,
                                  ),
                                ),
                              ],
                            ),
                          )
                        else ...[
                          if (v.gasAlert)
                            const _AlertBanner(text: 'Cảnh báo khí gas'),
                          const SizedBox(height: 10),
                          _ModeSwitch(isAuto: isAuto, onChanged: _mqtt.setMode),
                          Padding(
                            padding: const EdgeInsets.symmetric(vertical: 12),
                            child: Text(
                              isAuto
                                  ? 'Để bật tắt trực tiếp, chọn Thủ công.'
                                  : 'Trạng thái được cập nhật từ thiết bị.',
                              style: Theme.of(context).textTheme.bodySmall,
                            ),
                          ),
                          DevicePanel(v: v, onToggle: _mqtt.toggle),
                          const SizedBox(height: 22),
                          Text(
                            'Môi trường',
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                          const SizedBox(height: 10),
                          _VitalsStrip(v: v),
                          if (v.hasPump) ...[
                            const SizedBox(height: 10),
                            _ExtraVitals(v: v),
                          ],
                          const SizedBox(height: 16),
                          if (v.rules.isEmpty)
                            OutlinedButton.icon(
                              onPressed: _mqtt.requestRules,
                              icon: const Icon(Icons.sync),
                              label: const Text('Đọc cấu hình tự động'),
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

class _HouseChipConnect extends StatelessWidget {
  const _HouseChipConnect({
    required this.controller,
    required this.connecting,
    required this.onConnect,
  });

  final TextEditingController controller;
  final bool connecting;
  final VoidCallback onConnect;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('Kết nối nhà', style: Theme.of(context).textTheme.titleMedium),
        const SizedBox(height: 6),
        Text(
          'Nhập Chip ID của bộ điều khiển trong nhà.',
          style: Theme.of(
            context,
          ).textTheme.bodySmall?.copyWith(color: AppColors.inkSoft),
        ),
        const SizedBox(height: 10),
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: TextField(
                controller: controller,
                enabled: !connecting,
                textInputAction: TextInputAction.done,
                onSubmitted: (_) => onConnect(),
                decoration: const InputDecoration(
                  labelText: 'Chip ID',
                  hintText: 'Nhập Chip ID',
                ),
              ),
            ),
            const SizedBox(width: 10),
            FilledButton(
              onPressed: connecting ? null : onConnect,
              style: FilledButton.styleFrom(
                minimumSize: const Size(0, 56),
                padding: const EdgeInsets.symmetric(horizontal: 16),
              ),
              child: connecting
                  ? const SizedBox(
                      width: 18,
                      height: 18,
                      child: CircularProgressIndicator(
                        strokeWidth: 2,
                        color: Colors.white,
                      ),
                    )
                  : const Text('Kết nối'),
            ),
          ],
        ),
      ],
    );
  }
}

class _VitalsStrip extends StatelessWidget {
  const _VitalsStrip({required this.v});
  final HomeVitals v;

  @override
  Widget build(BuildContext context) {
    return SoftPanel(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 14),
      child: Row(
        children: [
          _Metric(
            icon: Icons.thermostat_rounded,
            label: 'Nhiệt độ',
            value: '${v.temp.toStringAsFixed(1)}°',
          ),
          _Metric(
            icon: Icons.water_drop_outlined,
            label: 'Độ ẩm KK',
            value: '${v.humi.toStringAsFixed(0)}%',
          ),
          _Metric(
            icon: Icons.air_rounded,
            label: 'Gas',
            value: v.gasAlert ? 'Cảnh báo' : 'OK',
            warn: v.gasAlert,
          ),
          _Metric(
            icon: Icons.wb_twilight_rounded,
            label: 'Ánh sáng',
            value: v.dark ? 'Tối' : 'Sáng',
          ),
        ],
      ),
    );
  }
}

class _ExtraVitals extends StatelessWidget {
  const _ExtraVitals({required this.v});
  final HomeVitals v;

  @override
  Widget build(BuildContext context) {
    return SoftPanel(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 14),
      child: Row(
        children: [
          _Metric(
            icon: Icons.grass_rounded,
            label: 'Độ ẩm đất',
            value:
                '${v.soil.clamp(0, 100)}%'
                '${v.soilDry ? ' · khô' : ''}',
            warn: v.soilDry,
          ),
          _Metric(
            icon: Icons.water_rounded,
            label: 'Khoảng cách',
            value: v.waterCm <= 0 ? '—' : '${v.waterCm.toStringAsFixed(1)} cm',
            warn: v.waterEmpty,
          ),
          _Metric(
            icon: Icons.umbrella_rounded,
            label: 'Mưa',
            value: v.raining ? 'Có' : 'Không',
          ),
          _Metric(
            icon: Icons.water_damage_outlined,
            label: 'Bể nước',
            value: v.waterCm <= 0
                ? '—'
                : v.waterEmpty
                ? 'Cạn'
                : 'Đủ',
            warn: v.waterEmpty,
          ),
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
    final color = warn ? AppColors.danger : AppColors.ink;
    return Expanded(
      child: Column(
        children: [
          Icon(icon, size: 20, color: color.withValues(alpha: 0.7)),
          const SizedBox(height: 6),
          Text(
            value,
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
              color: color,
              fontWeight: FontWeight.w700,
            ),
          ),
          Text(
            label,
            style: Theme.of(
              context,
            ).textTheme.bodySmall?.copyWith(color: AppColors.inkSoft),
          ),
        ],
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
                Text(
                  label,
                  style: TextStyle(
                    fontWeight: FontWeight.w700,
                    color: selected ? Colors.white : AppColors.inkSoft,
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
        final cols = c.maxWidth > 760
            ? 4
            : c.maxWidth < 280
            ? 1
            : 2;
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
                        door ? '$state · ${v.door}°' : state,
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
              'led1',
              'Đèn',
              Icons.lightbulb_outline_rounded,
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
            if (v.hasPump)
              tile(
                'pump',
                'Bơm nước',
                Icons.water_drop_outlined,
                v.pumpOn,
                const Color(0xff246db3),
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
    if (v.hasPump && val('soilDryOn') >= val('soilWetOff')) {
      invalid = 'Ngưỡng đất khô phải thấp hơn ngưỡng đủ ẩm.';
    }
    if (v.hasPump && val('waterOkCm') >= val('waterEmptyCm')) {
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
          if (v.hasPump) ...[
            const Divider(),
            toggle('autoPumpSoil', 'Bơm khi đất khô'),
            slider('soilDryOn', 'Đất khô từ ngưỡng này trở xuống', '%', 0, 90),
            slider('soilWetOff', 'Đất đủ ẩm từ', '%', 1, 100),
            toggle('autoPumpEmpty', 'Bơm khi bể cạn'),
            slider('waterEmptyCm', 'Khoảng cách khi cạn', 'cm', 1, 400),
            slider('waterOkCm', 'Khoảng cách khi đủ nước', 'cm', 0, 399),
            toggle('stopPumpRain', 'Dừng bơm khi mưa'),
            toggle('buzzerOnEmpty', 'Báo còi khi bể cạn'),
          ],
          const Divider(),
          if (!v.hasPump)
            slider('gasThreshold', 'Ngưỡng cảm biến gas', 'ADC', 0, 1023),
          toggle('gasOpenDoor', 'Mở cửa khi có cảnh báo gas'),
          slider('doorHoldSec', 'Thời gian giữ cửa', 'giây', 1, 60),
          if (v.hasFan) toggle('gasFanOn', 'Bật quạt khi có cảnh báo gas'),
          if (v.hasPump) toggle('gasPumpOn', 'Bật bơm khi có cảnh báo gas'),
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
                          content: Text('Đã gửi cấu hình đến thiết bị'),
                        ),
                      );
                    },
              icon: const Icon(Icons.check),
              label: const Text('Lưu cấu hình'),
            ),
          ),
        ],
      ),
    );
  }
}
