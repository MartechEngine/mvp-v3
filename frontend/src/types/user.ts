import { z } from 'zod';

export const profileUpdateSchema = z.object({
  full_name: z.string().min(2, { message: "Full name must be at least 2 characters." }),
});

export const passwordChangeSchema = z.object({
  current_password: z.string().min(1, { message: "Current password is required." }),
  new_password: z.string()
    .min(8, { message: "New password must be at least 8 characters." })
    .regex(/[A-Z]/, { message: "Must contain an uppercase letter." })
    .regex(/[a-z]/, { message: "Must contain a lowercase letter." })
    .regex(/\d/, { message: "Must contain a number." })
    .regex(/[!@#$%^&*(),.?":{}|<>]/, { message: "Must contain a special character." }),
  confirm_password: z.string().min(1, { message: "Please confirm your new password." }),
}).refine(data => data.current_password !== data.new_password, {
  message: "New password must be different from the current one.",
  path: ["new_password"],
}).refine(data => data.new_password === data.confirm_password, {
  message: "Passwords do not match.",
  path: ["confirm_password"],
});

export type ProfileUpdatePayload = z.infer<typeof profileUpdateSchema>;
export type PasswordChangePayload = z.infer<typeof passwordChangeSchema>;
