// Values are read from Vite env vars at build time; see .env.example.
const env = import.meta.env;

export const API_URL = env.VITE_API_URL;

export const COGNITO_CONFIG = {
    region: env.VITE_AWS_REGION,
    userPoolId: env.VITE_COGNITO_USER_POOL_ID,
    clientId: env.VITE_COGNITO_CLIENT_ID,
    hostedUiUrl: env.VITE_COGNITO_HOSTED_UI_URL,
    redirectUri: `${window.location.origin}/callback`,
    logoutUri: window.location.origin,
    responseType: "code",
    scopes: ["openid", "email", "profile"],
};

export const AUTH_CONFIG = {
    headerPrefix: "Bearer",
    tokenStorageKey: "idToken",
};
