import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:face_alot/features/auth/login_screen.dart';
import 'package:face_alot/main.dart';

void main() {
  testWidgets('app boots', (tester) async {
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(const FaceAlotApp());
    expect(find.byType(FaceAlotApp), findsOneWidget);
    for (var i = 0; i < 10; i++) {
      await tester.pump(const Duration(seconds: 1));
    }
    expect(find.byType(LoginScreen), findsOneWidget);
  });
}
