import { Project } from '@/types/project';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { MoreHorizontal, ExternalLink, Archive } from 'lucide-react';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/components/ui/dropdown-menu';
import Link from 'next/link';
import { formatDistanceToNow } from 'date-fns';
import { useDeleteProject } from '@/hooks/useProjects';

interface ProjectListProps {
  projects: Project[];
}

export function ProjectList({ projects }: ProjectListProps) {
  const { mutate: deleteProject } = useDeleteProject();

  if (projects.length === 0) {
    return (
      <div className="text-center py-10">
        <p className="text-muted-foreground">No projects found. Create your first project to get started.</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {projects.map((project) => (
        <ProjectCard key={project.id} project={project} onDelete={deleteProject} />
      ))}
    </div>
  );
}

interface ProjectCardProps {
  project: Project;
  onDelete: (id: string) => void;
}

function ProjectCard({ project, onDelete }: ProjectCardProps) {
  const timeAgo = formatDistanceToNow(new Date(project.created_at), { addSuffix: true });
  
  return (
    <Card className="overflow-hidden hover:shadow-lg transition-shadow duration-300 glass-card border-white/10">
      <CardHeader className="backdrop-blur bg-white/5 border-b border-white/10">
        <div className="flex justify-between items-start">
          <CardTitle className="text-xl truncate">{project.name}</CardTitle>
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
                <MoreHorizontal className="h-4 w-4" />
                <span className="sr-only">Open menu</span>
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem asChild>
                <a href={project.url} target="_blank" rel="noopener noreferrer" className="flex items-center">
                  <ExternalLink className="mr-2 h-4 w-4" />
                  <span>Visit site</span>
                </a>
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => onDelete(project.id)} className="text-destructive">
                <Archive className="mr-2 h-4 w-4" />
                <span>Archive project</span>
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
        <CardDescription className="truncate">
          <a href={project.url} target="_blank" rel="noopener noreferrer" className="text-muted-foreground hover:text-primary">
            {project.url}
          </a>
        </CardDescription>
      </CardHeader>
      <CardContent className="p-6">
        <div className="h-24 flex flex-col justify-between">
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Status:</span>
              <span className="font-medium">{project.status}</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Created:</span>
              <span>{timeAgo}</span>
            </div>
          </div>
        </div>
      </CardContent>
      <CardFooter className="bg-white/5 border-t border-white/10 p-4">
        <Button asChild className="w-full">
          <Link href={`/dashboard/projects/${project.id}`}>
            Open Project Dashboard
          </Link>
        </Button>
      </CardFooter>
    </Card>
  );
}

// Loading skeleton for the project list
export function ProjectListSkeleton() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {[1, 2, 3].map((i) => (
        <ProjectCardSkeleton key={i} />
      ))}
    </div>
  );
}

function ProjectCardSkeleton() {
  return (
    <div className="border rounded-lg overflow-hidden">
      <div className="p-6 bg-muted/20">
        <div className="h-6 w-3/4 bg-muted rounded mb-2"></div>
        <div className="h-4 w-1/2 bg-muted rounded"></div>
      </div>
      <div className="p-6">
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="h-4 w-1/4 bg-muted rounded"></div>
            <div className="h-4 w-1/4 bg-muted rounded"></div>
          </div>
          <div className="flex items-center justify-between">
            <div className="h-4 w-1/4 bg-muted rounded"></div>
            <div className="h-4 w-1/3 bg-muted rounded"></div>
          </div>
        </div>
      </div>
      <div className="p-4 bg-muted/20">
        <div className="h-9 bg-muted rounded"></div>
      </div>
    </div>
  );
}
