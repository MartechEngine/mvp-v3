import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { toast } from 'react-hot-toast';

import { ProjectService } from '@/services/project.service';
import { Project, PaginatedProjects, ProjectCreatePayload, ProjectUpdatePayload } from '@/types/project';

// 1. Define a structured key factory for this domain.
// This is crucial for consistent caching, refetching, and invalidation.
export const projectKeys = {
  all: ['projects'] as const,
  lists: () => [...projectKeys.all, 'list'] as const,
  list: (params: { page: number }) => [...projectKeys.lists(), params] as const,
  details: () => [...projectKeys.all, 'detail'] as const,
  detail: (id: string) => [...projectKeys.details(), id] as const,
};

// 2. Create a custom hook for fetching a list of projects.
export const useProjects = (params = { page: 1 }) => {
  return useQuery<PaginatedProjects, Error>({
    queryKey: projectKeys.list(params),
    queryFn: () => ProjectService.getProjects(params),
        placeholderData: (previousData) => previousData,
  });
};

// 3. Create a custom hook for fetching a single project.
export const useProject = (projectId: string | null) => {
  return useQuery<Project, Error>({
    queryKey: projectKeys.detail(projectId!),
    queryFn: () => ProjectService.getProjectById(projectId!),
    enabled: !!projectId, // Only run the query if projectId is not null
  });
};

// 4. Create a custom hook for the "create project" mutation.
export const useUpdateProject = () => {
  const queryClient = useQueryClient();

  return useMutation<
    Project,
    Error,
    { projectId: string; payload: ProjectUpdatePayload }
  >({
    mutationFn: ({ projectId, payload }) => ProjectService.updateProject(projectId, payload),
    onSuccess: (updatedProject) => {
      toast.success(`Project "${updatedProject.name}" updated successfully.`);
      // Invalidate both the list and the specific project detail queries
      queryClient.invalidateQueries({ queryKey: projectKeys.lists() });
      queryClient.invalidateQueries({ queryKey: projectKeys.detail(updatedProject.id) });
    },
    onError: (error: Error) => {
      toast.error(`Failed to update project: ${error.message}`);
    },
  });
};

export const useDeleteProject = () => {
  const queryClient = useQueryClient();

  return useMutation<void, Error, string>({
    mutationFn: (projectId: string) => ProjectService.deleteProject(projectId),
    onSuccess: () => {
      toast.success('Project deleted successfully.');
      // Invalidate the projects list to remove the deleted item from the UI
      queryClient.invalidateQueries({ queryKey: projectKeys.lists() });
    },
    onError: (error: Error) => {
      toast.error(`Failed to delete project: ${error.message}`);
    },
  });
};

export const useCreateProject = () => {
  const queryClient = useQueryClient();

  return useMutation<Project, Error, ProjectCreatePayload>({
    mutationFn: (newProject: ProjectCreatePayload) => ProjectService.createProject(newProject),
    onSuccess: (newlyCreatedProject) => {
      toast.success(`Project "${newlyCreatedProject.name}" created successfully!`);
      // Invalidate the projects list to trigger a refetch
      queryClient.invalidateQueries({ queryKey: projectKeys.lists() });
    },
    onError: (error: Error) => {
      toast.error(`Failed to create project: ${error.message}`);
    },
  });
};
