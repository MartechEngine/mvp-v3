'use client';

import React, { useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { ChevronDown, Plus, Globe } from 'lucide-react';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { useProjects } from '@/hooks/useProjects';

function getHostname(url: string): string {
  try {
    const u = new URL(url);
    return u.hostname;
  } catch {
    return url;
  }
}

const ProjectSelector: React.FC = () => {
  const router = useRouter();
  const { data, isLoading } = useProjects();
  const projects = data?.data ?? [];

  const selectedProject = useMemo(() => {
    if (projects.length === 0) return null;
    // Without global selection state, default to first project in list.
    return projects[0];
  }, [projects]);

  const handleSelect = (projectId: string) => {
    router.push(`/dashboard/projects/${projectId}`);
  };

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" className="flex items-center space-x-2 px-3 py-2 h-auto">
          <Globe size={16} className="text-primary" />
          <div className="flex flex-col items-start">
            <span className="text-sm font-medium">
              {selectedProject ? selectedProject.name : isLoading ? 'Loading…' : 'No projects'}
            </span>
            {selectedProject && (
              <span className="text-xs text-muted-foreground">
                {getHostname(selectedProject.url)}
              </span>
            )}
          </div>
          <ChevronDown size={14} />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="glass-card border-white/10 w-64">
        <DropdownMenuLabel>Your Projects</DropdownMenuLabel>
        <DropdownMenuSeparator />

        {projects.map((project) => (
          <DropdownMenuItem
            key={project.id}
            className="flex items-center justify-between p-3"
            onClick={() => handleSelect(project.id)}
          >
            <div className="flex items-center space-x-2">
              <Globe size={14} />
              <div className="flex flex-col">
                <span className="text-sm font-medium">{project.name}</span>
                <span className="text-xs text-muted-foreground">{getHostname(project.url)}</span>
              </div>
            </div>
          </DropdownMenuItem>
        ))}

        <DropdownMenuSeparator />
        <DropdownMenuItem className="p-3" onClick={() => router.push('/dashboard')}>
          <Plus size={14} className="mr-2" />
          Create New Project
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
};

export default ProjectSelector;
