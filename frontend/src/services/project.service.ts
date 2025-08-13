import { apiClient } from '@/lib/api/client';
import { Project, ProjectCreatePayload, ProjectUpdatePayload, PaginatedProjects } from '@/types/project';
import { ApiSuccessResponse } from '@/types/api';

// The base URL for all project-related endpoints
const PROJECT_API_URL = '/api/v1/projects';

/**
 * Service class for all project-related API calls.
 */
export class ProjectService {
  /**
   * Fetches a paginated list of projects for the user's organization.
   * @param params - The pagination parameters.
   * @returns A promise that resolves to the paginated list of projects.
   */
  static async getProjects(params: { page: number }): Promise<PaginatedProjects> {
    // Note: The backend currently returns a simple list, not a paginated object.
    // This service adapts the backend response to the expected frontend type.
    // This is a temporary measure until the backend is updated.
    const response = await apiClient.get<ApiSuccessResponse<Project[]>>(`${PROJECT_API_URL}/`, { params });
    const projects = response.data.data;
    return {
      data: projects,
      total: projects.length,
      page: params.page,
      limit: 10, // Assuming a default limit
    };
  }

  /**
   * Fetches a single project by its ID.
   * @param projectId - The ID of the project to fetch.
   * @returns A promise that resolves to the project data.
   */
  static async getProjectById(projectId: string): Promise<Project> {
    const response = await apiClient.get<ApiSuccessResponse<Project>>(`${PROJECT_API_URL}/${projectId}`);
    return response.data.data;
  }

  /**
   * Creates a new project.
   * @param newProject - The payload containing the new project's data.
   * @returns A promise that resolves to the newly created project data.
   */
  static async createProject(newProject: ProjectCreatePayload): Promise<Project> {
    const response = await apiClient.post<ApiSuccessResponse<Project>>(`${PROJECT_API_URL}/`, newProject);
    return response.data.data;
  }

  /**
   * Updates an existing project.
   * @param projectId - The ID of the project to update.
   * @param payload - The data to update the project with.
   * @returns A promise that resolves to the updated project data.
   */
  static async updateProject(projectId: string, payload: ProjectUpdatePayload): Promise<Project> {
    const response = await apiClient.put<ApiSuccessResponse<Project>>(`${PROJECT_API_URL}/${projectId}`, payload);
    return response.data.data;
  }

  /**
   * Deletes a project by its ID.
   * @param projectId - The ID of the project to delete.
   * @returns A promise that resolves when the project is deleted.
   */
  static async deleteProject(projectId: string): Promise<void> {
    await apiClient.delete(`${PROJECT_API_URL}/${projectId}`);
  }
}
