'use client';

import React, { useEffect } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { useProject } from '@/hooks/useProjects';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { AlertCircle, ExternalLink } from 'lucide-react';

export default function ProjectDashboardPage() {
  const params = useParams();
  const id = (params?.id as string) ?? null;

  const { data: project, isLoading, isError, error } = useProject(id);

  if (!id) {
    return (
      <Alert>
        <AlertCircle className="h-4 w-4" />
        <AlertTitle>Invalid URL</AlertTitle>
        <AlertDescription>Project id is missing from the URL.</AlertDescription>
      </Alert>
    );
  }

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="h-8 w-1/3 bg-muted rounded" />
        <div className="glass-card border-white/10 rounded-lg p-6 space-y-4">
          <div className="h-6 w-1/2 bg-muted rounded" />
          <div className="h-4 w-1/3 bg-muted rounded" />
          <div className="h-32 bg-muted rounded" />
        </div>
      </div>
    );
  }

  if (isError || !project) {
    return (
      <Alert variant="destructive">
        <AlertCircle className="h-4 w-4" />
        <AlertTitle>Failed to load project</AlertTitle>
        <AlertDescription>{(error as Error)?.message || 'Unknown error.'}</AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">{project.name}</h1>
          <p className="text-muted-foreground">Manage your project configuration and analytics.</p>
        </div>
        <Button variant="outline" asChild>
          <a href={project.url} target="_blank" rel="noopener noreferrer">
            <ExternalLink className="mr-2 h-4 w-4" /> Visit site
          </a>
        </Button>
      </div>

      <Card className="glass-card border-white/10">
        <CardHeader className="backdrop-blur bg-white/5 border-b border-white/10">
          <CardTitle>Overview</CardTitle>
          <CardDescription>Project details and status</CardDescription>
        </CardHeader>
        <CardContent className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-2">
              <div className="text-sm text-muted-foreground">Project Name</div>
              <div className="font-medium">{project.name}</div>
            </div>
            <div className="space-y-2">
              <div className="text-sm text-muted-foreground">Status</div>
              <div className="font-medium">{project.status}</div>
            </div>
            <div className="space-y-2">
              <div className="text-sm text-muted-foreground">URL</div>
              <div>
                <a className="text-primary hover:underline" href={project.url} target="_blank" rel="noopener noreferrer">
                  {project.url}
                </a>
              </div>
            </div>
            <div className="space-y-2">
              <div className="text-sm text-muted-foreground">Created</div>
              <div className="font-medium">{new Date(project.created_at).toLocaleString()}</div>
            </div>
          </div>
        </CardContent>
      </Card>

      <div className="flex gap-3">
        <Button asChild>
          <Link href="/dashboard">Back to Projects</Link>
        </Button>
      </div>
    </div>
  );
}
