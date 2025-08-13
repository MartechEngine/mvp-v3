import Cookies from 'js-cookie';

export interface AuthTokens {
  access: string;
  refresh: string;
}

const ACCESS_TOKEN_KEY = 'martech_access_token';
const REFRESH_TOKEN_KEY = 'martech_refresh_token';

/**
 * Retrieves the auth tokens from cookies.
 * @returns The auth tokens if they exist, otherwise null.
 */
export const getAuthTokens = (): AuthTokens | null => {
  const accessToken = Cookies.get(ACCESS_TOKEN_KEY);
  const refreshToken = Cookies.get(REFRESH_TOKEN_KEY);

  if (accessToken && refreshToken) {
    return { access: accessToken, refresh: refreshToken };
  }

  return null;
};

/**
 * Stores the auth tokens in cookies.
 * @param tokens - The auth tokens to store.
 */
export const setAuthTokens = (tokens: AuthTokens): void => {
  // Set the access token, secure in production
  Cookies.set(ACCESS_TOKEN_KEY, tokens.access, {
    expires: 1, // Expires in 1 day
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'Lax',
  });

  // Set the refresh token with a longer expiry
  Cookies.set(REFRESH_TOKEN_KEY, tokens.refresh, {
    expires: 7, // Expires in 7 days
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'Lax',
  });
};

/**
 * Clears all auth tokens from cookies.
 */
export const clearAuthTokens = (): void => {
  Cookies.remove(ACCESS_TOKEN_KEY);
  Cookies.remove(REFRESH_TOKEN_KEY);
};
