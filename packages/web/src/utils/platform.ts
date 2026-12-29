import { Capacitor } from "@capacitor/core";

export const firebaseEnabled =
  (import.meta.env.VITE_FIREBASE_ENABLED ?? "true") === "true";

export const isNativePlatform = (): boolean => {
  return Capacitor.isNativePlatform();
};

export const isIosPlatform = (): boolean => {
  return Capacitor.getPlatform() === "ios";
};

export const googleLoginEnabled = Boolean(
  import.meta.env.VITE_GOOGLE_CLIENT_ID?.trim() &&
    (!isIosPlatform() || import.meta.env.VITE_GOOGLE_IOS_CLIENT_ID?.trim())
);

export const appleLoginEnabled = isNativePlatform()
  ? isIosPlatform() && Boolean(import.meta.env.VITE_APPLE_CLIENT_ID?.trim())
  : Boolean(
      import.meta.env.VITE_APPLE_WEB_CLIENT_ID?.trim() &&
        import.meta.env.VITE_APPLE_REDIRECT_URI?.trim()
    );

export const frontendUrl = new URL(
  import.meta.env.VITE_FRONTEND_URL || window.location.href
);
