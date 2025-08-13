import { LoginPayload, RegisterPayload, TokenResponse, User } from '@/types/auth';
import { ProfileUpdatePayload, PasswordChangePayload } from '@/types/user';
import { AuthService as LibAuthService } from '@/lib/services/auth.service';


export class AuthService {
  /**
   * Registers a new user.
   */
  static async register(payload: RegisterPayload): Promise<User> {
    return LibAuthService.register(payload);
  }

  /**
   * Logs a user in and returns tokens and user data.
   */
  static async login(payload: LoginPayload): Promise<{ token: TokenResponse; user: User }> {
    return LibAuthService.login(payload);
  }

  /**
   * Fetches the current user's profile.
   */
  static async getCurrentUser(): Promise<User> {
    return LibAuthService.getCurrentUser();
  }

  /**
   * Logs the user out.
   */
  static async logout(): Promise<void> {
    return LibAuthService.logout();
  }

  /**
   * Updates the current user's profile.
   */
  static async updateProfile(payload: ProfileUpdatePayload): Promise<User> {
    return LibAuthService.updateProfile(payload);
  }

  /**
   * Changes the current user's password.
   */
  static async changePassword(payload: PasswordChangePayload): Promise<void> {
    return LibAuthService.changePassword(payload);
  }
}
