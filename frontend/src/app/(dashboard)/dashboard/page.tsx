"use client";

import { useProjects } from '@/hooks/useProjects';
import { ProjectList, ProjectListSkeleton } from '@/components/features/projects/ProjectList';
import { CreateProjectModal } from '@/components/features/projects/CreateProjectModal';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { AlertCircle } from 'lucide-react';

export default function DashboardRootPage() {
  const { data: projects, isLoading, isError, error } = useProjects();

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Projects</h1>
          <p className="text-muted-foreground">
            Select a project to continue or create a new one to get started.
          </p>
        </div>
        <CreateProjectModal />
      </div>

      {isLoading && <ProjectListSkeleton />}
      
      {isError && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Failed to load projects</AlertTitle>
          <AlertDescription>
            {error?.message || "An unexpected error occurred. Please try refreshing the page."}
          </AlertDescription>
        </Alert>
      )}

      {projects && <ProjectList projects={projects.data} />}
    </div>
  );
}
