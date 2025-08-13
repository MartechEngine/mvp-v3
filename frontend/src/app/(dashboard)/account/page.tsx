"use client";

import { useCurrentUser } from '@/hooks/useAuth';
import { useUpdateProfile, useChangePassword } from '@/hooks/useProfile';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useEffect } from 'react';
import { Loader2 } from 'lucide-react';

import { profileUpdateSchema, ProfileUpdatePayload, passwordChangeSchema, PasswordChangePayload } from '@/types/user';
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from '@/components/ui/form';
import { Skeleton } from '@/components/ui/skeleton';
import { User } from '@/types/auth';

export default function AccountSettingsPage() {
  const { data: user, isLoading: isUserLoading } = useCurrentUser();

  if (isUserLoading) {
    return <AccountPageSkeleton />;
  }

  return (
    <div className="space-y-8 max-w-4xl mx-auto">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Account Settings</h1>
        <p className="text-muted-foreground">Manage your profile, password, and preferences.</p>
      </div>
      
      <div className="grid gap-8 md:grid-cols-2">
        <ProfileUpdateForm user={user} />
        <PasswordChangeForm />
      </div>
    </div>
  );
}

function ProfileUpdateForm({ user }: { user: User | undefined }) {
  const { mutate: updateProfile, isPending: isLoading } = useUpdateProfile();
  
  const form = useForm<ProfileUpdatePayload>({
    resolver: zodResolver(profileUpdateSchema),
    defaultValues: { full_name: user?.full_name || '' },
  });

  useEffect(() => {
    if (user) {
      form.reset({ full_name: user.full_name });
    }
  }, [user, form]);

  const onSubmit = (data: ProfileUpdatePayload) => updateProfile(data);
  
  return (
    <Card>
      <CardHeader><CardTitle>Profile</CardTitle><CardDescription>Update your personal details.</CardDescription></CardHeader>
      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)}>
          <CardContent className="space-y-4">
            <FormItem><FormLabel>Email</FormLabel><Input disabled value={user?.email || ''} /></FormItem>
            <FormField control={form.control} name="full_name" render={({ field }) => (
              <FormItem><FormLabel>Full Name</FormLabel><FormControl><Input {...field} /></FormControl><FormMessage /></FormItem>
            )}/>
          </CardContent>
          <CardFooter>
            <Button type="submit" disabled={isLoading}>{isLoading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}Save Changes</Button>
          </CardFooter>
        </form>
      </Form>
    </Card>
  );
}

function PasswordChangeForm() {
  const { mutate: changePassword, isPending: isLoading } = useChangePassword();
  
  const form = useForm<PasswordChangePayload>({
    resolver: zodResolver(passwordChangeSchema),
    defaultValues: { current_password: '', new_password: '', confirm_password: '' },
  });

  const onSubmit = (data: PasswordChangePayload) => {
    changePassword(data, { onSuccess: () => form.reset() });
  };
  
  return (
    <Card>
      <CardHeader><CardTitle>Change Password</CardTitle><CardDescription>Choose a strong new password.</CardDescription></CardHeader>
      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)}>
          <CardContent className="space-y-4">
            <FormField control={form.control} name="current_password" render={({ field }) => (
              <FormItem><FormLabel>Current Password</FormLabel><FormControl><Input type="password" {...field} /></FormControl><FormMessage /></FormItem>
            )}/>
            <FormField control={form.control} name="new_password" render={({ field }) => (
              <FormItem><FormLabel>New Password</FormLabel><FormControl><Input type="password" {...field} /></FormControl><FormMessage /></FormItem>
            )}/>
            <FormField control={form.control} name="confirm_password" render={({ field }) => (
              <FormItem><FormLabel>Confirm Password</FormLabel><FormControl><Input type="password" {...field} /></FormControl><FormMessage /></FormItem>
            )}/>
          </CardContent>
          <CardFooter>
            <Button type="submit" disabled={isLoading}>{isLoading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}Update Password</Button>
          </CardFooter>
        </form>
      </Form>
    </Card>
  );
}

const AccountPageSkeleton = () => (
  <div className="space-y-8 max-w-4xl mx-auto">
    <div><Skeleton className="h-10 w-64" /><Skeleton className="h-4 w-96 mt-2" /></div>
    <div className="grid gap-8 md:grid-cols-2"><Skeleton className="h-72 rounded-lg" /><Skeleton className="h-72 rounded-lg" /></div>
  </div>
);
