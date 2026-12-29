import { SocialLogin } from "@capgo/capacitor-social-login";
import { appleLoginEnabled, googleLoginEnabled } from "@/utils/platform";

export async function initializeNativeSocialLogin(): Promise<void> {
  if (!googleLoginEnabled && !appleLoginEnabled) return;

  await SocialLogin.initialize({
    google: googleLoginEnabled
      ? {
          iOSClientId: import.meta.env.VITE_GOOGLE_IOS_CLIENT_ID,
          webClientId: import.meta.env.VITE_GOOGLE_CLIENT_ID,
          mode: "online",
        }
      : undefined,
    apple: appleLoginEnabled ? {} : undefined,
  });
}

export async function nativeGoogleSignIn(): Promise<string> {
  const { result } = await SocialLogin.login({
    provider: "google",
    options: {},
  });
  if (result.responseType !== "online") {
    throw new Error("Expected online login response");
  }
  if (!result.idToken) {
    throw new Error("No ID token received from native Google Sign-In");
  }
  return result.idToken;
}
