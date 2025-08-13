export enum ProjectStatus {
  ACTIVE = 'ACTIVE',
  ARCHIVED = 'ARCHIVED',
  PENDING_DELETION = 'PENDING_DELETION',
}

export interface Project {
  id: string; // UUID
  name: string;
  url: string;
  status: ProjectStatus;
  owner_id: string;
  organization_id: string;
  created_at: string; // ISO 8601 date string
  updated_at: string; // ISO 8601 date string
}

// --- Request Payloads ---
export interface ProjectCreatePayload {
  name: string;
  url: string;
}

export interface ProjectUpdatePayload {
  name?: string;
  url?: string;
  status?: ProjectStatus;
}

// --- API Responses ---
// The backend currently returns a simple array for lists.
export type ProjectListResponse = Project[];

// A standard paginated response structure that we adapt to on the frontend
export interface PaginatedProjects {
  data: Project[];
  total: number;
  page: number;
  limit: number;
}
