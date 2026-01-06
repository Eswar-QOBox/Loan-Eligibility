# Firebase Configuration Steps

Since you've completed the Firebase Console setup, follow these steps to add the configuration files:

## Step 1: Download Configuration Files

### For Android:
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select your project
3. Click the gear icon ⚙️ → Project Settings
4. Scroll down to "Your apps" section
5. Click on your Android app (or add one if you haven't)
6. Download `google-services.json`
7. Place it in: `android/app/google-services.json`

### For iOS (if needed):
1. In Firebase Console → Project Settings
2. Click on your iOS app (or add one if you haven't)
3. Download `GoogleService-Info.plist`
4. Place it in: `ios/Runner/GoogleService-Info.plist`
5. Open `ios/Runner.xcworkspace` in Xcode
6. Drag the file into the Runner folder in Xcode

### For Web (if needed):
1. In Firebase Console → Project Settings
2. Click on your Web app (or add one if you haven't)
3. Copy the Firebase configuration object
4. Update `web/index.html` with the Firebase SDK script

## Step 2: Verify Gradle Configuration

The Gradle files have been updated. Make sure:
- ✅ `android/settings.gradle.kts` includes Google Services plugin
- ✅ `android/build.gradle.kts` includes Google Services classpath
- ✅ `android/app/build.gradle.kts` applies Google Services plugin

## Step 3: Install Dependencies

Run:
```bash
cd e:\Interview\Flutter_app\interview
flutter pub get
```

## Step 4: Clean and Rebuild

```bash
flutter clean
flutter pub get
flutter run
```

## Step 5: Test Authentication

1. Run the app
2. Try signing up with a new email
3. Check Firebase Console → Authentication to see the new user
4. Try signing in
5. Test logout functionality

## Troubleshooting

### Error: "google-services.json is missing"
- Make sure the file is in `android/app/google-services.json` (not `android/google-services.json`)
- File name must be exactly `google-services.json` (case-sensitive)

### Error: "Plugin with id 'com.google.gms.google-services' not found"
- Run `flutter clean` and `flutter pub get`
- Make sure all Gradle files are updated correctly

### Build fails
- Check that your Android app package name in Firebase matches `com.example.interview`
- Verify `google-services.json` has the correct package name

## Next Steps

Once configuration is complete:
1. ✅ Test sign up functionality
2. ✅ Test sign in functionality  
3. ✅ Test password reset
4. ✅ Verify users appear in Firebase Console

