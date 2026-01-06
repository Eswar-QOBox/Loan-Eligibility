# Firebase Setup Guide

This app uses Firebase Authentication for user login and registration. Follow these steps to set up Firebase:

## Prerequisites

1. Create a Firebase project at [Firebase Console](https://console.firebase.google.com/)
2. Enable Email/Password authentication in Firebase Console

## Setup Steps

### 1. Install Dependencies

Run the following command to install Firebase packages:

```bash
flutter pub get
```

### 2. Android Setup

1. In Firebase Console, go to Project Settings
2. Add an Android app (if not already added)
3. Download `google-services.json`
4. Place it in `android/app/` directory
5. Update `android/build.gradle` (project level):
   ```gradle
   dependencies {
       classpath 'com.google.gms:google-services:4.4.0'
   }
   ```
6. Update `android/app/build.gradle` (app level):
   ```gradle
   apply plugin: 'com.google.gms.google-services'
   ```

### 3. iOS Setup

1. In Firebase Console, go to Project Settings
2. Add an iOS app (if not already added)
3. Download `GoogleService-Info.plist`
4. Place it in `ios/Runner/` directory
5. Open `ios/Runner.xcworkspace` in Xcode
6. Drag `GoogleService-Info.plist` into the Runner folder in Xcode

### 4. Web Setup (Optional)

1. In Firebase Console, go to Project Settings
2. Add a Web app (if not already added)
3. Copy the Firebase configuration
4. Update `web/index.html` with the Firebase config script

### 5. Enable Authentication

1. Go to Firebase Console → Authentication
2. Click "Get Started"
3. Enable "Email/Password" sign-in method
4. Save changes

## Features

- ✅ Email/Password Sign In
- ✅ Email/Password Sign Up
- ✅ Password Reset
- ✅ Persistent Authentication (users stay logged in)
- ✅ Automatic navigation based on auth state
- ✅ Error handling with user-friendly messages

## Testing

1. Run the app: `flutter run`
2. Try signing up with a new email
3. Try signing in with existing credentials
4. Test password reset functionality
5. Test logout functionality

## Troubleshooting

### Firebase not initialized error
- Make sure you've added the configuration files (`google-services.json` for Android, `GoogleService-Info.plist` for iOS)
- Run `flutter clean` and `flutter pub get`
- Restart the app

### Authentication not working
- Verify Email/Password is enabled in Firebase Console
- Check that your Firebase project is properly configured
- Ensure internet connection is available

### Build errors
- Make sure all Firebase dependencies are installed: `flutter pub get`
- For Android: Ensure `google-services.json` is in the correct location
- For iOS: Ensure `GoogleService-Info.plist` is properly added to Xcode project

