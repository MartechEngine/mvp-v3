import { useMutation, useQueryClient } from '@tanstack/react-query';
import { toast } from 'react-hot-toast';

import { AuthService } from '@/lib/services/auth.service';
import { User } from '@/types/auth';
import { ProfileUpdatePayload, PasswordChangePayload } from '@/types/user';
import { authKeys } from './useAuth'; // Import keys from our auth hook

export const useUpdateProfile = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload: ProfileUpdatePayload) => AuthService.updateProfile(payload),
    // Optimistically update the user's name for a smooth UX
    onMutate: async (newProfileData) => {
      await queryClient.cancelQueries({ queryKey: authKeys.currentUser() });
      const previousUserData = queryClient.getQueryData<User>(authKeys.currentUser());
      if (previousUserData) {
        queryClient.setQueryData<User>(authKeys.currentUser(), { ...previousUserData, ...newProfileData });
      }
      return { previousUserData };
    },
    onError: (err, variables, context) => {
      // If the mutation fails, roll back to the previous data
      if (context?.previousUserData) {
        queryClient.setQueryData(authKeys.currentUser(), context.previousUserData);
      }
      toast.error(err instanceof Error ? err.message : 'Failed to update profile.');
    },
    onSettled: () => {
      // Always refetch the user data to ensure consistency
      queryClient.invalidateQueries({ queryKey: authKeys.currentUser() });
    },
    onSuccess: () => {
      toast.success("Profile updated successfully!");
    },
  });
};

export const useChangePassword = () => {
  return useMutation({
    mutationFn: (payload: PasswordChangePayload) => AuthService.changePassword(payload),
    onSuccess: () => {
      toast.success("Password changed successfully!");
    },
    onError: (error: Error) => {
      toast.error(error.message);
    },
  });
};
